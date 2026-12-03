"""Adversarial PREPARED database clone race against the published v4 source.

Run with Python/cryptography from the public pack requirements. Pass the extracted
GeoManifold_Public_Review directory as argv[1]. Uses real ML-DSA and actual pair
recovery; only transport scheduling and observation are supplied by this harness.
"""
import concurrent.futures
import hashlib
import json
import logging
import os
from pathlib import Path
import sqlite3
import sys
import threading
import gc
from contextlib import closing

ROOT = Path(sys.argv[1]).resolve()
CAND = ROOT / 'experimental/authenticated_sequence_20261203'
sys.path[:0] = [str(CAND), str(ROOT)]
from test_sequence_gate_pair_integration import TestSequenceGatePairIntegration, GENESIS
from sequence_witness import SequenceGate, IntentPlan, GateError
from pair_recovery_adapter import prepare_pair, execute_pair
from authenticated_receipt import build_body, sign_receipt, verify_receipt

logging.basicConfig(level=logging.ERROR)


def backup(src, dst):
    with closing(sqlite3.connect(src)) as a, closing(sqlite3.connect(dst)) as b:
        a.backup(b)


class RaceTransport:
    def __init__(self, witness, source_db, clone_db):
        self.witness = witness
        self.source_db, self.clone_db = source_db, clone_db
        self.cloned = threading.Event()
        self.resume = threading.Event()
        self.start_barrier = threading.Barrier(2)
        self.lock = threading.Lock()
        self.first_reserve = True
        self.start_replies = []

    def send(self, wire):
        op = json.loads(wire)['op']
        # Both clients reach START before either is dispatched to the real witness.
        if op == 'START':
            self.start_barrier.wait(timeout=20)
        reply = self.witness.handle(wire)
        if op == 'RESERVE':
            with self.lock:
                clone_now = self.first_reserve
                self.first_reserve = False
            if clone_now:
                # Witness reservation exists; local database is durably PREPARED.
                backup(self.source_db, self.clone_db)
                with closing(sqlite3.connect(self.clone_db)) as c:
                    assert c.execute('SELECT state,start_sent_at_ms FROM packets').fetchone() == ('PREPARED', None)
                self.cloned.set()
                assert self.resume.wait(20), 'clone setup timed out'
        if op == 'START':
            with self.lock:
                self.start_replies.append(json.loads(reply.decode())['body']['op'])
        return reply


def trial(index):
    case = TestSequenceGatePairIntegration()
    case.setUp()
    clone = case.client_db + '.clone'
    try:
        payload = ('synthetic-clone-race-%d' % index).encode()
        case.fixture.base.install(document=payload)
        case.fixture.install(alternate=True)
        authority, enrollment, now_ms = case._pair_env()
        prepared = prepare_pair(case.fixture, 'int-chain', 0, GENESIS, authority, enrollment, now_ms)
        plan = IntentPlan(os.urandom(32), prepared.signed_request_digest,
                          prepared.manifest_digest, prepared.route_digest,
                          prepared.recipient_binding_digest)
        transport = RaceTransport(case.transport.witness, case.client_db, clone)
        case.gate.transport = transport

        def begin(gate):
            try:
                return ('permit', gate.begin(plan))
            except GateError as exc:
                return ('denied', type(exc).__name__ + ': ' + str(exc))

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            a = pool.submit(begin, case.gate)
            assert transport.cloned.wait(20), 'original never reserved'
            other = SequenceGate(clone, transport, case.witness_pin, case.receipt_pin, 'int-chain', GENESIS)
            b = pool.submit(begin, other)
            transport.resume.set()
            outcomes = [a.result(timeout=30), b.result(timeout=30)]

        assert sorted(transport.start_replies) == ['DENY', 'STARTED'], transport.start_replies
        winners = [i for i, item in enumerate(outcomes) if item[0] == 'permit']
        assert len(winners) == 1, 'expected exactly one crypto permit: ' + repr(outcomes)
        winner = winners[0]
        loser = 1 - winner
        gates = [case.gate, other]
        permit = outcomes[winner][1]
        calls = [0, 0]
        documents = [None, None]

        def crypto(p):
            calls[winner] += 1
            return execute_pair(prepared)

        result = gates[winner].run_crypto(permit, crypto)
        documents[winner] = result.document
        assert result.document == payload
        assert documents[loser] is None and calls[loser] == 0
        body = build_body(
            chain_id='int-chain', seq_index=0, prior_receipt_digest=GENESIS,
            genesis_anchor_digest=GENESIS, ciphertext_digest=result.ciphertext_digest,
            signed_request_digest=result.signed_request_digest,
            manifest_digest=prepared.manifest_digest, route_digest=prepared.route_digest,
            recipient_binding_digest=prepared.recipient_binding_digest,
            custody_attestation_digest=result.custody_attestation_digest,
            recipient_acceptance_digest=result.recipient_acceptance_digest,
            intent_id=permit.intent_id, reservation_digest=permit.reservation_digest,
            sig_alg='ML-DSA-65', signer_public_key=case.receipt_signer.public_key,
            committed_at_ms=int(case.fixture.clock()))
        verified = verify_receipt(sign_receipt(body, case.receipt_signer), case.receipt_pin)
        gates[winner].accept(permit, verified)
        committed = gates[winner].commit(permit)
        restarted = SequenceGate(gates[winner].db_path, case.transport,
                                 case.witness_pin, case.receipt_pin, 'int-chain', GENESIS)
        assert restarted.verify_local_chain() == 0
        assert restarted.committed_head().receipt_digest == committed.receipt_digest
        with closing(sqlite3.connect(case.wit_db)) as c:
            assert c.execute('SELECT COUNT(*) FROM commits').fetchone()[0] == 1
            assert c.execute('SELECT head_seq,head_digest FROM chains').fetchone() == (0, committed.receipt_digest)
        with closing(sqlite3.connect(gates[loser].db_path)) as c:
            loser_state = c.execute('SELECT state,crypto_entered_at_ms FROM packets').fetchone()
            assert loser_state == ('LOCKED', None), loser_state
        # The already-used permit cannot re-enter the real recovery callback.
        try:
            gates[winner].run_crypto(permit, crypto)
        except GateError:
            pass
        else:
            raise AssertionError('used permit re-entered recovery')
        assert sum(calls) == 1
        return dict(trial=index, winner=['original','clone'][winner],
                    start_replies=transport.start_replies, real_openings=sum(calls),
                    loser_state=loser_state[0], loser_crypto_calls=calls[loser],
                    receipt_verified=True, restart_chain_verified=True, witness_commits=1)
    finally:
        gc.collect()
        case.tearDown()
        case.doCleanups()
        Path(clone).unlink(missing_ok=True)


if __name__ == '__main__':
    results = []
    for index in range(1, 11):
        item = trial(index)
        results.append(item)
        print(json.dumps(item), flush=True)
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in ROOT.rglob('*.py')}
    report = dict(test='PREPARED clone concurrent START race', trials=results,
                  passed=len(results), source_sha256=hashes,
                  scope='Same-host reference witness, honest durable witness, real ML-DSA-65 and pair recovery, controlled clock, in-process transport. No remote deployment, malicious witness rollback, host memory snapshot, or arbitrary bypass tested. Loser never enters recovery through the gate; no general memory-forensic claim.')
    Path(__file__).with_name('clone-race-results.json').write_text(json.dumps(report, indent=2))
    print('PASS: 10/10 races; exactly one real recovery and one verified commit per race.')

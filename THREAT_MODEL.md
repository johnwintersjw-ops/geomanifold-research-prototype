# Threat model and claim boundaries

## Assets and actors

Assets are synthetic plaintexts, document keys and recipient ephemeral keys,
holder/owner authorization, the integrity of sequence history, and the right to
enter a cryptographic operation at most once per accepted reservation.

Actors are four software holders, an owner, coordinator, recipient, receipt
signer, witness signer and client. They currently run under one local administrator.
The animated geometry/clock is a public software model, not trusted sensor evidence.

## Adversaries to test

1. A network peer sends malformed, oversized, replayed or reordered messages.
2. An unauthorised client uses a valid TLS connection for the wrong chain.
3. A client process crashes before/after reservation, START, opening, acceptance or commit.
4. An attacker clones or restores client storage and races for one sequence slot.
5. A recipient presents a receipt with mismatched bindings or a different signing key.
6. A holder refuses service, leaks its own material, or signs invalid requests.
7. A local administrator changes all databases, process memory and key material.

The final adversary defeats the proposed separation when all roles are on the
same PC. A second local process or local database does not establish independent custody.

## Intended guarantees under assumptions

The reference protocol pins witness and receipt verification keys independently
of mutable client state. The witness maintains durable state and applies a one-time
START operation. Only a successfully verified START acknowledgement permits entry
to crypto. Ambiguous outcomes must stop recovery rather than grant a second entry.
Receipt verification and binding checks precede witness head advancement.

These controls assume uncompromised verification/signing implementations, protected
signing keys, correct randomness, an honest witness that cannot be rolled back by
the adversary, and the integrity of executed client code. They do not make Python
process memory a sandbox or prevent a malicious caller from running unrelated code.

## Failure versus compromise

A dead required holder can deny availability without revealing plaintext.
Compromise means an adversary obtains control or secrets, which is a different
claim. The four-required-holder fixture does not demonstrate continued recovery
after loss of one holder. A single compromised same-host machine may expose
multiple roles. No f-of-n Byzantine fault tolerance or arbitrary single-node
compromise resilience has been established.

## Explicit exclusions and unfinished rules

- No formal implementation refinement or independent security evaluation.
- No measured physical beam aperture, occlusion, collision, mirror settling or clock proof.
- No defined physical one-bit/six-state or mirror/master laws.
- No independent remote witness/holder deployment or production key-provisioning CLI.
- No enforcement that each next payload's predecessor endpoint equals the previous payload's receiver.
- No recovery guarantee after power loss, filesystem corruption or VM/memory cloning after START.
- No side-channel, leakage or performance advantage claim over conventional cryptographic designs.
- TLS 1.3 use alone is not an end-to-end post-quantum transport claim.

The public viewer's optical audit concerns 9,900 pairs of 100 outer envelope faces
under ideal relay assumptions. It does not establish internal optical reachability
or prove the supplied provisional layout can be manufactured.

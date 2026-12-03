# Implemented reference flow

Read the implementation alongside this outline. This is a review aid, not a formal specification.

1. An administrator creates a chain once with a genesis anchor. Unknown chains
   are denied; remote clients do not initialise chains implicitly.
2. The client verifies its locally committed signed receipt history and checks
   the witness observation. Sequence/prior digest are derived from committed history.
3. Preparation constructs the exact signed pair request and approval bindings.
   Preparation does not encapsulate a key or open a recipient payload.
4. The durable client records PREPARED. RESERVE establishes a stable reservation
   and binding but never grants crypto entry. An idempotent reservation is not
   a reusable execution permit.
5. Witness-side START applies a one-time compare-and-set. Its signed reply is
   bound to nonce, request hash, operation, chain and witness revision. Only a
   verified successful acknowledgement allows the local IN_FLIGHT transition.
6. `run_crypto` claims a local once-only marker before executing actual pair
   recovery. The fixture enforces its four-holder/owner and enrolled pair controls.
7. A receipt binds chain, index, prior digest, anchor, ciphertext/request/manifest/
   route/recipient digests, attestations, intent, reservation and receipt signer.
   Canonical wire format, strict types and key pinning precede acceptance.
8. The witness verifies the full signed receipt and exact pending bindings before
   durably committing it. The client retains full receipt bytes and derives its
   head from committed rows.
9. Recovery can reconcile an already accepted/committed receipt using witness
   history. It never repeats the crypto callback after an uncertain START or opening.
   Conservative LOCKED outcomes are intentional; operator unlock is not implemented.

`LocalReferenceWitness` and direct transport are laboratory infrastructure. The
separate mTLS adapter scopes client certificate fingerprints to exact chain IDs,
checks CA/hostname/server certificate pin, frames bounded JSON and applies deadlines.
The browser fixture uses direct reference dispatch, not independent mTLS deployment.

Signed attestation/acceptance digests in a receipt are assertions by the pinned
receipt signer; this is not an invented independent recipient-signature proof.
Linking receipts binds payload history, but does not enforce physical endpoint
continuity across changing pairs. The demo uses one selected pair twice.

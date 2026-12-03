# Challenge GeoManifold

Please report reproducible counterexamples, including exact release hash, Python/
dependency versions, commands, expected/observed outcomes and the affected claim.

- Can two cloned PREPARED clients cause two real openings for one witness slot?
- After a lost START acknowledgement, can any restart path re-enter crypto?
- Can a forged error response, wrong nonce/op/chain or stale revision change client state?
- Can a receipt with the right signature but wrong intent/reservation/route advance the head?
- Does a valid TLS client reach witness dispatch for a chain outside its allowlist?
- Are handshake, frame and worker bounds effective under hostile connections?
- What happens on abrupt process exit at each durable transition? Distinguish
  an injected Python exception, killed process and actual power loss.
- What assumptions are needed to tolerate a corrupt, malicious or unavailable holder?
- What does a compromised local administrator learn or reset when roles share a host?
- Does geometric complexity add measurable protection beyond the chosen secret keys?
- Can the same security properties be expressed more simply using established protocols?
- What formal model would capture one-time entry, conservative uncertainty and recovery?

Missing high-value tests include actual-socket dropped START acknowledgements,
explicit wrong-chain-before-dispatch assertions, malicious witness rollback,
independent multi-host custody and systematic physical optics/clock qualification.
Internal passing tests are not proof that these gaps are closed.

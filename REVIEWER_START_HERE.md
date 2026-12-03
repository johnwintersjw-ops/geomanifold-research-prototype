# Reproduce the cloned-client result

You need Python 3.12 or newer, internet access and permission to create a temporary
Python environment and install the pinned dependencies from PyPI.

Download [reproduce_geomanifold.py](reproduce_geomanifold.py), open a terminal in
the download directory, and run this single command:

```text
python reproduce_geomanifold.py
```

The script downloads an immutable GitHub source snapshot and harness, checks their
SHA-256 hashes, creates a temporary virtual environment, installs the snapshot's
pinned dependencies, and runs the 76-test baseline suite plus ten cloned-client
race trials. It uses synthetic data and disposable lab keys. The temporary runtime
is removed afterward; logs, source provenance and JSON results remain in a newly
created subdirectory under `geomanifold-reproduction-output`.

The test expects exactly one STARTED and one DENY per race, one actual synthetic
recovery, a LOCKED loser with no recovery callback entered, one committed signed
receipt, and receipt-chain verification after client object restart. This is an
honest durable same-host reference-witness test using in-process transport and a
controlled clock. It does not demonstrate production security or malicious-host
rollback resistance.

## Report what happened

[Open a GitHub issue](https://github.com/johnwintersjw-ops/geomanifold-research-prototype/issues/new)
with:

- Your operating system and Python/cryptography versions.
- The source commit and hashes in `provenance.json`.
- The actual result, logs and the precise reproduction command.
- Any defect or counterexample, with its required attacker capabilities.
- Whether you ran the code or only reviewed it.

Logs can contain your local directory names. Check them before posting them publicly.
Do not include real recovery keys or private documents. A passing reproduction is
useful evidence within this test scope, not an endorsement of the whole design.

If you prefer manual setup, the original source archive and test harness remain
available from the main README. The installer never needs access to your own
confidential files or accounts.

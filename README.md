# GeoManifold research prototype

John Winters' experimental project exploring layered secure data recovery:
multiple approvals, encrypted delivery, durable one-time authorization and signed
receipt history. A separate 3D viewer illustrates geometric and timing ideas.

**Independent technical criticism and reproduction are invited.** This is
AI-assisted research software, not an independently audited security product.

[Watch the walkthrough and explore the project](https://geomanifold-research-showcase.richlion35.chatgpt.site)

## Quick reproduction

Watch [the 24-second explainer](https://geomanifold-research-showcase.richlion35.chatgpt.site/reproduce), then
download [reproduce_geomanifold.py](reproduce_geomanifold.py) and run:

```text
python reproduce_geomanifold.py
```

Python 3.12+ and internet access are required. This creates a temporary environment,
installs the pinned dependencies and runs both suites against a fixed, hash-checked
source snapshot. See [the reviewer guide](REVIEWER_START_HERE.md) for the exact
scope and how to report results.

## Download and reproduce

The complete source tree is preserved in
[GeoManifold_Public_Review.zip](GeoManifold_Public_Review.zip), including its
original file layout, dependencies, fixtures, viewer and existing tests. Extract
it and locate the directory containing `run_checks.py` and `requirements.txt`.

In that extracted directory, create and activate a Python 3.12+ virtual environment,
then run:

```text
python -m pip install -r requirements.txt
python run_checks.py
python run_prototype.py
```

The prototype viewer binds to your own machine at `http://127.0.0.1:8766/`.
Use disposable synthetic data and lab keys. The source archive is the runnable
project; this repository's root contains review documents and supplementary tests.

## Cloned-client race test

Can two identical PREPARED client databases obtain two recoveries for one witness
slot? [Read the method and results](https://geomanifold-research-showcase.richlion35.chatgpt.site/clone-race).

In ten project-run trials on Windows with Python 3.12 and cryptography 50.0.2:

- Both clients reached START for the same reserved slot.
- One received STARTED and performed a real synthetic encrypted pair recovery.
- The other received DENY, was LOCKED, and did not enter its recovery callback.
- One ML-DSA-65 signed receipt was verified and committed per trial.
- The winning client's receipt chain was verified after object restart.
- The clone won all ten observed schedules. Original-client priority is not claimed.

The existing public suite was also rerun: **76 tests, no failures, errors or skips**.

Download [the evidence bundle](GeoManifold_Clone_Race_Evidence.zip), or inspect
[the harness](test_clone_race.py), [results and source hashes](clone-race-results.json)
and [baseline suite log](baseline-suite.log). Extract the evidence bundle beside
the source folder and run:

```text
python test_clone_race.py /absolute/path/to/GeoManifold_Public_Review
```

On Windows, replace the example with the actual extracted source path and quote
it if it contains spaces. The harness writes its result JSON beside itself.

## Scope and limitations

These results assume an honest durable reference witness, same-host software
roles, a controlled clock and in-process transport. They do not test malicious
witness rollback, a clone of running process memory, arbitrary gate bypass,
physical isolation or a distributed production installation. The losing client
does not enter recovery through the tested gate; no forensic memory scan is claimed.
The signed receipt records its signer's assertions, not independent attestation.

Grok publicly reported reproducing ten passing runs on Linux. That report has no
attached independently inspectable execution log, so it is not an independent audit.

## Review and contribute findings

Read [THREAT_MODEL.md](THREAT_MODEL.md), [PROTOCOL.md](PROTOCOL.md) and
[REVIEW_QUESTIONS.md](REVIEW_QUESTIONS.md). Open an issue with your source hash,
Python and cryptography versions, assumptions, exact reproduction steps, actual
output and expected behaviour. Counterexamples and comparisons with established
recovery protocols are particularly useful.

## Ownership and licensing

Project ownership and existing notices are retained. No broad reuse licence has
been selected for this research snapshot; public availability is not an OSI
open-source licence. Dependencies retain their own licences.

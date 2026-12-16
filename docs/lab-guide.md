# Hands-on analyst lab and demonstration

Allow 30–45 minutes for core lab plus optional tool setup. The simulation date,
December 1, 2026 (UTC), is fixed for reproducibility.

## 1. Generate and inspect
Run `python -m scripts.generate`. On Linux:

```sh
wc -l logs/synthetic.jsonl
head -n 3 logs/synthetic.jsonl
grep '"outcome": "failure"' logs/synthetic.jsonl | wc -l
grep '"source_ip": "198.51.100.23"' logs/synthetic.jsonl
sha256sum logs/synthetic.jsonl
```

Expected line count: 15; total failure count: 10. All addresses are
RFC 5737 documentation ranges and should not be contacted. Treat each line
as an immutable evidence record. Record the SHA-256 and use a copy for
experiments. No password is collected or stored.

## 2. Ingest and correlate
Run `python -m scripts.investigate`. The script validates JSONL structure,
unique IDs, synthetic lab markers, allowlisted documentation IPs,
event/outcome pairs and UTC timestamps. It rejects bad input instead of silently
dropping it, sorts by time and ID, creates a fresh SQLite database, and emits
a JSON finding list with input hash.

Rules:
- AUTH_BURST: at least five failures from one source in an inclusive 300-second
  rolling window; suppress duplicate notifications for 300 seconds.
- SUCCESS_AFTER_BURST: success within 600 seconds of the latest qualifying
  failure burst; emits once per burst unless a new threshold is reached.
- INPUT_REJECTED: synthetic rejected-input record; no exploit attempted.

Correlation is by source IP only. A shared address, multiple accounts or
mistyped passwords can create false positives. Distributed guessing and
activity outside the windows may be missed. Tune thresholds on synthetic
variants, and record the change in a separate branch.

## 3. Query evidence
Run `python -m scripts.query` (uses SQLite in Python). If the sqlite3 CLI is
installed, also try:

```sh
sqlite3 -readonly -header -column evidence/incident.db < sql/investigate.sql
```

The first query groups event/failure counts, the second independently checks
the rolling threshold, the third reconstructs one source timeline, and the
last displays the Python findings. Expected threshold rows: E008 (5),
E009 (6), E010 (7). These are not three separate burst alerts because
Python suppresses repeats. The eighth failure E015 occurs well after the burst.

## 4. Inspect and validate
Install Flask if available or build Docker using README. Filter the dashboard
for 198.51.100.23 and observe 10 matching events. Invalid IP text should
return HTTP 400. Run the tests, and then optional Wazuh and GitHub checks.
Capture real screenshots, date, commands, and versions.

## 5. Analyze, respond and communicate
Read the incident report, distinguish alerts from confirmed compromise,
propose containment and recovery for a hypothetical real environment, review
the risk register, and demonstrate controls/test coverage. Do not perform
account isolation or blocking on real systems for this lab.

## 6. Suggested learner extensions
- Add a synthetic scenario with failures spread across several sources.
- Add account-aware correlation and test false positives from shared IPs.
- Add an out-of-order event test and tune window bounds.
- Review current dependency updates and create a legitimate hardening PR.

## Troubleshooting
- Missing DB / HTTP 503: run the generator and investigator in the repo root.
- Flask ModuleNotFoundError: activate the venv and install requirements.
- Tests skip Flask: install the dependencies and rerun; report skips honestly.
- Wazuh has no alerts: verify logtest, file permissions, service state,
  source agent connection and replay time range.
- CodeQL unavailable: check repository eligibility and advanced/default setup.
- Dependabot has no alerts: verify settings and graph; absence is not proof.

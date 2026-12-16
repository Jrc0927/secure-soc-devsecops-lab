# Remediation and security validation record

The application was implemented secure-by-design rather than publishing an
exploitable baseline. The following weaknesses are **hypothetical design
risks**, not observed CodeQL vulnerabilities or real exploited findings.

| Risk | Possible insecure design (not shipped) | Implemented control | Validation |
|---|---|---|---|
| R03 | Interpolating request input into SQL | Parameter binding and validated source address in app/data.py | Filter/invalid input tests passed |
| R03 | Database writer exposed by viewer | SQLite URI mode=ro; read-only Flask GET interface | Data access/missing DB tests passed; POST rejection pending |
| R03 | Unescaped or unprotected web output | Jinja autoescape and response headers | Flask tests pending |
| R04 | Unreviewed dependencies | Explicit package pins, Dependabot update config, CodeQL and CI | External scans pending |
| R05 | Credentials committed to repository | No credentials required, .gitignore secret patterns and secret scanning guide | Remote protection pending |
| R06 | Public listening service | Flask loopback; Docker loopback port mapping, read-only non-root container | Docker pending |

## Before/after evidence strategy

Before: record the actual issue or design risk, affected file, expected
security property, and failing test if a genuine defect is found. After:
commit a legitimate fix, run the appropriate tests and capture actual CI/
CodeQL results. Do not create a vulnerable historical branch merely to
produce a screenshot. The included repository is the improved design;
there is no fabricated prior scan or commit history.

Consider adding account-specific correlation or dependency updates as a
future remediation PR. See docs/github.md for the actual PR process.
No upstream dependency CVE is claimed unless a real alert establishes it.

Rollback: a reviewed PR can be reverted using Git; remove the lab container
with docker compose down, and regenerate data from the fixture if needed.
Do not revert to an insecure implementation as a deployment strategy.

## Windows SQLite Compatibility Remediation

- Issue: Three automated tests failed with WinError 32.
- Root cause: SQLite connections remained open during
  temporary database file cleanup.
- Remediation: Implemented explicit connection closure
  using contextlib.closing().
- Validation: 13 tests passed, 6 skipped, 0 errors.
- Status: Resolved on Windows.

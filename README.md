# Secure SOC-to-DevSecOps Incident Lab

A reproducible undergraduate cybersecurity capstone connecting SOC monitoring,
incident investigation, risk management and secure software development.
Based on the *Capstone Festival – Final Video Presentation Outline*, dated
December 1, 2026 (CS Online Capstone, Certificate Track).

**Training only:** all events, accounts and IP addresses are fictional. No
attack tools, real targets, credentials, network scanning or deliberately
vulnerable live services are included. The Flask dashboard is read-only
and intended for localhost. Do not expose it publicly.

![Architecture](docs/architecture.png)

## Start here: core lab (no external packages)

Prerequisite: Python 3.10+ (tested with 3.12.16); Linux, macOS, or Windows
PowerShell. On Windows use `py -3` if `python` is unavailable. Open a
terminal in the extracted repository directory.

```sh
python -m scripts.generate
python -m scripts.investigate
python -m scripts.query
python -m unittest discover -s tests -v
```

Expected: **15 events, 3 findings (1 high, 2 medium)**; Python produces
`evidence/findings.json` and `evidence/incident.db`, while SQL prints the
independent threshold evidence and timeline. The bundled raw log and JSON
are synthetic evidence generated during creation. Re-running replaces the
SQLite database and findings, not the raw log unless generate is run.

## Optional dashboard

Install dependencies into a virtual environment (internet/package registry
access needed). These are explicit direct dependency pins, not a complete
transitive lockfile or guarantee that packages are vulnerability-free.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m app.web
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080).
The page shows finding severity, evidence IDs and a filterable event timeline.
The development server binds to loopback without debug; Ctrl+C stops it.
All 19 tests should run with Flask installed (verify none are skipped).

### Alternative: Docker Compose

Install Docker Engine/Desktop with Compose v2. From the repository root:

```sh
docker compose up --build -d
docker compose ps
docker compose logs dashboard
```

Visit the same loopback address. The Docker build regenerates the default
synthetic evidence inside the image; it does not use changed host data.
The container runs as a non-root user with a read-only root filesystem,
all capabilities dropped and no new privileges. Stop with
`docker compose down`. If port 8080 is occupied, change only the host
side of the mapping (e.g. 127.0.0.1:8081:8080).

### Optional SIEM

Follow [Wazuh integration](siem/README.md) on an authorized dedicated Linux lab
host. This is an integration with an existing manager and agent, not
a full SIEM stack installation. The core detector uses event-time windows;
Wazuh rules provide per-event monitoring.

## Investigation and demo

1. Read the [scenario and incident report](reports/incident-response.md).
2. Run raw JSONL inspection and SQL investigation using the
   [hands-on lab guide](docs/lab-guide.md).
3. Review [risk assessment](reports/risk-assessment.md) and the
   [remediation record](reports/remediation.md).
4. Follow [GitHub setup](docs/github.md); review actual CodeQL, Dependabot,
   secret protection and CI results. Capture real evidence.
5. Adapt the [portfolio materials](docs/portfolio.md) only after you have
   personally run and understood the project.

## Repository map

| Path | Contents |
|---|---|
| app/ | Flask dashboard and parameterized read-only data accessor |
| scripts/ | deterministic generator, correlation, SQL query runner |
| logs/ | synthetic JSONL fixture |
| sql/ | SQLite schema and investigation queries |
| tests/ | standard-library and Flask security tests |
| siem/ | optional Wazuh log input and custom rules |
| .github/ | CI, CodeQL, Dependabot and PR template |
| docs/ | architecture diagrams, guides, portfolio |
| reports/ | incident response, risk assessment, remediation |
| evidence/ | generated findings, SQL and actual test output; validation checklist |
| Dockerfile, compose.yaml | isolated dashboard deployment |

## Verification at delivery

| Component | Status |
|---|---|
| Python fixture, correlation, SQLite and read-only data access | Executed locally |
| Automated tests | 13 passed, 6 Flask-dependent tests skipped |
| Flask HTTP runtime | Pending; Flask could not be installed in this workspace |
| Docker build | Pending; Docker not installed in this workspace |
| Wazuh rules and live monitoring | Configured; not executed |
| GitHub CI, CodeQL, Dependabot, secret protection and PR | Configured/guided; external validation pending |

See [actual local test output](evidence/local-tests.txt) and
[external validation checklist](evidence/external-validation.md). No actual
compromise, external security scan, or production readiness is claimed.

## Certificate alignment

- **Google Cybersecurity Professional Certificate:** Linux log review, SQLite,
  Python correlation, SIEM and incident response.
- **CompTIA Security+:** threat identification, risk prioritization, defense in
  depth, access control and residual risk.
- **GitHub Advanced Security (GH-500):** code scanning, supply-chain review,
  secret protection guidance and remediation PR evidence.

License: no license is asserted on the student's behalf. Select an appropriate
license before public release if you have permission to do so.

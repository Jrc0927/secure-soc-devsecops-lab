# Risk assessment (illustrative, not an enterprise assessment)

Scoring: likelihood (L) and impact (I) each 1–3 (low/moderate/high);
score=L×I. Low 1–2, medium 3–4, high 6–9. Initial scores assume an analogous
real service without the proposed controls. Residual scores are estimates
conditional on control validation, not measured risk reductions.

| ID | Risk / affected asset | L×I | Control / owner | Residual estimate | Evidence/status |
|---|---|---:|---|---:|---|
| R01 | Repeated failed logins / identity service | 3×3=9 high | MFA, throttling, alerting / IAM + SOC | 2×3=6 high | Python detection verified; identity controls proposed only |
| R02 | Credential misuse after burst / account | 2×3=6 high | Correlate success, verify identity, revoke sessions as authorized / IAM | 2×3=6 high | F002 triage signal verified; no real account |
| R03 | Unsafe input handling / dashboard database | 2×3=6 high | IP validation, bound parameters, read-only DB / developer | 1×3=3 medium | Data-layer tests pass; HTTP tests pending |
| R04 | Vulnerable dependencies / application | 2×3=6 high | Dependency review, Dependabot and timely updates / AppSec | 1×3=3 medium | Pins/config present; alerts and updates pending |
| R05 | Secret exposure / repository | 2×3=6 high | No credentials, ignore secret files, enable secret/push protection / repo owner | 1×3=3 medium | No live secrets intentionally included; remote feature pending |
| R06 | Unauthorized dashboard access / evidence | 2×2=4 medium | Loopback, read-only, non-root container; authentication before any deployment / developer | 1×2=2 low | Config reviewed; Docker runtime pending |
| R07 | Missed or duplicate detections / SOC | 2×2=4 medium | Time-window tests, replay reconciliation, account-aware future rules / SOC | 2×2=4 medium | Local detector tested; Wazuh replay pending |

Priority: validate identity events first, maintain protections around
administrative accounts, then review application and supply-chain risks.
Do not treat the initial score as an observed vulnerability or the residual
estimate as an accepted risk. Real risk acceptance belongs to the asset owner.

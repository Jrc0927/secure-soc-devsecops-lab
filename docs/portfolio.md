# Portfolio and capstone communication

## Project summary (adapt in your own words)

Secure SOC-to-DevSecOps Incident Lab is a controlled, synthetic cybersecurity
scenario connecting detection, incident triage, SQL evidence review, Python
automation, risk classification, and secure application design. The local
pipeline processes 15 fictional log events into three findings, including one
high-priority correlation signal. The configurable integrations extend the
exercise into Wazuh and GitHub security review after independent validation.

## Suggested résumé bullets (use after personally reproducing)

- Built and reproduced a Python/SQLite security event investigation workflow
  that correlated 15 synthetic authentication and input-validation records
  into three traceable findings with documented evidence IDs.
- Evaluated security risks and implemented a read-only, parameterized Flask
  data-access layer with regression tests and loopback deployment configuration.
- Configured GitHub Actions, CodeQL and Dependabot workflows and Wazuh custom
  rules for a simulated incident lab; describe actual successful scans and
  monitoring only after completing the checks.

## 3–5 minute demo walkthrough

1. 0:00–0:30: objective and certificate alignment. Show architecture.
2. 0:30–1:15: generate and inspect logs in Linux; show source IP and SHA-256.
3. 1:15–2:00: run the Python investigation and SQL queries. Explain why
   F002 is a triage signal, not confirmed compromise.
4. 2:00–2:45: show dashboard and security tests if runtime validated;
   otherwise show generated SQL/JSON and explain the pending check.
5. 2:45–3:30: show actual Wazuh alerts and GitHub scans/PR if available;
   otherwise show configurations and clearly label them pending.
6. 3:30–4:00: discuss risk, limitations and future improvements.

## Explain in an interview

- Why use bounded rolling windows rather than total failures?
- What is the difference between suspicious activity and confirmed compromise?
- Why bind SQLite query parameters and open the database read-only?
- Why are CodeQL and Dependabot complementary?
- What causes false positives or blind spots?
- How would you make this lab safe and reproducible for another analyst?

## Academic integrity

Review the implementation and course policy. Disclose AI assistance if required
and do not claim certificates completed, remote scans run, or work personally
performed unless true. Capture your own execution and explain the code.

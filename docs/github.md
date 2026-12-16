# GitHub and DevSecOps demonstration

1. Create an empty repository under your account. Public repositories can be
   eligible for CodeQL and public secret scanning; review course policy and
   remove names, personal identifiers and secrets before publishing. Private
   repository feature availability depends on account and licensing.
2. From the extracted repo:
   ```sh
   git init -b main
   git add .
   git commit -m "Add synthetic SOC incident investigation and secure dashboard"
   git remote add origin https://github.com/YOUR-USERNAME/secure-soc-devsecops-lab.git
   git push -u origin main
   ```
   Do not paste a credential into a URL. Use GitHub's supported authentication.
3. In Actions, inspect Lab tests and CodeQL analysis. If GitHub default CodeQL
   setup is already enabled, choose either default or this advanced workflow,
   not both. The advanced workflow is configured for Python security-extended.
4. In repository settings, enable dependency graph, Dependabot alerts/security
   updates, and secret scanning/push protection where available. The included
   configuration schedules version updates for pip, Docker and Actions; it does
   not establish the security alerts are enabled. Review the dependency graph.
5. Open the code scanning and Dependabot alert views. Record actual scan status,
   date, any alerts and their dispositions. Zero reported alerts is not proof
   of absence of vulnerabilities. Never plant real or valid-looking secrets.
6. For a real, safe remediation PR, choose an approved change after reviewing
   findings (e.g. improve detector tests, address a genuine package update,
   or add an additional header assertion). Run tests on a new branch, commit
   and push, open a PR referencing a risk ID, request review if possible and
   merge only when validated. If none are reported, document the proactive
   controls and perform a test/documentation improvement PR instead; do not
   invent an issue or deploy vulnerable code.
7. Optional supply-chain exercise: verify each action's official release and
   pin to the reviewed full commit SHA; confirm the dependency pins and base
   image digest after legitimate updates. The supplied workflow uses major
   action tags for readability and Dependabot support, not immutable SHAs.
8. Fill in the external validation record. Keep original CI logs, real scan
   URLs and redacted screenshots. Record any actual alert before/after state,
   or mark not applicable.

References (official docs):
- https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning
- https://docs.github.com/en/code-security/concepts/supply-chain-security/about-the-dependabot-yml-file
- https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/configure-version-updates
- https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning

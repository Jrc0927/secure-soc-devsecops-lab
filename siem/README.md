# Optional Wazuh integration (external validation required)

Use an existing **authorized isolated Wazuh manager and Linux agent** or the
official Wazuh quickstart on a dedicated disposable VM. This repository ships
integration files, not a complete Wazuh deployment. Python and SQLite work
without Wazuh. Wazuh provides per-event monitoring; the independent Python
correlator uses original event timestamps for its time-window detections.

1. Verify custom IDs 100110–100112 are unused on the manager. Back up your existing
   configuration and choose unused IDs if needed; update the test commands accordingly.
2. Copy `soc_lab_rules.xml` to the manager's `/var/ossec/etc/rules/soc_lab_rules.xml`
   using an authorized admin account. Set owner/group and mode to match existing
   custom rule files. Do not overwrite an existing file.
3. Test single events on the manager. Transfer a copy of the included synthetic
   JSONL to the manager first. From the repository directory on that machine:

   ```sh
   grep '"event_id": "E004"' logs/synthetic.jsonl | sudo /var/ossec/bin/wazuh-logtest -U 100111:5:json
   grep '"event_id": "E013"' logs/synthetic.jsonl | sudo /var/ossec/bin/wazuh-logtest -U 100112:8:json
   ```

   Expected: exit 0 for matching decoder, rule ID and level. Test E001 as a
   negative control interactively (no level 5/8 lab alert expected).
   If either test fails, inspect logtest output and manager version/config; do
   not record a pass. Check rule ID conflicts and XML with the manager tools.
4. On the authorized Linux agent, create an empty monitored file:

   ```sh
   sudo install -d -m 0755 /var/log/soc-lab
   sudo touch /var/log/soc-lab/synthetic.jsonl
   sudo chmod 0644 /var/log/soc-lab/synthetic.jsonl
   ```

   Add the contents of `localfile.xml` inside one existing
   `<ossec_config>` element in agent `/var/ossec/etc/ossec.conf`.
   Do not replace the entire configuration. A Wazuh manager can also monitor
   its own local file using this fragment.
5. Restart the Wazuh manager and agent services after validating configuration
   on their respective machines:

   ```sh
   sudo systemctl restart wazuh-manager   # manager only
   sudo systemctl restart wazuh-agent     # agent only
   ```

6. From the repo on the monitored Linux host, append fresh events **once** after
   the service is running: `sudo tee -a /var/log/soc-lab/synthetic.jsonl < logs/synthetic.jsonl >/dev/null`.
   This is file replay, not network traffic generation.
7. In Wazuh Threat Hunting / Discover, search the alert data for
   rule IDs 100111 and 100112 and choose a time range covering the actual replay.
   Expected lab matches: ten failures and one rejection (11 total), if all
   lines are collected exactly once. The original event timestamps are historical
   synthetic values; dashboard receipt timestamps may differ.
8. Save screenshots of rule matches showing rule ID, severity and synthetic event
   ID. Record Wazuh version, date, actual counts, and any discrepancies in
   `evidence/external-validation.md`. Remove sensitive environment identifiers
   before publishing. Repeated replay can create duplicate SIEM alerts.
9. Rollback: remove only the added rule file and localfile fragment, restart
   services, and remove the lab log if desired. Never alter production logs.

References:
- https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/localfile.html
- https://documentation.wazuh.com/current/user-manual/ruleset/ruleset-xml-syntax/rules.html
- https://documentation.wazuh.com/current/user-manual/reference/tools/wazuh-logtest.html
- https://documentation.wazuh.com/current/quickstart.html

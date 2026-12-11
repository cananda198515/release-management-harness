# Start here: PR reports and branch governance

These are additive files for the release-management-harness repository. No GitHub settings are changed by downloading them.

## 1. Report publishing
In `.github/workflows/reusable-pr-validation.yml`, add `actions/upload-artifact@v4` steps to existing jobs, without removing tests or scanners. Use `if: always()` for report uploads:

Unit test job:
```yaml
- name: Upload unit test reports
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: unit-test-reports
    path: target/surefire-reports/
    if-no-files-found: warn
```

SpotBugs job: run `spotbugs:spotbugs` before `spotbugs:check`, then upload `target/spotbugsXml.xml` with `if: always()`.

Trivy job: generate a JSON report with a separate Trivy invocation using `format: json`, `output: trivy-report.json`, `exit-code: '0'`, upload it, and retain a second mandatory scan with `exit-code: '1'` for HIGH/CRITICAL findings. Do not weaken existing blocking checks.

Commit the reusable workflow to the harness repository and rerun PR validation. Artifacts appear under the calling application's Actions run.

## 2. Ruleset setup (PowerShell)
Run from the harness repository. Replace NEW_OWNER with the actual new GitHub account owner:
```powershell
python scripts/setup_pr_governance.py plan --repo NEW_OWNER/user-service --pr 1
python scripts/setup_pr_governance.py apply --repo NEW_OWNER/user-service --pr 1 --confirm
python scripts/setup_pr_governance.py verify --repo NEW_OWNER/user-service --pr 1
```

`plan` reads GitHub and prints desired rules; it does not mutate. `apply` creates a ruleset only when explicitly confirmed and when none with the managed name exists. It requires repository administration access. `verify` checks key controls; inspect Settings > Rules > Rulesets to confirm enforcement.

The rule requires one PR approval, four named checks, blocks force pushes/deletion and requires an up-to-date branch. If you're the only collaborator, requiring an independent approval may prevent merging your own PR. Add an authorized reviewer before applying.

The script is intentionally limited to the four currently observed `PR Validation` check names. If names change, update the expected list and test again.

## 3. Protect the harness itself
Create a separate ruleset for the harness repository's main branch. Its required checks may differ from the application's checks; do not copy the four Java job contexts to the Python harness.

## 4. Verify
```powershell
python -m unittest discover -s tests -v
gh pr checks 1 --repo NEW_OWNER/user-service --required
```

Do not treat reports being uploaded as proof of branch protection. GitHub repository ruleset enforcement is the authoritative merge gate.

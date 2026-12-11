# Harness-managed automatic Copilot code review (Option B)

The earlier patch supported read-only plan/verify, **not apply**. This patch adds GitHub API creation/update for a dedicated Copilot review ruleset, plus safe instruction installation. It is an additive patch to your existing `release-management-harness` package; it does not replace your PR quality gate.

## Install into harness
Copy `harness_core/copilot_review_setup.py`, `templates/.github/copilot-instructions.md`, and `tests/test_copilot_setup.py` into the corresponding locations of the harness repository.

## PowerShell commands (run in harness repository)
Replace OWNER with the real owner of the consuming repo:

```powershell
python -m harness_core.copilot_review_setup install-instructions --target ../user-service
python -m harness_core.copilot_review_setup plan --repo OWNER/user-service
python -m harness_core.copilot_review_setup verify --repo OWNER/user-service
python -m harness_core.copilot_review_setup apply --repo OWNER/user-service --confirm
python -m harness_core.copilot_review_setup verify --repo OWNER/user-service
```

`plan` is offline. `verify` is read-only. `apply --confirm` creates or updates only `release-harness-copilot-review`, with `copilot_code_review`, `review_on_push: true`, `review_draft_pull_requests: false`. It never modifies `release-harness-pr-quality-gate`. A second apply should return `unchanged`. Existing customized instructions or unexpected rules are never overwritten silently.

## Permissions and availability
`gh auth status` must show an authorized account with repository administration rights. The repository must support rulesets and Copilot code review; API errors are surfaced without claiming success. The GitHub account or organization must have eligible Copilot entitlement/credits. Enabling a ruleset does not create a Copilot license.

## Installer integration
In the existing `release-harness install` implementation, call `install_instructions(target)` after the base files are installed. Do not automatically call `apply` during ordinary developer installation: that changes repository administration settings. Instead, expose the separate admin-approved command or run it from an authorized provisioning pipeline.

## Validation
```powershell
python -m unittest discover -s tests -v
```

These are mocked tests. The patch has not been applied to GitHub or verified against a live repository. Open a new PR or push a new commit after activation and confirm Copilot review appears. Keep human approval mandatory, and disable counting Copilot approvals toward merge requirements if your policy requires an independent human approver.

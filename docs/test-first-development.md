# Test-first development and CI validation

## Workflow: RED -> GREEN -> REFACTOR
1. Select one acceptance criterion from `specs/acceptance-criteria.md`.
2. Add a test demonstrating the expected behavior; run it and observe failure (RED).
3. Implement the smallest change; run the focused test and full suite (GREEN).
4. Refactor without changing behavior; rerun the suite.
5. Request read-only Reviewer agent feedback, then human review and merge.

## Local commands (run at repository root)
```bash
python -m pip install -r requirements-dev.txt
python scripts/validate_policy.py policies/release-policy.yaml
python -m unittest discover -s tests -v
```

## CI
`.github/workflows/validate.yml` runs on PRs, pushes to `main`, and manual dispatch. It compiles Python, validates the release policy, and runs tests with read-only GitHub token permissions. No deployment or AI approval is configured.

## Required repository settings (manual GitHub configuration)
- Create a branch ruleset for `main`.
- Require pull request reviews, with at least one human approval.
- Require the `Tests and release policy` status check after the first successful CI run.
- Prevent force pushes and deletion of the protected branch.
- Restrict bypass privileges to authorized administrators and audit exceptions.
- For future phases, separately configure non-prod/PROD environments and deployment protection rules.

The YAML policy is a **declarative contract**. The validator detects weakened policy files; it does not yet enforce GitHub branch rules or production authorization. Runtime policy enforcement is a later phase.

## Test cases to add in later phases
Duplicate `/initRelease`, PR security failure, rejected reviewer, integration test failure, stale change approval, artifact digest mismatch, deployment verification failure, and resume after delayed approval.

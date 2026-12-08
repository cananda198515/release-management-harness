# Phase 1 Task 2: Read-only release preflight

This adds `release-harness preflight --target /path/to/java-service` to the Phase 1 package.

## Checks
1. Existing Maven project and validated YAML configuration.
2. DEV and PROD Cloud Run service names are valid, different, and not placeholders.
3. Target directory is the Git repository root; HEAD is a named feature branch, not the target branch.
4. `origin` points to a github.com repository over supported HTTPS/SSH URL forms.
5. GitHub CLI is authenticated (`gh auth status`) and repository metadata matches the origin.
6. User has WRITE, MAINTAIN or ADMIN repository permission, repository is not archived, and configured target matches default branch.

## Usage
```bash
python -m pip install -e .
python -m unittest discover -s tests -v
release-harness preflight --target /path/to/java-service
```

## Important boundaries
- No network operations are run in unit tests; Git/GitHub responses are mocked.
- The live preflight calls `git` and `gh` read-only commands on the user's machine.
- Repository `viewerPermission` is a preliminary access check, not proof of branch push permission, token scope, branch ruleset eligibility, PR creation authorization, or cloud IAM permissions.
- Cloud Run service name checks are **syntax checks only**; actual service existence, GCP authentication, region, OIDC, deploy permissions and environment protection remain unverified.
- The target branch must equal GitHub's default branch for this MVP; later releases can relax this deliberately.
- Preflight does not create a PR or deploy anything. It fails closed when checks cannot complete.

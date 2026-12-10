# PR validation permissions and installer update

This is an additive patch for `release-management-harness`. Copy the `.github/`, `harness_core/`, and `tests/` directories into the existing harness repository. It does **not** modify GitHub repositories remotely.

## What changes
- The reusable PR validation workflow grants `pull-requests: read` only to the Gitleaks job.
- The consuming Java project's caller template grants `contents: read` and `pull-requests: read` automatically.
- The caller is lightweight and delegates to the harness workflow.
- `installer_workflow.py` provides idempotent installation of the caller without overwriting custom workflows.

## Wire the installer into the existing CLI
In `harness_core/cli.py`, import:

```python
from .installer_workflow import install_pr_caller
```

After the existing `install(target)` function has installed the base template, call:

```python
status = install_pr_caller(target)
print(f'PR caller: {status}')
```

**Important:** The original Phase 1 template may still contain `.github/workflows/harness-pr-validation.yml` (a manual-only placeholder). Remove that placeholder from the installer template in a separate reviewed change; do not delete existing user workflows without approval. The new PR caller is `.github/workflows/pr-validation.yml`.

Alternatively, test the new installer directly:

```bash
python -c "from harness_core.installer_workflow import install_pr_caller; print(install_pr_caller('../user-service'))"
```

If `user-service` already has `pr-validation.yml`, the installer deliberately stops rather than overwriting it. Compare and update that existing file manually once; future fresh installations use the template.

## Validate
```bash
python -m unittest discover -s tests -v
```

## Publish order
1. Commit and push `.github/workflows/reusable-pr-validation.yml` in `release-management-harness`.
2. Ensure the harness repository permits reusable workflow access from consuming repositories.
3. For a **new** Maven repository, run `install_pr_caller(target)` as part of the harness install command.
4. Commit and push the generated caller to the application repository; open or update its PR.
5. Inspect the Gitleaks job. GitHub automatically supplies `GITHUB_TOKEN` to the calling workflow; no personal access token is required.

## Limitations and security notes
- `@main` is for MVP testing. Replace with an immutable, reviewed commit SHA for stable adoption. A versioned installer should accept an approved ref rather than hard-code it.
- Workflow YAML grants permissions but cannot override GitHub organization/repository policy restrictions.
- The installer does not change repository settings, bypass approvals, or create secrets.
- No Gitleaks license is included. If the repository ownership requires licensing, configure and pass the secret explicitly.
- Pin external actions to reviewed immutable SHAs before production use.
- These tests validate YAML structure and installer behavior, not live GitHub Actions execution.

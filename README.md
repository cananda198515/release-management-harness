# Phase 1: Idempotency and actionable error handling patch

Replace `harness_core/init_release.py` in your existing release-management-harness repository with this file. Add `tests/test_idempotency.py` to your existing tests. Retain the existing CLI, configuration validator and prompt file.

## What changes
- Repeated `init-release --target ../user-service --execute` finds the existing open PR rather than creating another.
- If PR creation fails after GitHub actually created it, the harness performs one read-only lookup and reuses the discovered PR.
- An existing PR without a release ID is reported as `existing-unlinked`; no automatic modification.
- Conflicting release IDs fail closed with an actionable next step.
- Errors carry stable codes (`BRANCH_NOT_SYNCED`, `WORKTREE_DIRTY`, `PERMISSION_DENIED`, `PR_CREATE_UNCERTAIN`, etc.) and remediation text.

## Run tests
```bash
python -m unittest discover -s tests -v
init-release --target ../user-service          # dry run
init-release --target ../user-service --execute # explicit PR creation
```

## Limitations
- This prevents ordinary duplicate creation and handles a lost create response, but cannot guarantee atomic exactly-once creation under simultaneous independent executions. GitHub is the authority; inspect ambiguous outcomes.
- Correlation ID is stable per repository/base/feature branch, not per new release attempt if a branch name is reused.
- This does not create change tickets or deploy, and live GitHub behavior has not been verified here.

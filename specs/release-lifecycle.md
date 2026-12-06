# Release Lifecycle Specification

## Entry conditions
Developer is authenticated, repository is recognized, configuration validates, branch is eligible, and release ID can be generated or reused.

## State machine
| State | Trigger / action | Exit gate |
| --- | --- | --- |
| INITIALIZED | `/initRelease` validates repository and configuration | Valid auth and config |
| PR_CREATED | Create or reuse PR and request checks | PR reference recorded |
| PR_VALIDATING | Build, unit tests, static/security scans | All required checks pass |
| REVIEW_PENDING | Advisory AI review and configured reviewer request | Required human review and merge |
| MERGED | Authorized merge to protected branch | Exact merged SHA recorded |
| BUILDING | Rebuild/test, compute version, package once | Unique version and artifact digest |
| NON_PROD_DEPLOYING | Deploy immutable artifact to non-prod | Health/version checks pass |
| INTEGRATION_VALIDATING | Run non-prod integration tests | All required tests pass |
| DOCUMENTING | Generate evidence-backed notes, risk and change draft | Structured outputs validated |
| APPROVAL_PENDING | Create/reuse JSM change and notify approvers | Verified technical, business and change approvals |
| PROD_DEPLOYING | Revalidate gates and promote approved digest | Deployment operation completes |
| PROD_VERIFYING | Verify digest, version, health and smoke tests | All required checks pass |
| COMPLETED | Record final evidence and notify release manager | Completion acknowledged/recorded |

## Exceptional states
- FAILED: required check or operation fails. Stop progression and preserve evidence.
- REJECTED: reviewer/approver rejects. No production promotion.
- CANCELLED: authorized cancellation; record actor and reason.
- MANUAL_REVIEW: inconsistent state, ambiguous approval, expired credentials or uncertain recovery.
- ROLLING_BACK / ROLLED_BACK: authorized recovery flow and verification.

## Transition invariants
1. No PR merge unless mandatory checks and human review pass.
2. No release proceeds after failed integration tests.
3. No production deployment without three required approval categories and approved change state.
4. Approvals are invalid if the commit SHA, artifact digest, release scope or policy version changes materially; reapproval required.
5. PROD uses the same immutable artifact digest validated in non-prod.
6. Duplicate events and retries cannot create duplicate PRs, versions or change tickets.
7. Every state transition records release ID, actor/system, timestamp, input evidence and outcome.
8. A workflow run expiring during approval must not lose release state; resume from persisted evidence.

## Completion semantics
`COMPLETED` requires successful deployment AND successful production verification. Deployment success alone is insufficient. Notify release manager of success, failure, rollback or manual review with precise status and evidence links.

## MVP test scenarios
Happy path; failed unit tests; failed security scan; reviewer rejection; duplicate `/initRelease`; merge race; build failure; non-prod failure; integration failure; change ticket API retry; delayed approval; missing/rejected approval; digest mismatch; production health failure; notification failure; safe resume after interrupted workflow.

# MVP Acceptance Criteria and Delivery Gates

## Phase 0: Foundation
- [x] Repository scaffold contains README, AGENTS.md, Copilot instructions, specs, policy and tests.
- [x] Architecture defines responsibilities, boundaries and integration interfaces.
- [x] Lifecycle defines normal/exceptional states and transition invariants.
- [x] Security spec defines threats, least privilege and approval integrity.
- [x] Initial local scaffold tests pass in prepared starter.
- [ ] Repository created and pushed to user's GitHub account.
- [ ] VS Code and GitHub Copilot authenticated by user.
- [ ] Remote GitHub Actions validation passes.

## Phase 1: Installable harness and `/initRelease`
- [ ] Config schema validates required project/build/reviewer/deployment fields.
- [ ] `/initRelease` creates or reuses a PR on an eligible branch.
- [ ] Re-running command does not create duplicate PRs.
- [ ] Unauthorized or invalid configuration fails with actionable message.

## Phase 2: PR quality gate
- [ ] Unit, static and security checks execute and publish evidence.
- [ ] Mandatory failures block merge.
- [ ] AI review suggestions are advisory and traceable.
- [ ] Required human reviewers are requested and approve before merge.

## Phase 3: Non-prod release
- [ ] Merge to main triggers deterministic build and tests.
- [ ] Version is unique; artifact is immutable and digest recorded.
- [ ] Non-prod deployment uses the recorded artifact.
- [ ] Health and version verification succeed.

## Phase 4: Integration and AI documentation
- [ ] Failed integration tests block promotion.
- [ ] Release notes and risk summary cite PR/commit/test evidence.
- [ ] Agent outputs pass schema validation and avoid unsupported claims.

## Phase 5: Change and approvals
- [ ] Change request is created once and linked to release ID.
- [ ] Authenticated technical, business and change approvals are recorded.
- [ ] Missing/rejected/stale approval blocks PROD.
- [ ] Long-running approvals survive workflow expiration and resume safely.

## Phase 6: PROD and completion
- [ ] Approved non-prod artifact digest is promoted unchanged to PROD.
- [ ] Version, health and smoke checks verify production deployment.
- [ ] Failed verification invokes documented rollback/escalation.
- [ ] Release manager receives evidence-backed final status.

## Phase 7: Reusability and reliability
- [ ] A second Java/Maven repository adopts the harness without core changes.
- [ ] Duplicate commands, retries, failed checks and approval rejection are tested.
- [ ] Installation, troubleshooting, recovery and security runbooks are complete.
- [ ] Release evidence can be traced from PR to production status.

## MVP definition of done
All Phase 0-7 criteria met, security controls not bypassable, two Java repositories demonstrated, and operator runbook validated. Until then, do not describe the harness as production-ready.

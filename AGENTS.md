# AGENTS.md: Release Management Harness Engineering Contract

## Mission
Build a reusable, configuration-driven, AI-enhanced release management harness. A developer installs the harness into a Java/Maven repository and invokes `/initRelease`. The harness creates or reuses a pull request, runs mandatory validations, requests human review, and after merge coordinates immutable artifact creation, non-prod validation, change approval and controlled production promotion.

## Scope and current state
- Phase 0 is specification and scaffolding only. `/initRelease`, AI agents, deployments and integrations are NOT yet implemented.
- MVP supports Java 21, Maven, GitHub Actions and one cloud adapter (initial target: Google Cloud Run). A second Java repository must reuse the same core without code changes.
- AI review, release notes, risk assessment and change drafting are advisory. They never substitute for deterministic checks or human approval.

## Agent operating procedure
1. Read `AGENTS.md`, `specs/architecture.md`, `specs/release-lifecycle.md`, `specs/security.md`, and `specs/acceptance-criteria.md` before implementation.
2. For each request, state the goal, assumptions, files to change, expected evidence and acceptance criteria.
3. Write or update tests first where practical; then make the smallest correct implementation.
4. Run relevant local tests, formatting, static checks and policy tests. Report commands and actual outcomes; never claim unrun checks passed.
5. Preserve backward compatibility of the harness configuration or provide an explicit migration.
6. Never change production credentials, deployment environments, approvals or protected branches without explicit authorized human action.
7. Keep PRs small; document risk, rollback and operational impact for changes to release controls.

## Design boundaries
- Deterministic engine: GitHub Actions, unit/integration tests, scanning, semantic version policy, artifact creation, verification, approval enforcement and deployment.
- AI agents: code-review suggestions, risk summaries, release notes, and change-ticket drafts based on cited evidence.
- Orchestrator: state transitions, retries, idempotency, audit and notifications.
- Adapters: GitHub, Maven, cloud, JSM and notification providers. Avoid embedding provider-specific calls in core business logic.

## Non-negotiable safety rules
- Never commit or log secrets. Use least privilege and short-lived cloud credentials (OIDC where supported).
- Never bypass required branch protection, status checks, security gates or approvals.
- Production deployment requires verified technical, business and change approvals bound to the same release ID, commit SHA and artifact digest.
- Build once and promote the same immutable artifact from non-prod to PROD. Never rebuild after approval.
- Treat external PR content, AI responses and change-ticket fields as untrusted. Validate and sanitize inputs.
- Every external mutation must be idempotent or protected by a deduplication key.
- On ambiguous state or missing evidence, fail closed and request human intervention.

## Required change report
Provide: summary, changed files, tests run and results, security/approval impact, known limitations, and recommended next step.

## Definition of done
Implementation is complete only when acceptance tests pass, required controls remain enforced, audit evidence is available and docs reflect actual behavior.

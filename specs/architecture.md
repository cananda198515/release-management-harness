# Architecture Specification (MVP)

## 1. Goals
Deliver an installable release harness that standardizes PR validation, post-merge CI, non-prod deployment, integration testing, AI documentation, change approval and PROD promotion for Java/Maven services. A second Java repository must adopt it through configuration alone.

## 2. Actors
- Developer: invokes `/initRelease` from a supported coding assistant and reviews the generated PR.
- Reviewer / code owner: approves and merges the PR after required checks.
- Technical lead, business approver, change authority: independently approve the specific release.
- Release manager: receives evidence-backed completion or failure status.
- GitHub Actions runner: performs deterministic CI/CD.
- AI agents: produce advisory findings and drafts, not authorization.

## 3. Logical components
1. Developer interface: Copilot custom prompt/command (client-specific packaging to verify in Phase 1); delegates to authenticated CLI/API, not a persistent chat session.
2. Core release orchestrator: release ID, state machine, transitions, retries, locking, resumability, and idempotency.
3. Policy engine: mandatory test/security/approval gates, fail-closed decisions, immutable policy version.
4. CI/CD workflows: PR validation; post-merge build/version/package; non-prod deploy/test; gated PROD promotion/verification.
5. AI agent layer: PR review suggestions, release risk summary, release notes and change request draft. Structured outputs with provenance and schema validation.
6. Adapters: GitHub PR/reviews/checks, Maven build, cloud deployment, artifact registry, JSM and notifications.
7. Evidence store: release manifest plus links to GitHub checks, test reports, scans, approvals, change ticket, deployment verification.

## 4. High-level flow
`/initRelease` -> create/reuse PR -> unit/security checks -> AI review -> configured reviewers -> human merge -> build/test -> version -> immutable package -> non-prod -> integration tests -> AI release notes/risk -> JSM change -> verified human approvals -> PROD promotion -> version/health/smoke checks -> completion notification.

## 5. Source of truth and state
- GitHub: source commit, PR status, check runs and workflow execution.
- Artifact registry: immutable image digest.
- JSM: authoritative change-ticket status (when configured).
- Approval provider: authenticated approver identity, decision, timestamp, release ID and digest.
- Release manifest: correlation and evidence index; durable storage mechanism selected before Phase 5.
- The workflow must resume after long approval delays without losing identity or recreating tickets/artifacts.

## 6. Release manifest (conceptual schema)
```json
{
  "releaseId": "REL-2026-0001",
  "repository": "owner/service",
  "commitSha": "full-commit-sha",
  "version": "1.2.4",
  "artifactDigest": "sha256:...",
  "state": "APPROVAL_PENDING",
  "policyVersion": "1",
  "prNumber": 25,
  "checks": {},
  "approvals": {},
  "changeTicketId": null,
  "evidenceUrls": []
}
```
These values are illustrative, not actual release data.

## 7. Interfaces
- Harness config: validated YAML schema with project, build, branch, reviewer, deployment and approval settings.
- Adapters: `validate_config`, `execute`, `get_status` and `verify` as applicable; typed errors and retry behavior.
- Agent outputs: structured findings with evidence references, confidence/uncertainty, and no direct production permissions.
- Notifications: event-driven; delivery failure does not silently imply approval or release success.

## 8. MVP deployment choices
- Java 21 / Spring Boot / Maven sample service.
- GitHub Actions for orchestration and GitHub environments for deployment protections where supported.
- Google Cloud Run + Artifact Registry for initial target (subject to access/quotas); cloud integration is a replaceable adapter.
- No custom dashboard, multi-cloud support, MCP or enterprise database in early phases.

## 9. Non-functional requirements
- Idempotent PR/ticket creation and safe workflow retries.
- Traceability from PR and commit to artifact, approval, deployment and notification.
- No silent bypass on missing check, permission or provider outage.
- Least privilege, audit logging without secrets, bounded retries and explicit timeouts.
- Clear, actionable errors and documented manual recovery.

## 10. Architecture decisions to resolve
- Exact `/initRelease` integration for the selected Copilot client.
- Durable state store and approval-resume mechanism by Phase 5.
- Version bump policy (conventional commits vs explicit release metadata).
- PROD rollback strategy for application state and database migrations.

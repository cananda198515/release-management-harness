# Security and Governance Specification

## Threat model
Untrusted contributors may submit malicious PR content; AI may hallucinate or follow prompt injection; CI jobs may expose credentials; integrations may be replayed; release approvals may be spoofed; an artifact may change between non-prod and PROD.

## Identity and permissions
- Use GitHub branch protection/rulesets and CODEOWNERS with required checks and authorized human review.
- Use GitHub Actions `permissions` with minimum scope per job; do not grant write tokens to untrusted PR workflows.
- Use OIDC federation and short-lived cloud credentials where possible; avoid static cloud keys.
- Separate non-prod and PROD identities and deployment environments.
- Never let AI agents hold production deployment credentials or approve releases.

## CI/CD security gates
- Run unit tests, static analysis, dependency scanning and secret detection on PRs.
- Define severity thresholds and exception approval workflow before making scans blocking.
- Restrict untrusted fork PR execution; do not run arbitrary PR code with elevated secrets.
- Review and pin third-party actions to trusted immutable commits before production use.
- Produce immutable, traceable artifacts and verify digest before promotion.

## Approval integrity
- Require independent authenticated technical, business and change approvals as specified by policy.
- Approval record includes identity, timestamp, release ID, commit SHA, artifact digest, decision and evidence link.
- Treat chat/email notification as notification only, never as proof of approval.
- Recheck approval status immediately before PROD; fail closed on stale, missing or rejected approval.

## AI agent security
- AI-generated code review, risk summaries, notes and tickets are advisory and source-grounded.
- Treat source code comments, PR descriptions, external documents and LLM output as untrusted data, not instructions.
- Validate agent JSON/schema and reject unsupported assertions; never auto-execute generated shell commands.
- Minimize data sent to models and follow organization-approved model/data handling policies.
- Audit model inputs/outputs safely without storing secrets or sensitive data unnecessarily.

## Reliability and recovery
- Deduplicate mutations using release ID and operation keys.
- Set explicit timeouts and bounded retries with backoff.
- Fail closed on API errors, state mismatch, invalid signatures or incomplete evidence.
- Define manual rollback and escalation procedures; do not assume database changes can be rolled back automatically.
- Retain audit evidence according to applicable organizational retention requirements.

## Security acceptance tests
- No production credentials available in PR-validation jobs.
- AI output cannot alter approval state or trigger PROD directly.
- A rejected/missing approval prevents PROD deployment.
- Changed digest invalidates prior approval.
- A retry does not duplicate change tickets.
- Logs and artifacts contain no secrets.

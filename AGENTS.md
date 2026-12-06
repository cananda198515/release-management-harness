# Agent instructions

This repository implements a reusable release-management harness, not an application-specific pipeline.

- Prefer small, testable, configuration-driven changes.
- Write or update tests before implementing behavior.
- Keep deterministic build, security, policy, versioning, and deployment checks separate from advisory AI agents.
- Never bypass human approvals for PR merges or production releases.
- Never place tokens, cloud credentials, or secrets in source files or logs.
- Use least-privilege permissions and short-lived credentials for integrations.
- Ensure operations can be safely retried without duplicate PRs, versions, or change tickets.
- For every change, document assumptions, test evidence, and failure behavior.
- Phase 0 contains scaffolding only: do not invent integrations or claim deployment is configured.

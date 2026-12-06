# Architecture (Phase 0)

- Developer entry point: `/initRelease` (planned, not implemented).
- GitHub Actions: deterministic CI/CD execution.
- AI layer: advisory review, release notes, risk assessment and change request drafting.
- Governance: verified human approval gates and auditable evidence.
- Integration adapters: GitHub, Maven, cloud deployment, JSM, notifications.
- Release state: durable and idempotent operations (to be designed in later phases).

## Initial boundary

Only the repository scaffold and validation checks are implemented in Phase 0.

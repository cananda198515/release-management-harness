# Phase 1 Task 1: Installable Template and Provider Contracts

This is **Phase 1, task 1 only**. It does not create PRs, run security scans, deploy applications, or implement `/initRelease` yet.

## Install into the existing harness repository
Copy `harness_core/`, `templates/`, `tests/`, `pyproject.toml` and this document into the root of `release-management-harness`.

From that repository:
```bash
python -m pip install -e .
python -m unittest discover -s tests -v
release-harness --version
```

## Install template into a Java Maven service
```bash
release-harness install --target /path/to/java-service
```

Edit `/path/to/java-service/.release-harness/config.yaml`, replacing all placeholders with actual project settings.

```bash
release-harness validate --config /path/to/java-service/.release-harness/config.yaml
```

The installer never overwrites existing files and refuses repositories without a `pom.xml`. Template is versioned by Python package version `0.1.0`. The template workflow is intentionally manual-only and is **not** a PR quality gate.

## Provider contracts
- `SourceProvider`: find/create PR (implementation in next Phase 1 task).
- `BuildProvider`: build/test contract.
- `DeploymentProvider`: deploy and verify immutable digest.
- `ChangeProvider`: idempotent ticket creation and approval check.
- `NotificationProvider`: release notifications.

Adapters are interfaces only. No cloud credentials or external calls are included.

## Acceptance criteria
- Package can be installed locally.
- Template can be installed into a Maven repository without overwriting files.
- Reinstallation fails safely without partial modification.
- Configuration validation rejects unsupported language, missing reviewers, and weakened approval requirements.
- Provider interfaces exist and require concrete implementation.
- Unit tests pass.

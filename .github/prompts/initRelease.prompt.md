---
name: initRelease
description: Safely find or create a release pull request
agent: agent
---
Read AGENTS.md and the release security specifications. The current workspace must be the Java Maven application repository.

Run `python -m harness_core.init_release_cli --target .` to inspect the proposed PR and release correlation ID without creating anything. If the harness is installed in a different Python environment, locate that environment first.

If a new PR is needed, ask the developer for explicit authorization before running `python -m harness_core.init_release_cli --target . --execute`.

Do not push branches, bypass checks, approve PRs, merge, or deploy. If an existing PR lacks a correlation marker, report `existing-unlinked` without editing the PR. Report actual PR URL and release ID only after successful execution.

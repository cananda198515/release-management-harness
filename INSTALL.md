# Install the three VS Code GitHub Copilot custom agents

This archive is an additive patch for the existing `release-management-harness` repository. It contains only `.github/agents/` and this installation guide. Do not replace your existing `AGENTS.md` or specifications.

1. Extract the archive at the root of `release-management-harness`, preserving the `.github/agents/` folder.
2. Open the repository root in VS Code and sign in to GitHub Copilot Chat.
3. In Chat, select the Copilot harness and open the agent selector or use **Chat: Open Customizations** from the Command Palette.
4. Verify `Release Planner`, `Release Implementer` and `Release Reviewer` appear as workspace agents.
5. Try the examples below, one agent at a time.

## Smoke tests

**Release Planner**
> Plan the next smallest task for implementing configuration validation in Phase 1. Read our specs, define tests and acceptance criteria. Do not edit files.

**Release Implementer**
> Read AGENTS.md and the specs. Implement only a small, test-driven configuration validator scaffold. Show changed files and test evidence. Do not push or deploy.

**Release Reviewer**
> Review the current diff for correctness, missing tests, security and release-policy bypasses. Do not modify files. Return findings with locations and severity.

## Validate and commit

```bash
git status --short
git add .github/agents/
git commit -m "chore: add planner implementer reviewer agents"
```

These are development-time agents. They do not implement runtime release-note, risk or change-request agents yet.

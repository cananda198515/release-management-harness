# Release Management Harness

Reusable AI-native release automation harness. Phase 0 scaffold only; no deployment is enabled.

## Local setup

1. Install Git, VS Code, GitHub CLI (`gh`) and the GitHub Copilot Chat extension.
2. Extract this project and open the `release-management-harness` folder in VS Code.
3. Sign in to GitHub Copilot in VS Code, and trust this workspace.
4. In a terminal, run:

```bash
git init -b main
git add .
git commit -m "chore: initialize release harness foundation"
gh auth login
gh repo create release-management-harness --private --source=. --remote=origin --push
```

If Git requests your identity, set `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"` using your real details, then retry the commit.

## Phase 0 validation

```bash
python -m unittest discover -s tests -v
```

Expected: tests pass. GitHub Actions also runs these checks on PRs and pushes.

## Next phase

Implement the installable harness template and `/initRelease` interface. Never automatically merge or deploy to production without required human authorization.

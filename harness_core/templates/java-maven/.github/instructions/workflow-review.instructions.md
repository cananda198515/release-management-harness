---
applyTo: ".github/workflows/**/*.yml,.github/workflows/**/*.yaml"
---
# GitHub Actions security and release review
- Check least-privilege `GITHUB_TOKEN` permissions and untrusted PR execution boundaries.
- Require immutable action/workflow references for production adoption and no secret exposure in logs.
- Preserve required unit, SpotBugs, Trivy and Gitleaks jobs and human approval gates.
- Check that reusable workflow callers grant only necessary permissions.
- Flag attempts to weaken release governance, disable checks, or bypass immutable artifact promotion.

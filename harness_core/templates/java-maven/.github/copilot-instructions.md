# User Service: GitHub Copilot Code Review Guidance

Review pull requests as an advisory reviewer. Focus on actionable correctness, security, error-handling and maintainability issues. Use evidence from the diff and nearby code; identify the affected file and line. Explain the failure scenario and a concrete fix, and suggest a regression test where appropriate.

## Correctness
- Check business rules, edge cases, null/empty inputs, validation, state transitions and unintended behavior changes.
- Check duplicate-email behavior, uniqueness, transaction boundaries and API response contracts.
- Distinguish confirmed defects from hypotheses; avoid speculative findings.

## Security
- Check input validation, authentication/authorization boundaries, injection risks, unsafe logging, sensitive information exposure and dependency changes.
- Never suggest bypassing mandatory tests, SpotBugs, Trivy, Gitleaks, branch rulesets or approvals.
- Do not include credentials or sensitive values in review comments.

## Error handling
- Check meaningful HTTP status codes, exception translation, failure responses, safe diagnostics, retries/timeouts and resource cleanup.
- Avoid exposing stack traces or internal implementation details in public API error responses.

## Maintainability
- Check readability, cohesion, duplication, configuration over hardcoding, tests, API compatibility and clear naming.
- Prefer focused fixes; avoid broad rewrites unrelated to the PR.

## Review response
For each actionable finding: severity, file/line, observed evidence, impact, suggested fix and test. If no material issue is found, say so without inventing problems. Copilot review does not replace independent human approval.

---
applyTo: "**/*.java"
---
# Java-specific review checks
- Check Java 21 and Maven compatibility, null-safety, collection mutability, exception handling and thread safety.
- Watch for `EI_EXPOSE_REP` / `EI_EXPOSE_REP2`: getters, setters and constructors exposing mutable collections.
- Verify REST controller status codes, request validation, serialization and sensitive response fields.
- Check repository/service transaction boundaries and uniqueness behavior.
- Distinguish Surefire unit tests from Failsafe or post-deployment integration tests. Do not recommend running `*PostDeployIT` against an unavailable service in PR validation.
- Request regression tests for behavior changes and failure paths.

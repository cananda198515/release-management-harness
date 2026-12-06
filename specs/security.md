# Security baseline

- Never commit secrets.
- Use least-privilege GitHub Actions permissions.
- Prefer OIDC-based cloud authentication over stored long-lived cloud keys.
- Pin and review third-party actions before introducing them.
- Treat AI outputs as untrusted inputs; validate schemas and references.
- Bind approvals to release ID, commit SHA and immutable artifact digest.

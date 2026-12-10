# Phase 2: PR validation for Java/Maven

Place `.github/workflows/pr-validation.yml` in the **Java application repository** (`user-service`), not only in the reusable harness source repository.

## Jobs and failure gates
- **Compile and unit tests:** `mvn clean verify`; Maven test failures block the job.
- **Static analysis:** SpotBugs Maven `check` goal after compilation; findings fail the job.
- **Dependency scanning:** OWASP Dependency-Check Maven plugin; CVSS >= 7 blocks the job. Scanner errors also fail the job.
- **Secret scanning:** Gitleaks Action v3 scans repository history; findings fail the job. For GitHub organization-owned repositories, Gitleaks may require a `GITLEAKS_LICENSE` repository secret. Check licensing before requiring the check.

## Setup checklist
1. Confirm `pom.xml` builds with Java 21 and Maven on GitHub-hosted Ubuntu runners. If your project requires a different JDK, change the workflow accordingly.
2. If the repository is organization-owned, configure Gitleaks licensing as required. Do not commit the license.
3. Ensure OWASP Dependency-Check has NVD data access; its initial update can be slow and network-limited. Configure a mirror/API key securely if needed.
4. Create a feature branch, commit this workflow, and open a PR to `main`.
5. Inspect each GitHub Actions job and its logs. Fix actual findings; do not disable scanners to get a green result.
6. In GitHub branch rulesets, require all four named checks after they first appear. Without rulesets, failures are visible but not necessarily merge-blocking.
7. Review third-party GitHub Actions and pin their versions to full immutable commit SHAs before production adoption.

## Local equivalent commands
```bash
mvn -B clean verify
mvn -B -DskipTests package
mvn -B com.github.spotbugs:spotbugs-maven-plugin:4.10.5.0:check
mvn -B org.owasp:dependency-check-maven:13.0.0:check -DfailBuildOnCVSS=7 -DfailOnError=true
```

## Known limitations
- No Maven execution or GitHub-hosted workflow run has been performed in this environment.
- A Maven project's existing plugin configuration may need tuning (e.g. generated sources, Java versions, multi-module reports).
- Gitleaks licensing and GitHub security plan features vary. If the Gitleaks action is not usable, replace with an approved secret scanning tool; never silently skip the check.
- This does not implement AI review, reviewer notification or branch protection setup.
- `pull_request` is used instead of `pull_request_target` to avoid exposing elevated privileges to untrusted PR code.

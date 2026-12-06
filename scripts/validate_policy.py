"""Validate the release policy contract; this is not a runtime authorization service."""
from pathlib import Path
import sys
import yaml

REQUIRED_TRUE = (
    "require_pr_approval", "require_unit_tests", "require_security_checks",
    "require_integration_tests", "require_technical_approval",
    "require_business_approval", "require_change_approval",
    "require_immutable_artifact", "require_non_prod_prod_digest_match",
    "fail_closed_on_missing_evidence",
)
REQUIRED_FALSE = ("allow_ai_to_approve_production",)
ALLOWED_SEVERITIES = {"critical", "high", "medium", "low"}


class PolicyValidationError(ValueError):
    pass


def validate_policy(raw: str) -> dict:
    try:
        document = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        raise PolicyValidationError(f"Invalid YAML: {exc}") from exc
    if not isinstance(document, dict) or type(document.get("schema_version")) is not int or document["schema_version"] != 1:
        raise PolicyValidationError("schema_version must be integer 1")
    policy = document.get("release")
    if not isinstance(policy, dict):
        raise PolicyValidationError("release must be a mapping")
    for key in REQUIRED_TRUE:
        if policy.get(key) is not True:
            raise PolicyValidationError(f"{key} must be true")
    for key in REQUIRED_FALSE:
        if policy.get(key) is not False:
            raise PolicyValidationError(f"{key} must be false")
    count = policy.get("minimum_human_pr_approvals")
    if type(count) is not int or count < 1:
        raise PolicyValidationError("minimum_human_pr_approvals must be an integer >= 1")
    severities = policy.get("blocked_security_severities")
    if not isinstance(severities, list) or not severities or not all(isinstance(x, str) and x in ALLOWED_SEVERITIES for x in severities):
        raise PolicyValidationError("blocked_security_severities must be a nonempty list of valid severity strings")
    if not {"critical", "high"}.issubset(set(severities)):
        raise PolicyValidationError("critical and high severities must be blocked")
    return document


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("policies/release-policy.yaml")
    try:
        validate_policy(path.read_text(encoding="utf-8"))
    except (OSError, PolicyValidationError) as exc:
        print(f"POLICY INVALID: {exc}", file=sys.stderr)
        return 1
    print(f"POLICY VALID: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

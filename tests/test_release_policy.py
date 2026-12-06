"""Policy guardrails: intentionally test invalid configurations."""
import copy
from pathlib import Path
import sys
import unittest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_policy import PolicyValidationError, validate_policy

POLICY_PATH = Path(__file__).resolve().parents[1] / "policies/release-policy.yaml"


class ReleasePolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = yaml.safe_load(POLICY_PATH.read_text(encoding="utf-8"))

    def check_rejected(self, doc):
        with self.assertRaises(PolicyValidationError):
            validate_policy(yaml.safe_dump(doc))

    def test_valid_policy(self):
        self.assertEqual(validate_policy(yaml.safe_dump(self.policy)), self.policy)

    def test_required_controls_cannot_be_disabled(self):
        for key in ("require_pr_approval", "require_unit_tests", "require_security_checks", "require_integration_tests", "require_technical_approval", "require_business_approval", "require_change_approval", "require_immutable_artifact", "require_non_prod_prod_digest_match", "fail_closed_on_missing_evidence"):
            with self.subTest(control=key):
                doc = copy.deepcopy(self.policy)
                doc["release"][key] = False
                self.check_rejected(doc)

    def test_ai_cannot_approve_production(self):
        doc = copy.deepcopy(self.policy)
        doc["release"]["allow_ai_to_approve_production"] = True
        self.check_rejected(doc)

    def test_missing_control_rejected(self):
        doc = copy.deepcopy(self.policy)
        del doc["release"]["require_business_approval"]
        self.check_rejected(doc)

    def test_approval_count_must_be_positive_integer(self):
        for invalid in (0, -1, True, "1"):
            with self.subTest(value=invalid):
                doc = copy.deepcopy(self.policy)
                doc["release"]["minimum_human_pr_approvals"] = invalid
                self.check_rejected(doc)

    def test_security_severities_must_block_high_and_critical(self):
        for invalid in (["low"], ["high"], [], ["critical", "unknown"]):
            with self.subTest(value=invalid):
                doc = copy.deepcopy(self.policy)
                doc["release"]["blocked_security_severities"] = invalid
                self.check_rejected(doc)

    def test_invalid_schema_version_rejected(self):
        doc = copy.deepcopy(self.policy)
        doc["schema_version"] = 2
        self.check_rejected(doc)

    def test_malformed_yaml_rejected(self):
        with self.assertRaises(PolicyValidationError):
            validate_policy("release: [invalid")


if __name__ == "__main__":
    unittest.main()

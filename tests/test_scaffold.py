import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ScaffoldTests(unittest.TestCase):
    def test_required_files_exist(self):
        for name in ["AGENTS.md", ".github/copilot-instructions.md", "specs/architecture.md", "specs/security.md", "policies/release-policy.yaml"]:
            with self.subTest(file=name):
                self.assertTrue((ROOT / name).is_file())

    def test_production_ai_approval_is_disabled(self):
        policy = (ROOT / "policies/release-policy.yaml").read_text()
        self.assertIn("allow_ai_to_approve_production: false", policy)


if __name__ == "__main__":
    unittest.main()

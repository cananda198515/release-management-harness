import tempfile
import unittest
from pathlib import Path
from harness_core.cli import install
from harness_core.config import ConfigurationError

class InstallTests(unittest.TestCase):
    def test_install_into_maven_repo(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            (target / 'pom.xml').write_text('<project/>')
            self.assertGreaterEqual(install(target), 2)
            self.assertTrue((target / '.release-harness/config.yaml').exists())
            with self.assertRaises(ConfigurationError): install(target)
    def test_non_maven_repo_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ConfigurationError): install(Path(d))
    def test_conflict_does_not_partially_install(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            (target / 'pom.xml').write_text('<project/>')
            (target / '.release-harness').mkdir()
            (target / '.release-harness/config.yaml').write_text('existing')
            with self.assertRaises(ConfigurationError): install(target)
            self.assertFalse((target / '.github/workflows/harness-pr-validation.yml').exists())

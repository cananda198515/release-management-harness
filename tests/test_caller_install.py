import tempfile
import unittest
from pathlib import Path
import yaml
from harness_core.installer_workflow import install_pr_caller, WorkflowInstallError

ROOT=Path(__file__).resolve().parents[1]
CALLER=ROOT/'harness_core/templates/java-maven/.github/workflows/pr-validation.yml'
REUSABLE=ROOT/'.github/workflows/reusable-pr-validation.yml'

class InstallerTests(unittest.TestCase):
    def test_installer_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp);(target/'pom.xml').write_text('<project/>')
            self.assertEqual(install_pr_caller(target),'installed')
            self.assertEqual(install_pr_caller(target),'already-installed')
    def test_existing_custom_workflow_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp);(target/'pom.xml').write_text('<project/>')
            dest=target/'.github/workflows/pr-validation.yml';dest.parent.mkdir(parents=True)
            dest.write_text('custom workflow')
            with self.assertRaises(WorkflowInstallError):install_pr_caller(target)
            self.assertEqual(dest.read_text(),'custom workflow')
    def test_permissions_and_delegation(self):
        caller=yaml.safe_load(CALLER.read_text())
        reusable=yaml.safe_load(REUSABLE.read_text())
        self.assertEqual(caller['permissions'],{'contents':'read','pull-requests':'read'})
        self.assertEqual(reusable['jobs']['secret-scan']['permissions'],{'contents':'read','pull-requests':'read'})
        self.assertEqual(reusable['jobs']['unit-tests']['permissions'],{'contents':'read'})
        self.assertEqual(list(caller['jobs']),['validate'])
        self.assertIn('reusable-pr-validation.yml@main',caller['jobs']['validate']['uses'])
    def test_no_pr_write_permissions(self):
        self.assertNotIn('pull-requests: write',CALLER.read_text()+REUSABLE.read_text())

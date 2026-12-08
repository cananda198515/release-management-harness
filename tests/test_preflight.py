import json
import tempfile
import unittest
from pathlib import Path
from harness_core.preflight import parse_origin, validate_preflight
from harness_core.config import ConfigurationError

CONFIG = '''schema_version: 1
project:
  name: demo-service
  language: java
  build_tool: maven
release:
  target_branch: main
  versioning: semver
review:
  reviewers: [alice]
deployment:
  provider: gcp-cloud-run
  dev_service: demo-dev
  prod_service: demo-prod
approvals:
  technical: required
  business: required
  change: required
'''

class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / 'pom.xml').write_text('<project/>')
        self.config = self.root / 'config.yaml'
        self.config.write_text(CONFIG)
        self.responses = {
            ('git','rev-parse','--is-inside-work-tree'): 'true',
            ('git','rev-parse','--show-toplevel'): str(self.root),
            ('git','symbolic-ref','--quiet','--short','HEAD'): 'feature/test',
            ('git','remote','get-url','origin'): 'git@github.com:owner/demo.git',
            ('gh','auth','status','--hostname','github.com'): '',
            ('gh','repo','view','owner/demo','--json','nameWithOwner,viewerPermission,defaultBranchRef,isArchived'): json.dumps({'nameWithOwner':'owner/demo','viewerPermission':'WRITE','defaultBranchRef':{'name':'main'},'isArchived':False})
        }
    def runner(self, args, cwd):
        return self.responses[tuple(args)]
    def check_bad(self):
        with self.assertRaises(ConfigurationError): validate_preflight(self.root,self.config,self.runner)
    def test_valid(self):
        self.assertEqual(validate_preflight(self.root,self.config,self.runner).repository,'owner/demo')
    def test_target_branch_rejected(self):
        self.responses[('git','symbolic-ref','--quiet','--short','HEAD')] = 'main'
        self.check_bad()
    def test_read_only_permission_rejected(self):
        key=('gh','repo','view','owner/demo','--json','nameWithOwner,viewerPermission,defaultBranchRef,isArchived')
        doc=json.loads(self.responses[key]);doc['viewerPermission']='READ';self.responses[key]=json.dumps(doc)
        self.check_bad()
    def test_default_branch_mismatch_rejected(self):
        key=('gh','repo','view','owner/demo','--json','nameWithOwner,viewerPermission,defaultBranchRef,isArchived')
        doc=json.loads(self.responses[key]);doc['defaultBranchRef']['name']='develop';self.responses[key]=json.dumps(doc)
        self.check_bad()
    def test_identical_deployment_services_rejected(self):
        self.config.write_text(CONFIG.replace('demo-prod','demo-dev'))
        self.check_bad()
    def test_placeholders_rejected(self):
        self.config.write_text(CONFIG.replace('demo-service','replace-with-service-name'))
        self.check_bad()
    def test_archived_repository_rejected(self):
        key=('gh','repo','view','owner/demo','--json','nameWithOwner,viewerPermission,defaultBranchRef,isArchived')
        doc=json.loads(self.responses[key]);doc['isArchived']=True;self.responses[key]=json.dumps(doc)
        self.check_bad()
    def test_invalid_origin_rejected(self):
        for url in ['https://evil.com/owner/demo','https://github.com/owner/demo/extra','file:///tmp/repo']:
            with self.subTest(url=url),self.assertRaises(ConfigurationError): parse_origin(url)
    def test_valid_origin_forms(self):
        for url in ['git@github.com:owner/demo.git','https://github.com/owner/demo.git','ssh://git@github.com/owner/demo']:
            self.assertEqual(parse_origin(url),'owner/demo')

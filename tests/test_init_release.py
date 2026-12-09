import json
import tempfile
import unittest
from pathlib import Path
from harness_core.init_release import initialize
from harness_core.config import ConfigurationError

YAML = '''schema_version: 1
project:
  name: user-service
  language: java
  build_tool: maven
release:
  target_branch: main
  versioning: semver
review:
  reviewers: [alice]
deployment:
  provider: gcp-cloud-run
  dev_service: user-dev
  prod_service: user-prod
approvals:
  technical: required
  business: required
  change: required
'''

class PRTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve();(self.root/'pom.xml').write_text('<project/>')
        (self.root/'.release-harness').mkdir();(self.root/'.release-harness/config.yaml').write_text(YAML)
        self.calls=[];self.prs=[]
    def runner(self,args,cwd):
        self.calls.append(args);key=' '.join(args)
        values={
          'git rev-parse --is-inside-work-tree':'true',
          'git rev-parse --show-toplevel':str(self.root),
          'git symbolic-ref --quiet --short HEAD':'feature/api',
          'git status --porcelain':'',
          'git remote get-url origin':'git@github.com:owner/user-service.git',
          'gh auth status --hostname github.com':'',
          'git rev-parse HEAD':'a'*40,
        }
        if key in values:return values[key]
        if key.startswith('gh repo view'):return json.dumps({'nameWithOwner':'owner/user-service','viewerPermission':'WRITE','isArchived':False,'defaultBranchRef':{'name':'main'}})
        if key.startswith('git ls-remote'):return 'a'*40+'\trefs/heads/feature/api'
        if key.startswith('gh pr list'):return json.dumps(self.prs)
        if key.startswith('gh pr create'):return 'https://github.com/owner/user-service/pull/12'
        raise AssertionError(key)
    def test_dry_run_is_read_only(self):
        a=initialize(self.root,runner=self.runner);b=initialize(self.root,runner=self.runner)
        self.assertEqual(a.action,'would-create');self.assertEqual(a.release_id,b.release_id)
        self.assertFalse(any(c[:3]==['gh','pr','create'] for c in self.calls))
    def test_new_pr_has_marker(self):
        result=initialize(self.root,execute=True,runner=self.runner)
        self.assertEqual(result.action,'created')
        create=next(c for c in self.calls if c[:3]==['gh','pr','create'])
        self.assertIn('Release-Correlation-ID: '+result.release_id,create[create.index('--body')+1])
    def test_existing_pr_reused(self):
        release_id=initialize(self.root,runner=self.runner).release_id
        self.prs=[{'headRefName':'feature/api','baseRefName':'main','url':'https://github.com/owner/user-service/pull/1','body':'Release-Correlation-ID: '+release_id}]
        self.assertEqual(initialize(self.root,execute=True,runner=self.runner).action,'reused')
        self.assertFalse(any(c[:3]==['gh','pr','create'] for c in self.calls))
    def test_unlinked_pr_not_changed(self):
        self.prs=[{'headRefName':'feature/api','baseRefName':'main','url':'https://github.com/owner/user-service/pull/1','body':'manual'}]
        self.assertEqual(initialize(self.root,execute=True,runner=self.runner).action,'existing-unlinked')
    def test_conflicting_id_fails(self):
        self.prs=[{'headRefName':'feature/api','baseRefName':'main','url':'https://github.com/owner/user-service/pull/1','body':'Release-Correlation-ID: REL-other'}]
        with self.assertRaises(ConfigurationError):initialize(self.root,runner=self.runner)
    def test_missing_maven_project_fails(self):
        (self.root/'pom.xml').unlink()
        with self.assertRaises(ConfigurationError):initialize(self.root,execute=True,runner=self.runner)
        self.assertEqual(self.calls,[])

import json
import tempfile
import unittest
from pathlib import Path
from harness_core.init_release import initialize,ReleaseInitError

CONFIG='''schema_version: 1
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
class IdempotencyTests(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name).resolve()
  (self.root/'pom.xml').write_text('<project/>');(self.root/'.release-harness').mkdir();(self.root/'.release-harness/config.yaml').write_text(CONFIG)
  self.prs=[];self.created=0;self.fail_create=False;self.calls=[]
 def mock_command(self,args,cwd):
  self.calls.append(args);key=' '.join(args)
  values={'git rev-parse --is-inside-work-tree':'true','git rev-parse --show-toplevel':str(self.root),'git symbolic-ref --quiet --short HEAD':'feature/api','git status --porcelain':'','git remote get-url origin':'git@github.com:owner/user-service.git','gh auth status --hostname github.com':'','git rev-parse HEAD':'a'*40}
  if key in values:return values[key]
  if key.startswith('gh repo view'):return json.dumps({'nameWithOwner':'owner/user-service','viewerPermission':'WRITE','isArchived':False,'defaultBranchRef':{'name':'main'}})
  if key.startswith('git ls-remote'):return 'a'*40+'\trefs/heads/feature/api'
  if key.startswith('gh pr list'):return json.dumps(self.prs)
  if key.startswith('gh pr create'):
   self.created+=1
   body=args[args.index('--body')+1]
   self.prs=[{'headRefName':'feature/api','baseRefName':'main','url':'https://github.com/owner/user-service/pull/7','body':body}]
   if self.fail_create:raise ReleaseInitError('COMMAND_FAILED','response lost','inspect GitHub')
   return 'https://github.com/owner/user-service/pull/7'
  raise AssertionError(key)
 def test_repeat_execution_creates_only_one_pr(self):
  a=initialize(self.root,True,self.mock_command);b=initialize(self.root,True,self.mock_command)
  self.assertEqual((a.action,b.action),('created','reused'));self.assertEqual(a.release_id,b.release_id);self.assertEqual(self.created,1)
 def test_dry_run_no_create(self):
  self.assertEqual(initialize(self.root,False,self.mock_command).action,'would-create');self.assertEqual(self.created,0)
 def test_lost_response_reuses_created_pr(self):
  self.fail_create=True
  result=initialize(self.root,True,self.mock_command)
  self.assertEqual(result.action,'reused');self.assertEqual(self.created,1)
 def test_unlinked_pr_does_not_mutate(self):
  self.prs=[{'headRefName':'feature/api','baseRefName':'main','url':'https://github.com/owner/user-service/pull/7','body':'manual'}]
  self.assertEqual(initialize(self.root,True,self.mock_command).action,'existing-unlinked');self.assertEqual(self.created,0)
 def test_conflicting_id_is_actionable(self):
  self.prs=[{'headRefName':'feature/api','baseRefName':'main','url':'https://github.com/owner/user-service/pull/7','body':'Release-Correlation-ID: REL-OTHER'}]
  with self.assertRaisesRegex(ReleaseInitError,'Next step:') as cm:initialize(self.root,True,self.mock_command)
  self.assertEqual(cm.exception.code,'RELEASE_ID_CONFLICT')
 def test_dirty_tree_has_remedy(self):
  original=self.mock_command
  def dirty(args,cwd):return ' M file.java' if args==['git','status','--porcelain'] else original(args,cwd)
  with self.assertRaisesRegex(ReleaseInitError,'Commit or stash'):initialize(self.root,True,dirty)

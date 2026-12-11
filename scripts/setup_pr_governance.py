"""Read-only plan by default; explicit admin-controlled ruleset creation for public repos."""
import argparse
import json
import subprocess
import sys

RULESET = 'release-harness-pr-quality-gate'

def gh(*args, data=None):
    p = subprocess.run(['gh', *args], input=data, text=True, capture_output=True, timeout=30)
    if p.returncode:
        raise RuntimeError(f'gh command failed (exit {p.returncode}): {p.stderr.strip()[:400]}')
    return json.loads(p.stdout)

def make_ruleset(branch, checks):
    if len(checks) != 4 or len(set(checks)) != 4 or not all(checks):
        raise ValueError('Exactly four distinct check names are required')
    return {'name':RULESET,'target':'branch','enforcement':'active','bypass_actors':[],
      'conditions':{'ref_name':{'include':[f'refs/heads/{branch}'],'exclude':[]}},
      'rules':[
        {'type':'deletion'}, {'type':'non_fast_forward'},
        {'type':'pull_request','parameters':{
          'required_approving_review_count':1,'dismiss_stale_reviews_on_push':True,
          'require_code_owner_review':False,'require_last_push_approval':False,
          'required_review_thread_resolution':True,'allowed_merge_methods':['merge','squash','rebase']}},
        {'type':'required_status_checks','parameters':{
          'strict_required_status_checks_policy':True,
          'required_status_checks':[{'context':c} for c in checks]}}
      ]}

def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['plan','apply','verify'])
    p.add_argument('--repo',required=True,help='owner/repo, for example newowner/user-service')
    p.add_argument('--branch',default='main')
    p.add_argument('--pr',type=int,default=1)
    p.add_argument('--confirm',action='store_true')
    args=p.parse_args(argv)
    try:
        if '/' not in args.repo or args.repo.count('/')!=1:
            raise ValueError('Use --repo OWNER/REPO')
        metadata=gh('repo','view',args.repo,'--json','nameWithOwner,visibility,defaultBranchRef')
        if metadata['nameWithOwner'].lower()!=args.repo.lower():
            raise ValueError('Repository identity mismatch')
        if metadata['visibility']!='PUBLIC':
            raise RuntimeError('Repository is not public; verify GitHub plan eligibility before applying rulesets')
        if metadata['defaultBranchRef']['name']!=args.branch:
            raise ValueError('Target branch is not repository default branch')
        checks=gh('pr','checks',str(args.pr),'--repo',args.repo,'--json','name,state,workflow')
        names=[c['name'] for c in checks if c.get('workflow')=='PR Validation']
        desired_names=['validate / Compile and unit tests','validate / SpotBugs static analysis','validate / Trivy dependency scan','validate / Gitleaks secret scan']
        missing=[c for c in desired_names if c not in names]
        if missing:raise ValueError('Missing observed PR checks: '+', '.join(missing))
        desired=make_ruleset(args.branch,desired_names)
        existing=gh('api',f'repos/{args.repo}/rulesets')
        matches=[x for x in existing if x.get('name')==RULESET]
        if len(matches)>1:raise ValueError('Duplicate managed rulesets; resolve manually')
        print(json.dumps({'repository':args.repo,'action':args.action,'desired':desired,'existing_managed_ruleset':matches},indent=2))
        if args.action=='plan':return 0
        if args.action=='verify':
            if not matches:raise RuntimeError('Ruleset missing: governance NOT ENFORCED')
            actual=gh('api',f'repos/{args.repo}/rulesets/{matches[0]["id"]}')
            if actual.get('enforcement')!='active':raise RuntimeError('Ruleset inactive')
            observed={r['type']:r for r in actual.get('rules',[])}
            if not {'deletion','non_fast_forward','pull_request','required_status_checks'}.issubset(observed):raise RuntimeError('Mandatory rules missing')
            params=observed['required_status_checks']['parameters']
            if not set(desired_names).issubset({c['context'] for c in params['required_status_checks']}):raise RuntimeError('Required check names missing')
            if not params.get('strict_required_status_checks_policy'):raise RuntimeError('Strict checks not enforced')
            if observed['pull_request']['parameters'].get('required_approving_review_count',0)<1:raise RuntimeError('Approval requirement missing')
            if actual.get('bypass_actors'):raise RuntimeError('Bypass actors require manual review')
            print('VERIFIED: managed ruleset has required protections')
            return 0
        if not args.confirm:raise RuntimeError('Apply requires --confirm after reviewing plan')
        if matches:
            raise RuntimeError('Managed ruleset already exists; refusing automatic overwrite. Review it manually or use verify.')
        created=gh('api','--method','POST',f'repos/{args.repo}/rulesets','--input','-',data=json.dumps(desired))
        print(f'Created ruleset ID: {created.get("id")}. Run verify next.')
        return 0
    except (ValueError,RuntimeError,KeyError,subprocess.TimeoutExpired,FileNotFoundError) as exc:
        print(f'ERROR: {exc}',file=sys.stderr)
        return 2
if __name__=='__main__':sys.exit(main())

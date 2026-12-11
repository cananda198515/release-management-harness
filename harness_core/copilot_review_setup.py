"""Repository-scoped Copilot auto-review ruleset manager. Requires GitHub CLI."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

RULESET = 'release-harness-copilot-review'
RULE_TYPE = 'copilot_code_review'

class SetupError(RuntimeError):
    pass

def gh_api(args, payload=None):
    try:
        p = subprocess.run(['gh', *args], input=payload, text=True, capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SetupError('GitHub CLI missing or timed out; check gh auth status') from exc
    if p.returncode:
        raise SetupError(f'GitHub API failed (exit {p.returncode}): {p.stderr.strip()[:300]}')
    try:
        return json.loads(p.stdout)
    except ValueError as exc:
        raise SetupError('GitHub returned invalid JSON') from exc

def desired(branch, on_push=True, drafts=False):
    return {'name': RULESET, 'target': 'branch', 'enforcement': 'active',
        'bypass_actors': [],
        'conditions': {'ref_name': {'include': [f'refs/heads/{branch}'], 'exclude': []}},
        'rules': [{'type': RULE_TYPE, 'parameters': {
            'review_on_push': on_push, 'review_draft_pull_requests': drafts}}]}

def find_managed(repo, api):
    results = api(['api', f'repos/{repo}/rulesets?includes_parents=false'])
    matches = [x for x in results if x.get('name') == RULESET and x.get('source_type') in (None, 'Repository')]
    if len(matches) > 1:
        raise SetupError('Multiple managed rulesets found; resolve manually')
    return api(['api', f'repos/{repo}/rulesets/{matches[0]["id"]}']) if matches else None

def is_matching(actual, wanted):
    if not actual or actual.get('target') != 'branch' or actual.get('enforcement') != 'active':
        return False
    if actual.get('conditions', {}).get('ref_name') != wanted['conditions']['ref_name']:
        return False
    rules = [r for r in actual.get('rules', []) if r.get('type') == RULE_TYPE]
    return len(rules) == 1 and rules[0].get('parameters', {}) == wanted['rules'][0]['parameters']

def manage(repo, branch='main', action='plan', on_push=True, drafts=False, confirm=False, api=gh_api):
    if repo.count('/') != 1 or not all(repo.split('/')):
        raise SetupError('Provide --repo OWNER/REPO')
    wanted = desired(branch, on_push, drafts)
    if action == 'plan':
        return {'action': 'plan', 'repository': repo, 'desired': wanted, 'note': 'Read-only local preview; no GitHub mutation'}
    actual = find_managed(repo, api)
    if action == 'verify':
        return {'action': 'verify', 'configured': is_matching(actual, wanted), 'ruleset_id': actual.get('id') if actual else None}
    if action != 'apply':
        raise SetupError('Unknown action')
    if is_matching(actual, wanted):
        return {'action': 'unchanged', 'ruleset_id': actual['id']}
    if not confirm:
        raise SetupError('Changes require --confirm after reviewing plan')
    if actual:
        # Do not replace unexpected custom rules or bypass actors.
        if actual.get('bypass_actors') or any(r.get('type') != RULE_TYPE for r in actual.get('rules', [])):
            raise SetupError('Managed ruleset contains custom controls; refusing overwrite')
        endpoint = f'repos/{repo}/rulesets/{actual["id"]}'
        method = 'PUT'
    else:
        endpoint = f'repos/{repo}/rulesets'
        method = 'POST'
    created = api(['api', '--method', method, endpoint, '--input', '-'], json.dumps(wanted))
    verified = find_managed(repo, api)
    if not is_matching(verified, wanted):
        raise SetupError('GitHub accepted update but verification failed; inspect ruleset')
    return {'action': 'updated' if actual else 'created', 'ruleset_id': created.get('id'), 'verified': True}

def install_instructions(target, source=None):
    root = Path(target).resolve()
    if not (root / 'pom.xml').is_file():
        raise SetupError('Target must contain pom.xml')
    source = Path(source) if source else Path(__file__).resolve().parents[1] / 'templates/.github/copilot-instructions.md'
    dest = root / '.github/copilot-instructions.md'
    content = source.read_text(encoding='utf-8')
    if dest.exists():
        if dest.read_text(encoding='utf-8') == content:
            return 'already-installed'
        raise SetupError('Existing Copilot instructions differ; merge manually, no overwrite')
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding='utf-8')
    return 'installed'

def main(argv=None):
    p=argparse.ArgumentParser(description='Copilot review repository ruleset setup')
    p.add_argument('action', choices=['plan','verify','apply','install-instructions'])
    p.add_argument('--repo')
    p.add_argument('--target')
    p.add_argument('--branch', default='main')
    p.add_argument('--no-review-on-push', action='store_true')
    p.add_argument('--review-drafts', action='store_true')
    p.add_argument('--confirm', action='store_true')
    args=p.parse_args(argv)
    try:
        if args.action == 'install-instructions':
            if not args.target:raise SetupError('--target required')
            print(install_instructions(args.target));return 0
        if not args.repo:raise SetupError('--repo required')
        result=manage(args.repo,args.branch,args.action,not args.no_review_on_push,args.review_drafts,args.confirm)
        print(json.dumps(result,indent=2))
        return 2 if args.action=='verify' and not result['configured'] else 0
    except SetupError as exc:
        print(f'ERROR: {exc}',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())

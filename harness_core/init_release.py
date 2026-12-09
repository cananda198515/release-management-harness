"""Safe, repeatable GitHub PR initialization for the Phase 1 harness."""
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import json
import re
import subprocess
from .config import ConfigurationError, load_config

@dataclass(frozen=True)
class PRInitialization:
    action: str
    release_id: str
    url: str | None
    repository: str
    branch: str

class ReleaseInitError(ConfigurationError):
    def __init__(self, code, message, remedy):
        self.code = code
        self.remedy = remedy
        super().__init__(f'[{code}] {message}\nNext step: {remedy}')


def _run(args, cwd):
    try:
        result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=30, check=False)
    except FileNotFoundError as exc:
        raise ReleaseInitError('TOOL_MISSING',f'{args[0]} is not installed','Install Git and GitHub CLI, then retry') from exc
    except subprocess.TimeoutExpired as exc:
        raise ReleaseInitError('COMMAND_TIMEOUT',f'{args[0]} timed out','Check connectivity and retry; inspect GitHub before retrying PR creation') from exc
    if result.returncode:
        raise ReleaseInitError('COMMAND_FAILED',f'{args[0]} exited with status {result.returncode}','Check local Git/GitHub CLI output and authentication; no automatic retry')
    return result.stdout.strip()


def _slug(origin):
    prefixes=('git@github.com:','ssh://git@github.com/','https://github.com/')
    slug=next((origin[len(p):] for p in prefixes if origin.startswith(p)),None)
    if slug is None:
        raise ReleaseInitError('REMOTE_INVALID','Unsupported origin remote','Set origin to a github.com SSH or HTTPS repository URL')
    slug=slug.removesuffix('.git')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',slug) or '..' in slug:
        raise ReleaseInitError('REMOTE_INVALID','Invalid owner/repository in origin','Verify git remote -v')
    return slug


def _matching_prs(run,repo,branch,base):
    try:
        response=json.loads(run('gh','pr','list','--repo',repo,'--state','open','--head',branch,'--base',base,'--json','url,body,headRefName,baseRefName','--limit','100'))
    except (ValueError,TypeError) as exc:
        raise ReleaseInitError('PR_LOOKUP_FAILED','GitHub returned an invalid PR list','Check gh authentication and gh pr list manually') from exc
    if not isinstance(response,list):
        raise ReleaseInitError('PR_LOOKUP_FAILED','PR list response was not a list','Inspect gh pr list --json output')
    matches=[p for p in response if isinstance(p,dict) and p.get('headRefName')==branch and p.get('baseRefName')==base]
    if len(matches)>1:
        raise ReleaseInitError('PR_AMBIGUOUS','Multiple matching PRs found','Inspect and resolve matching PRs manually')
    return matches[0] if matches else None


def _existing(pr,release_id,repo,branch):
    marker=re.search(r'(?m)^Release-Correlation-ID:\s*(\S+)\s*$',pr.get('body') or '')
    if marker and marker.group(1)!=release_id:
        raise ReleaseInitError('RELEASE_ID_CONFLICT','PR contains a different correlation ID','Review PR body and release history; do not overwrite automatically')
    return PRInitialization('reused' if marker else 'existing-unlinked',release_id,pr.get('url'),repo,branch)


def initialize(target,execute=False,runner=_run):
    root=Path(target).resolve()
    try:
        config=load_config(root/'.release-harness/config.yaml')
    except (ConfigurationError,OSError) as exc:
        raise ReleaseInitError('CONFIG_INVALID','Release configuration is missing or invalid','Run release-harness validate and correct .release-harness/config.yaml') from exc
    if not (root/'pom.xml').is_file():
        raise ReleaseInitError('NOT_MAVEN','pom.xml not found','Select the Java Maven project root')
    def run(*args):return runner(list(args),root)
    if run('git','rev-parse','--is-inside-work-tree')!='true' or Path(run('git','rev-parse','--show-toplevel')).resolve()!=root:
        raise ReleaseInitError('NOT_REPOSITORY_ROOT','Target is not the Git repository root','Pass the repository root as --target')
    branch=run('git','symbolic-ref','--quiet','--short','HEAD')
    base=config['release']['target_branch']
    if not branch or branch==base:
        raise ReleaseInitError('BRANCH_INVALID','Current branch is not a feature branch','Checkout a feature branch distinct from '+base)
    if run('git','status','--porcelain'):
        raise ReleaseInitError('WORKTREE_DIRTY','Uncommitted changes detected','Commit or stash changes, then retry')
    repo=_slug(run('git','remote','get-url','origin'))
    run('gh','auth','status','--hostname','github.com')
    try:
        info=json.loads(run('gh','repo','view',repo,'--json','nameWithOwner,viewerPermission,defaultBranchRef,isArchived'))
    except (ValueError,TypeError) as exc:
        raise ReleaseInitError('REPOSITORY_LOOKUP_FAILED','Invalid repository metadata','Check gh repo view and GitHub access') from exc
    if info.get('nameWithOwner','').lower()!=repo.lower() or info.get('isArchived') is not False:
        raise ReleaseInitError('REPOSITORY_INVALID','Repository mismatch or archived','Verify origin and repository status')
    if info.get('viewerPermission') not in ('WRITE','MAINTAIN','ADMIN'):
        raise ReleaseInitError('PERMISSION_DENIED','Repository write permission is required','Ask repository owner for appropriate access')
    if (info.get('defaultBranchRef') or {}).get('name')!=base:
        raise ReleaseInitError('BASE_MISMATCH','Target does not match default branch','Correct release.target_branch in config.yaml')
    remote=run('git','ls-remote','--heads','origin',f'refs/heads/{branch}').split()
    if not remote or remote[0]!=run('git','rev-parse','HEAD'):
        raise ReleaseInitError('BRANCH_NOT_SYNCED','Remote branch missing or differs from local HEAD','Push feature branch explicitly using git push -u origin HEAD')
    release_id='REL-'+str(uuid5(NAMESPACE_URL,f'github.com/{repo.lower()}/{base}/{branch}')).upper()
    pr=_matching_prs(run,repo,branch,base)
    if pr:return _existing(pr,release_id,repo,branch)
    if not execute:return PRInitialization('would-create',release_id,None,repo,branch)
    body=f'Release initialization for {branch} into {base}.\n\nRelease-Correlation-ID: {release_id}\n\nHuman review and required checks remain mandatory.'
    try:
        url=run('gh','pr','create','--repo',repo,'--head',branch,'--base',base,'--title',f'Release: {branch}','--body',body)
    except (ConfigurationError,ReleaseInitError) as exc:
        # A race or a lost response may have occurred. Query once before declaring failure.
        try:
            pr=_matching_prs(run,repo,branch,base)
        except (ConfigurationError,ReleaseInitError):
            pr=None
        if pr:return _existing(pr,release_id,repo,branch)
        raise ReleaseInitError('PR_CREATE_UNCERTAIN','PR creation failed and no matching PR was confirmed','Inspect GitHub PRs manually before retrying; do not create blindly') from exc
    if not re.fullmatch(r'https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/[0-9]+',url):
        raise ReleaseInitError('PR_RESPONSE_UNCERTAIN','Unexpected PR creation response','Inspect GitHub PRs manually before retrying')
    return PRInitialization('created',release_id,url,repo,branch)

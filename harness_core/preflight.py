"""Read-only release preflight. No PR, push, or deployment mutations."""
from dataclasses import dataclass
from pathlib import Path
import json
import re
import subprocess
from urllib.parse import urlparse
from .config import ConfigurationError, load_config

REPO_PATTERN = re.compile(r'^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$')
SERVICE_PATTERN = re.compile(r'^[a-z][a-z0-9-]{0,48}[a-z0-9]$|^[a-z]$')

@dataclass(frozen=True)
class PreflightResult:
    repository: str
    branch: str
    target_branch: str
    permission: str
    deployment_provider: str


def run_command(args, cwd):
    try:
        result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=20, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ConfigurationError(f"Unable to execute {args[0]}: {type(exc).__name__}") from exc
    if result.returncode:
        raise ConfigurationError(f"{args[0]} command failed ({result.returncode}); check Git/GitHub CLI setup and access")
    return result.stdout.strip()


def parse_origin(value):
    value = value.strip()
    if value.startswith('git@github.com:'):
        slug = value[len('git@github.com:'):]
    elif value.startswith('ssh://git@github.com/'):
        slug = value[len('ssh://git@github.com/'):]
    else:
        parsed = urlparse(value)
        if parsed.scheme != 'https' or parsed.hostname != 'github.com' or parsed.username or parsed.password or parsed.port:
            raise ConfigurationError('origin must be a github.com HTTPS or SSH repository URL')
        slug = parsed.path.lstrip('/')
    slug = slug.removesuffix('.git')
    if not REPO_PATTERN.fullmatch(slug) or '..' in slug:
        raise ConfigurationError('Invalid GitHub origin repository path')
    return slug


def validate_deployment(deployment):
    if deployment.get('provider') != 'gcp-cloud-run':
        raise ConfigurationError('MVP requires gcp-cloud-run deployment provider')
    dev, prod = deployment.get('dev_service'), deployment.get('prod_service')
    for key, value in [('dev_service', dev), ('prod_service', prod)]:
        if not isinstance(value, str) or not SERVICE_PATTERN.fullmatch(value) or value.startswith('replace-'):
            raise ConfigurationError(f'deployment.{key} must be a configured Cloud Run service name')
    if dev == prod:
        raise ConfigurationError('DEV and PROD service names must differ')


def validate_preflight(project_dir, config_path, runner=run_command):
    project_dir = Path(project_dir).resolve()
    config = load_config(config_path)
    validate_deployment(config['deployment'])
    if config['project']['name'].startswith('replace-') or any(x.startswith('replace-') for x in config['review']['reviewers']):
        raise ConfigurationError('Replace project and reviewer template placeholders before preflight')
    if not (project_dir / 'pom.xml').is_file():
        raise ConfigurationError('Project must contain pom.xml')
    def cmd(*args):
        return runner(list(args), project_dir)
    if cmd('git', 'rev-parse', '--is-inside-work-tree') != 'true':
        raise ConfigurationError('Not inside a Git working tree')
    top = Path(cmd('git', 'rev-parse', '--show-toplevel')).resolve()
    if top != project_dir:
        raise ConfigurationError('Project directory must be the Git repository root')
    branch = cmd('git', 'symbolic-ref', '--quiet', '--short', 'HEAD')
    target = config['release']['target_branch']
    if branch == target:
        raise ConfigurationError('Switch to a feature branch; cannot initiate a PR from target branch')
    if not branch or branch == 'HEAD':
        raise ConfigurationError('Detached HEAD is not eligible for release initiation')
    slug = parse_origin(cmd('git', 'remote', 'get-url', 'origin'))
    cmd('gh', 'auth', 'status', '--hostname', 'github.com')
    try:
        remote = json.loads(cmd('gh', 'repo', 'view', slug, '--json', 'nameWithOwner,viewerPermission,defaultBranchRef,isArchived'))
    except (ValueError, TypeError) as exc:
        raise ConfigurationError('GitHub repository metadata is invalid') from exc
    if remote.get('nameWithOwner', '').lower() != slug.lower():
        raise ConfigurationError('GitHub repository identity mismatch')
    if remote.get('isArchived') is not False:
        raise ConfigurationError('Repository is archived or archive state unknown')
    if remote.get('viewerPermission') not in ('WRITE', 'MAINTAIN', 'ADMIN'):
        raise ConfigurationError('GitHub user lacks repository write permission')
    default = remote.get('defaultBranchRef') or {}
    if default.get('name') != target:
        raise ConfigurationError('Configured target branch must match GitHub default branch for MVP')
    return PreflightResult(slug, branch, target, remote['viewerPermission'], config['deployment']['provider'])

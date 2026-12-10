"""Safe installation/upgrade of the caller workflow; does not alter GitHub settings."""
from pathlib import Path
from shutil import copy2

class WorkflowInstallError(ValueError):
    pass


def install_pr_caller(target: str | Path, *, upgrade: bool = False) -> str:
    root = Path(target).resolve()
    if not (root / 'pom.xml').is_file():
        raise WorkflowInstallError('Target must be a Java Maven repository containing pom.xml')
    source = Path(__file__).resolve().parent / 'templates/java-maven/.github/workflows/pr-validation.yml'
    destination = root / '.github/workflows/pr-validation.yml'
    if not source.is_file():
        raise WorkflowInstallError('Bundled caller workflow template is missing')
    expected = source.read_bytes()
    if destination.exists():
        if destination.read_bytes() == expected:
            return 'already-installed'
        if not upgrade:
            raise WorkflowInstallError('Existing PR workflow differs; inspect changes and explicitly opt into upgrade')
        # Do not silently replace a custom workflow. Require manual review and replacement.
        raise WorkflowInstallError('Automatic replacement of customized PR workflows is not supported; review diff and update manually')
    destination.parent.mkdir(parents=True, exist_ok=True)
    copy2(source, destination)
    return 'installed'

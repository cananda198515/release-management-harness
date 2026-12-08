"""Safe installation and validation commands; /initRelease is a later step."""
import argparse
from pathlib import Path
import shutil
import sys
from .config import ConfigurationError, load_config
from . import __version__

TEMPLATE_ROOT = Path(__file__).resolve().parent / "templates" / "java-maven"


def install(target: Path):
    target = target.resolve()
    if not target.is_dir():
        raise ConfigurationError(f"Target directory does not exist: {target}")
    if not (target / "pom.xml").is_file():
        raise ConfigurationError("Target must be a Java Maven repository containing pom.xml")
    source_files = [p for p in TEMPLATE_ROOT.rglob('*') if p.is_file()]
    if not source_files:
        raise ConfigurationError("Template files unavailable; run from the source checkout")
    # Preflight every path before writing anything; never overwrite existing files.
    conflicts = [str(p.relative_to(TEMPLATE_ROOT)) for p in source_files if (target / p.relative_to(TEMPLATE_ROOT)).exists()]
    if conflicts:
        raise ConfigurationError("Installation stopped; existing files would be overwritten: " + ', '.join(conflicts))
    for source in source_files:
        dest = target / source.relative_to(TEMPLATE_ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
    return len(source_files)


def main(argv=None):
    parser = argparse.ArgumentParser(prog='release-harness')
    parser.add_argument('--version', action='version', version=__version__)
    sub = parser.add_subparsers(dest='command', required=True)
    init = sub.add_parser('install', help='Install starter files in an existing Java Maven repository')
    init.add_argument('--target', required=True)
    check = sub.add_parser('validate', help='Validate project configuration')
    check.add_argument('--config', required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'install':
            count = install(Path(args.target))
            print(f'Installed {count} starter files. Edit .release-harness/config.yaml and run validate.')
        else:
            load_config(args.config)
            print('Configuration valid')
        return 0
    except ConfigurationError as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())

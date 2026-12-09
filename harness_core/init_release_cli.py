"""CLI entry point for init-release; existing harness CLI can delegate to main()."""
import argparse
from .config import ConfigurationError
from .init_release import initialize

def main(argv=None):
    parser=argparse.ArgumentParser(description='Initialize a GitHub release PR')
    parser.add_argument('--target',required=True)
    parser.add_argument('--execute',action='store_true',help='Explicitly create PR if missing; default is dry-run')
    args=parser.parse_args(argv)
    try:
        result=initialize(args.target,execute=args.execute)
    except ConfigurationError as exc:
        parser.exit(2,f'ERROR: {exc}\n')
    print(f'{result.action}: {result.repository}/{result.branch}')
    print(f'Release ID: {result.release_id}')
    print(f'PR: {result.url or "not created"}')
    return 0

if __name__=='__main__':
    raise SystemExit(main())

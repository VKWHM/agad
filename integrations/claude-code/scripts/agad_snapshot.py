"""Compare scoped working files without writing Git objects, indexes or approvals."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess


def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', '--literal-pathspecs', *args])


def roots(values):
    paths = set()
    for value in values:
        path = Path(value)
        if (not path.parts or path.is_absolute() or '..' in path.parts or '.git' in path.parts
                or any(c in value for c in '*?[]')):
            raise ValueError(f'expected literal repository-relative path: {value!r}')
        paths.add(path)
    return sorted(paths)


def digest(context, paths):
    result = hashlib.sha256(json.dumps(context).encode())
    if not paths:
        return result.hexdigest()
    listing = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', *paths)
    names = {Path(os.fsdecode(name)) for name in listing.split(b'\0') if name}
    for root in paths:
        if root.exists() and not any(name.is_relative_to(root) for name in names):
            raise ValueError(f'empty or ignored scope: {root}')
    checked = set()
    for path in sorted(names):
        for parent in path.parents:
            if parent in checked:
                break
            if parent.is_symlink():
                raise ValueError(f'symlink in scope: {parent}')
            checked.add(parent)
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            continue  # Deleted files are absent whether staged or not.
        if not stat.S_ISREG(mode):
            raise ValueError(f'not a regular working file: {path}')
        with path.open('rb') as source:
            content = hashlib.file_digest(source, 'sha256').hexdigest()
        result.update(json.dumps([str(path), bool(mode & stat.S_IXUSR), content]).encode())
    return result.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        'Run at the Git root with edits paused. Literal disjoint paths only. Includes tracked '
        'and non-ignored untracked files. Not for sparse checkouts, ignored inputs, symlinks, '
        'submodules or mixed production/test files. A comparison is not approval.'))
    parser.add_argument('change')
    parser.add_argument('revision', type=int)
    parser.add_argument('--production', action='append', required=True, metavar='PATH')
    parser.add_argument('--test', action='append', default=[], metavar='PATH')
    parser.add_argument('--against', metavar='CANDIDATE:DELIVERY')
    parser.add_argument('--checkpoint', choices=['submission', 'pre-test', 'report', 'pre-acceptance'],
                        default='submission', help='observation label only; does not advance a gate')
    args = parser.parse_args()
    if args.against is not None and not re.fullmatch('[0-9a-f]{64}:[0-9a-f]{64}', args.against):
        parser.error('expected the previous SHA-256 pair')
    if args.revision < 1 or not args.change.strip():
        parser.error('expected a change ID and positive revision')
    try:
        if git('rev-parse', '--show-prefix') != b'\n':
            parser.error('run from the repository root')
        production, tests = roots(args.production), roots(args.test)
        for p in production:
            for t in tests:
                if p.is_relative_to(t) or t.is_relative_to(p):
                    parser.error(f'overlapping production and test scope: {p}, {t}')
        scope = [args.change, args.revision, list(map(str, production)), list(map(str, tests))]
        candidate = digest(scope, production)
        delivery = digest(candidate, tests)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))

    status = 'snapshot'
    if args.against:
        old_candidate, old_delivery = args.against.split(':')
        if old_candidate != candidate:
            status = 'candidate-changed'
        elif old_delivery != delivery:
            status = 'tests-changed'
        else:
            status = 'unchanged'
    print(json.dumps({'change': args.change, 'revision': args.revision,
                      'checkpoint': args.checkpoint, 'status': status,
                      'snapshot': f'{candidate}:{delivery}'}))


if __name__ == '__main__':
    main()

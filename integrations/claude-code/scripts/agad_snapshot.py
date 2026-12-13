"""Compare scoped working files without writing Git objects, indexes or approvals."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys


SHA256 = '[0-9a-f]{64}'


def git(*args, data=None):
    return subprocess.check_output(['git', '--no-optional-locks',
                                    '-c', 'core.fsmonitor=false', '-c', 'core.untrackedCache=false', *args],
                                   input=data)


def relative_path(value):
    path = Path(value)
    if (not path.parts or path.is_absolute() or '..' in path.parts or '\0' in value
            or any(part.casefold() == '.git' for part in path.parts)):
        raise ValueError(f'expected literal repository-relative path: {value!r}')
    return path


def roots(values):
    paths = set()
    for value in values:
        path = relative_path(value)
        if any(c in value for c in '*?[]'):
            raise ValueError(f'expected literal repository-relative path: {value!r}')
        paths.add(path)
    return sorted(paths)


def overlaps(a, b):
    return a.is_relative_to(b) or b.is_relative_to(a)


def check_parents(path, checked):
    for parent in path.parents:
        if parent in checked:
            break
        if parent.is_symlink():
            raise ValueError(f'symlink in scope: {parent}')
        checked.add(parent)


def working_file(path, checked, *, deleted=False, inspect_only=False):
    check_parents(path, checked)
    try:
        mode = path.lstat().st_mode
    except (FileNotFoundError, NotADirectoryError):
        return None
    if deleted and stat.S_ISDIR(mode):
        return None  # A file deleted at this name may have been replaced by a directory.
    if not stat.S_ISREG(mode):
        raise ValueError(f'not a regular working file: {path}')
    if inspect_only:
        return None
    with path.open('rb') as source:
        content = hashlib.file_digest(source, 'sha256').hexdigest()
    return bool(mode & stat.S_IXUSR), content


def scoped_files(paths, checked, changed, *, dirty_only):
    if not paths:
        return {}
    listing = git('--literal-pathspecs', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', *paths)
    names = {relative_path(os.fsdecode(name)) for name in listing.split(b'\0') if name}
    missing = []
    for root in paths:
        check_parents(root, checked)
        if root.is_symlink():
            raise ValueError(f'not a regular working file: {root}')
        if any(parent.exists() and not parent.is_dir() for parent in root.parents):
            raise ValueError(f'not a directory above scope: {root}')
        if (not any(name.is_relative_to(root) for name in names)
                and not any(name.is_relative_to(root) and is_deletion(index) for name, index in changed.items())):
            if root.exists():
                raise ValueError(f'empty or ignored scope: {root}')
            # check-ignore takes filenames, not literal pathspec magic. Protect leading colons.
            missing.append(b'./' + os.fsencode(root))
    if missing:
        try:
            ignored = git('check-ignore', '-z', '--stdin', data=b'\0'.join(missing) + b'\0')
        except subprocess.CalledProcessError as exc:
            if exc.returncode != 1:
                raise
        else:
            name = os.fsdecode(ignored.split(b'\0', 1)[0])
            raise ValueError(f'ignored scope: {name}')
    return {path: working_file(path, checked, deleted=is_deletion(changed.get(path)),
                               inspect_only=dirty_only and path not in changed) for path in sorted(names)}


def digest(context, files):
    result = hashlib.sha256(json.dumps(context).encode())
    for path, state in files.items():
        if state is not None:
            result.update(json.dumps([str(path), *state]).encode())
    return result.hexdigest()


def check_external_filters(index):
    # A status refresh may run a repository's clean/process commands. Refuse active
    # external filters rather than executing them or treating filtered bytes as dirty.
    drivers = set()
    for entry in git('config', '--null', '--list').split(b'\0'):
        key, _, value = entry.partition(b'\n')
        prefix, _, setting = key.rpartition(b'.')
        if value and prefix.startswith(b'filter.') and setting in (b'clean', b'process'):
            drivers.add(prefix[len(b'filter.'):])
    if not drivers or not index:
        return
    attrs = git('check-attr', '-z', '--stdin', 'filter', data=b'\0'.join(index) + b'\0').split(b'\0')
    for name, driver in zip(attrs[::3], attrs[2::3]):
        if driver in drivers:
            raise ValueError(f'cannot inspect external Git filter on {os.fsdecode(name)}')


def change_set():
    """Collect Git-visible staged, unstaged and nonignored untracked paths, not diffs."""
    unknown = set()
    index = set()
    for entry in git('ls-files', '-v', '--stage', '-z').split(b'\0'):
        if not entry:
            continue
        meta, name = entry.split(b'\t', 1)
        flag, mode, _, _ = meta.split(b' ')
        index.add(name)
        # These entries may be omitted from status, even if their worktree is dirty.
        if flag.islower() or flag == b'S' or mode == b'160000':
            unknown.add(relative_path(os.fsdecode(name)))
    check_external_filters(index)
    status = git('status', '--porcelain=v2', '-z', '--branch', '--no-ahead-behind',
                 '--no-renames', '--untracked-files=all', '--ignore-submodules=dirty')
    head = None
    changed = {}
    for entry in status.split(b'\0'):
        if entry.startswith(b'# branch.oid '):
            head = entry.removeprefix(b'# branch.oid ').decode('ascii')
        elif entry.startswith(b'1 '):
            _, xy, submodule, head_mode, index_mode, _, _, index_oid, name = entry.split(b' ', 8)
            path = relative_path(os.fsdecode(name))
            if submodule != b'N...' or b'160000' in (head_mode, index_mode):
                unknown.add(path)
            else:
                changed[path] = [xy.decode('ascii'), index_mode.decode('ascii'), index_oid.decode('ascii')]
        elif entry.startswith(b'? '):
            name = entry[2:]
            path = relative_path(os.fsdecode(name))
            if name.endswith(b'/'):
                unknown.add(path)  # An untracked embedded repository, not its contents.
            else:
                changed.setdefault(path, None)  # May also be staged for deletion.
        elif entry.startswith(b'u '):
            unknown.add(relative_path(os.fsdecode(entry.split(b' ', 10)[-1])))
        elif entry and not entry.startswith(b'# '):
            raise ValueError('unrecognized Git status record')
    if head != '(initial)' and (head is None or not re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}', head)):
        raise ValueError('could not identify Git HEAD')
    return head, changed, unknown


def is_deletion(index):
    return index is not None and 'D' in index[0]


def fingerprint(index, working):
    return hashlib.sha256(json.dumps([index, working]).encode()).hexdigest()


def states(scoped, changed, unknown, checked):
    # HEAD anchors clean paths. Never copy a per-file inventory of the clean tree into chat.
    observed = {str(path): fingerprint(changed[path], state) for path, state in scoped.items()
                if path in changed}
    for path, index in changed.items():
        if path in scoped or path in unknown:
            continue
        try:
            observed[str(path)] = fingerprint(index, working_file(path, checked, deleted=is_deletion(index)))
        except ValueError:
            unknown.add(path)
    observed.update((str(path), None) for path in unknown)
    return observed


def unique_members(pairs):
    members = dict(pairs)
    if len(members) != len(pairs):
        raise ValueError('duplicate baseline field or path')
    return members


def load_baseline(source, context):
    if source == '-':
        baseline = json.load(sys.stdin, object_pairs_hook=unique_members)
    else:
        with open(source, encoding='utf-8') as baseline_file:
            baseline = json.load(baseline_file, object_pairs_hook=unique_members)
    if not isinstance(baseline, dict) or set(baseline) != {'context', 'paths'}:
        raise ValueError('invalid baseline document')
    if json.dumps(baseline['context'], sort_keys=True) != json.dumps(context, sort_keys=True):
        raise ValueError('baseline does not match worktree, HEAD, change, revision, scope or format')
    if not isinstance(baseline['paths'], dict):
        raise ValueError('invalid baseline paths')
    for name, state in baseline['paths'].items():
        if (str(relative_path(name)) != name
                or (state is not None and (not isinstance(state, str) or not re.fullmatch(SHA256, state)))):
            raise ValueError(f'invalid baseline entry: {name!r}')
    return baseline['paths']


def classify(previous, current, scopes):
    report = {group: [] for group in (*scopes, 'pre-existing-unrelated', 'out-of-scope', 'unknown')}
    for name in sorted(previous.keys() | current.keys()):
        if ((name in previous and previous[name] is None) or (name in current and current[name] is None)):
            report['unknown'].append(name)
            continue
        path = Path(name)
        group = next((group for group, paths in scopes.items() if any(path.is_relative_to(root) for root in paths)), None)
        if previous.get(name) != current.get(name):
            report[group or 'out-of-scope'].append(name)
        elif group is None:
            report['pre-existing-unrelated'].append(name)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        'Run at the Git root with edits paused. Literal disjoint paths only. Includes tracked '
        'and non-ignored untracked files. Not for sparse checkouts, ignored inputs, symlinks, '
        'submodules or mixed production/test files in scope. A comparison is not approval or attribution.'))
    parser.add_argument('change')
    parser.add_argument('revision', type=int)
    parser.add_argument('--production', action='append', required=True, metavar='PATH')
    parser.add_argument('--test', action='append', default=[], metavar='PATH')
    parser.add_argument('--docs', action='append', default=[], metavar='PATH', help='authorized documentation scope')
    baseline_mode = parser.add_mutually_exclusive_group()
    baseline_mode.add_argument('--capture-baseline', action='store_true', help='print baseline JSON before work')
    baseline_mode.add_argument('--baseline', metavar='FILE', help='compare to a captured baseline (use - for stdin)')
    parser.add_argument('--against', metavar='CANDIDATE:DELIVERY')
    parser.add_argument('--checkpoint', choices=['submission', 'pre-test', 'report', 'pre-acceptance'],
                        default='submission', help='observation label only; does not advance a gate')
    args = parser.parse_args()
    if args.against is not None and not re.fullmatch(f'{SHA256}:{SHA256}', args.against):
        parser.error('expected the previous SHA-256 pair')
    if args.capture_baseline and args.against:
        parser.error('--capture-baseline cannot be combined with --against')
    if args.revision < 1 or not args.change.strip():
        parser.error('expected a change ID and positive revision')
    try:
        if git('rev-parse', '--show-prefix') != b'\n':
            raise ValueError('run from the repository root')
        scopes = {'production': roots(args.production), 'tests': roots(args.test), 'docs': roots(args.docs)}
        declared = [(group, root) for group, paths in scopes.items() for root in paths]
        for i, (group, root) in enumerate(declared):
            for other_group, other in declared[i + 1:]:
                if group != other_group and overlaps(root, other):
                    raise ValueError(f'overlapping {group} and {other_group} scope: {root}, {other}')
        checked = set()
        changes = None
        changed, unknown = {}, set()
        if args.baseline is not None or args.capture_baseline:
            head, changed, unknown = change_set()
            context = {
                'version': 1, 'worktree': os.getcwd(), 'head': head, 'change': args.change,
                'git_dir': os.fsdecode(git('rev-parse', '--absolute-git-dir').removesuffix(b'\n')),
                'index': os.path.abspath(os.fsdecode(git('rev-parse', '--git-path', 'index').removesuffix(b'\n'))),
                'revision': args.revision, 'scopes': {group: list(map(str, paths)) for group, paths in scopes.items()},
            }
            previous = load_baseline(args.baseline, context) if args.baseline is not None else None
            for path in sorted(unknown):
                if any(overlaps(path, root) for _, root in declared):
                    raise ValueError(f'cannot inspect unsupported path in scope: {path}')
        files = {group: scoped_files(paths, checked, changed, dirty_only=args.capture_baseline or group == 'docs')
                 for group, paths in scopes.items()}
        if args.baseline is not None or args.capture_baseline:
            scoped = {path: state for group in files.values() for path, state in group.items()}
            for path in changed.keys() - scoped.keys() - unknown:
                if any(path.is_relative_to(root) for _, root in declared):
                    scoped[path] = working_file(path, checked, deleted=is_deletion(changed[path]))
            current = states(scoped, changed, unknown, checked)
            if args.capture_baseline:
                print(json.dumps({'context': context, 'paths': current}, sort_keys=True))
                return
            changes = classify(previous, current, scopes)
        scope = [args.change, args.revision, list(map(str, scopes['production'])), list(map(str, scopes['tests']))]
        candidate = digest(scope, files['production'])
        delivery = digest(candidate, files['tests'])
    except (OSError, ValueError, RecursionError, subprocess.CalledProcessError) as exc:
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
    result = {'change': args.change, 'revision': args.revision, 'checkpoint': args.checkpoint,
              'status': status, 'snapshot': f'{candidate}:{delivery}'}
    if changes is not None:
        result['scope_changes'] = changes
    print(json.dumps(result))


if __name__ == '__main__':
    main()

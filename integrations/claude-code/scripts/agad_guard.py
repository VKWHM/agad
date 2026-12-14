"""Claude hook: compare tool requests with a worker's pinned assignment, never grant permission."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sys


WRITERS = {'implementer', 'test-engineer', 'test-worker', 'documentation-steward'}
READERS = {'business-reviewer', 'decision-partner', 'scout', 'test-planner'}
MUTATIONS = {'Edit', 'Write', 'MultiEdit', 'NotebookEdit'}
SHELLS = {'Bash', 'PowerShell'}
SUFFIX = '.agad.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def field(data, key):
    value = data.get(key)
    require(isinstance(value, str) and value.strip(), f'missing {key}')
    return value


def literal(root, name):
    path = Path(name)
    require(path.parts and '..' not in path.parts and not any(c in name for c in '*?[]'),
            'use literal paths without traversal or patterns')
    path = root / path
    require(path != root and path.is_relative_to(root) and path.resolve() == path,
            'path outside workspace or through a symlink')
    require(not any(p.casefold() == '.git' for p in path.relative_to(root).parts), 'Git metadata is not scope')
    if path.exists():
        require(path.is_file() and path.stat().st_nlink == 1, 'expected a regular, unlinked file')
    return path


def planning_dir(root):
    path = root / os.environ.get('AGAD_PLAN_DIR', '.omc/plans')
    require(path.is_relative_to(root) and path != root and path.resolve() == path
            and '.git' not in (p.casefold() for p in path.parts), 'invalid AGAD_PLAN_DIR')
    return path


def assignment(root, path, role):
    require(path.parent == planning_dir(root) and path.name.endswith(SUFFIX), 'wrong assignment location')
    with path.open('rb') as snapshot:
        generation = os.fstat(snapshot.fileno()).st_mtime_ns
        raw = snapshot.read()
    data = json.loads(raw)
    require(data.get('state') == 'active', 'assignment on hold or closed')
    require(path.name == field(data, 'change') + SUFFIX, 'change mismatch')
    require(type(data.get('revision')) is int and data['revision'] > 0, 'invalid revision')
    require(data.get('risk') in ('trivial', 'routine', 'standard', 'critical'), 'invalid risk')
    field(data, 'assignment')
    field(data, 'authority')
    contract = literal(root, field(data, 'contract'))
    require(contract != path and contract.is_relative_to(path.parent), 'expected separate approved contract')
    with contract.open('rb') as source:
        digest = hashlib.file_digest(source, 'sha256').hexdigest()
    require(digest == field(data, 'sha256'), 'approved contract changed')
    grants = data['grants']
    require(role in grants and set(grants) <= WRITERS, 'role not assigned')
    if 'implementer' in grants:
        require(not {'test-engineer', 'test-worker'}.intersection(grants), 'production and verification overlap')
        if data['risk'] == 'critical':
            field(data, 'planning')
    if {'test-engineer', 'test-worker'}.intersection(grants):
        for key in ('candidate', 'review', 'test_authority'):
            field(data, key)
        require('test-engineer' in grants, 'worker needs Test Engineer ownership')
    owners = {}
    for owner, grant in grants.items():
        ids = grant['outcomes']
        require(isinstance(ids, list) and ids and all(isinstance(x, str) and x.strip() for x in ids),
                'missing assigned outcome IDs')
        require(isinstance(grant['files'], list), 'expected a file list')
        for name in grant['files']:
            require(isinstance(name, str) and not Path(name).is_absolute(), 'expected relative file')
            target = literal(root, name)
            require(not target.is_relative_to(path.parent) and target not in owners,
                    'planning records or overlapping writer scope')
            owners[target] = owner
    commands = grants[role]['checks']
    require(isinstance(commands, list), 'expected check argv lists')
    for argv in commands:
        require(isinstance(argv, list) and argv and all(isinstance(arg, str) and '\n' not in arg for arg in argv)
                and argv[0] and '=' not in argv[0], 'invalid check argv')
    # Replacing a held record with a byte-identical old grant must not revive a worker.
    return f'{generation}:{hashlib.sha256(raw).hexdigest()}', owners, commands


def worker_state(event):
    # Only paths and digests, not source, prompts, credentials or approval text.
    session = field(event, 'session_id')
    worker = field(event, 'agent_id') if 'agent_id' in event else 'main'
    require(all(re.fullmatch('[a-zA-Z0-9_-]+', value) for value in (session, worker)), 'invalid worker identity')
    folder = Path.home() / '.claude' / 'agad-bindings' / session
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    return folder / worker, folder / (worker + '.ready')


def _diagnostic(root, command):
    # Parse a small literal grammar, not arbitrary shell or project executables.
    if command == 'pwd':
        return True
    for prefix, count in (('/usr/bin/wc -l ', 1), ('/usr/bin/diff -u ', 2)):
        if command.startswith(prefix):
            names = command[len(prefix):].split(' ')
            return len(names) == count and all(
                re.fullmatch(r'[A-Za-z0-9_.][A-Za-z0-9_./-]*', name)
                and literal(root, name).is_file() for name in names)
    return False


def guard(event, standalone=False):
    role = event.get('agent_type', '')
    if not role:
        return
    if not standalone:
        if not role.startswith('agad:'):
            return
        role = role[5:]
    if role not in WRITERS | READERS | {'architect'}:
        return
    kind = event['hook_event_name']
    if kind == 'SubagentStart':
        if role in WRITERS:
            _, ready = worker_state(event)
            ready.unlink(missing_ok=True)
        return
    tool = event['tool_name']
    args = event['tool_input']
    root = Path(field(event, 'cwd')).resolve(strict=True)
    if kind == 'PostToolUse':
        if role not in WRITERS or tool != 'Read' or not args.get('file_path', '').endswith(SUFFIX):
            return
        pin, ready = worker_state(event)
        ready.unlink(missing_ok=True)
        require('offset' not in args and 'limit' not in args, 'read the full assignment')
        path = literal(root, field(args, 'file_path'))
        fingerprint, _, _ = assignment(root, path, role)
        binding = [str(root), role, str(path), fingerprint]
        if not pin.exists():
            with pin.open('x') as output:
                json.dump(binding, output)
        require(json.loads(pin.read_text()) == binding, 'changed assignment: use a fresh worker')
        ready.touch()
        return
    if tool in SHELLS:
        command = field(args, 'command')
        require(not re.search(r'GIT_INDEX_FILE|\bgit\s+(?:add|stage|read-tree|write-tree|update-index)\b', command),
                'no staging or scratch indexes; use agad_snapshot.py or immutable diff evidence')
    if role in READERS:
        require(tool not in MUTATIONS and not (role == 'test-planner' and tool in SHELLS | {'Agent', 'Task'}),
                'read-only role; missing discovery tools are not shell permission')
        return
    if role == 'architect':
        if tool in MUTATIONS:
            path = literal(root, field(args, 'file_path'))
            require(path.is_relative_to(planning_dir(root)) and (path.suffix in ('.md', '.toml')
                    or path.name.endswith(SUFFIX)), 'Architect writes only planning records')
        if tool in ('Agent', 'Task'):
            require(args.get('subagent_type', '').split(':')[-1] != 'test-worker', 'delegate to Test Engineer')
        return
    if tool not in MUTATIONS | SHELLS | {'Agent', 'Task'}:
        return
    pin, ready = worker_state(event)
    require(pin.is_file() and ready.is_file(), 'read the full current <change>.agad.json before acting or resuming')
    base, bound_role, name, expected = json.loads(pin.read_text())
    require(str(root) == base and role == bound_role, 'worker or workspace mismatch')
    fingerprint, owners, commands = assignment(root, literal(root, name), role)
    require(fingerprint == expected, 'stale assignment: stop and report; use a fresh worker')
    if tool in MUTATIONS:
        require(tool in ('Write', 'Edit') and owners.get(literal(root, field(args, 'file_path'))) == role,
                'outside assigned files: stop before editing and report the required change')
    elif tool in SHELLS:
        require(tool == 'Bash' and role != 'documentation-steward' and not args.get('dangerouslyDisableSandbox')
                and (any(command == shlex.join(argv) for argv in commands) or _diagnostic(root, command)),
                'use exact assigned checks, literal read-only diagnostics or native read tools')
    else:
        target = args.get('subagent_type', '')
        if not standalone:
            require(target.startswith('agad:'), 'use the installed AGAD role')
            target = target[5:]
        require(role != 'test-worker' and (target == 'scout' or (role == 'test-engineer' and target == 'test-worker')),
                'not an eligible delegation')


def standalone_settings():
    script = Path(__file__).resolve()
    folder = script.parents[1] / 'hooks'
    source = folder / ('agad.json' if script.parents[1].name == '.claude' else 'hooks.json')
    hooks = json.loads(source.read_text())['hooks']
    for event, groups in hooks.items():
        for group in groups:
            if event == 'SubagentStart':
                group['matcher'] = group['matcher'].replace('^agad:', '^', 1)
            for hook in group['hooks']:
                hook['command'] = shlex.join(['python3', '-I', str(script), '--standalone'])
    return {'hooks': hooks}


if __name__ == '__main__':
    try:
        if sys.argv[1:] == ['--settings']:
            print(json.dumps(standalone_settings()))
        else:
            guard(json.load(sys.stdin), sys.argv[1:] == ['--standalone'])
    except (OSError, ValueError, TypeError, AttributeError, RuntimeError, KeyError) as exc:
        print(f'AGAD STOP: {exc}', file=sys.stderr)
        sys.exit(2)

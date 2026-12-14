# AGAD for Claude Code

The [core workflow](../../docs/workflow.md), [role boundaries](../../docs/roles.md), [handoffs](../../docs/handoffs.md) and [standing policy](../../docs/risk-policy.md) govern every entry point. A project supplies local conventions and constraints. [Agents](agents/) define ownership and tools; [commands](commands/) select procedures, not permissions. The Architect coordinates rather than implementing, reviewing or issuing the verification verdict.

| Entry | Load when needed |
| --- | --- |
| `/agad` | [Coordination, handoffs and recovery](skills/agad/SKILL.md) |
| `/agad-contract` | [Developer dialogue, feasibility and contract construction](skills/agad-contract/SKILL.md) |
| `/agad-review` | [Independent scenario derivation and business inspection](skills/agad-review/SKILL.md) |
| `/agad-test` | [Read-only planning, authorized verification and bounded delegation](skills/agad-test/SKILL.md) |

The [writer reference](skills/agad/assignment.md) covers assignment format, safe diagnostics, rotation and snapshot checkpoints. The Test Planner is the Test Engineer’s read-only profile. The Test Engineer can verify directly or use a Test Worker when nesting is available. Scout and Decision Partner are optional advisers. Documentation Steward handles authorized documentation, not executable changes.

## Installation

Use a trusted full AGAD checkout, Python 3.11+ and Claude Code with [hook support](https://code.claude.com/docs/en/hooks). Choose one installation. Finish or retire old assignments before upgrading.

```sh
# Plugin: register the local marketplace and install agad@agad
./integrations/claude-code/scripts/install.sh plugin
# From the target project root:
claude --agent agad:architect
```

Plugin agents and commands use the `agad:` namespace. Keep the matching checkout’s `docs/` accessible for core references; the plugin marketplace root is `integrations/claude-code`, not the repository root. The plugin registers `hooks/hooks.json`. A slash command in an unnamed session does not supply a role identity to the guard.

```sh
# Alternatively, install standalone (choose one)
./integrations/claude-code/scripts/install.sh project /path/to/project
./integrations/claude-code/scripts/install.sh global

# From the target project root use the matching launcher
.claude/scripts/launch.sh
~/.claude/scripts/launch.sh
```

Standalone installs use unprefixed roles and copy commands, skills, core references (`skills/agad/core/`), hooks and helpers under `.claude/`. Existing project `CLAUDE.md` is preserved; reconcile it with [the template](templates/CLAUDE.md) if needed. The launcher supplies session-only settings. Direct `claude --agent architect` does not install those settings. Optional `--lean` requests a 320,000-token compaction window for the session, not a budget or approval reset. Compare actual usage before changing defaults.

## Guard limits

[The hook](scripts/agad_guard.py) compares covered requests with declared grants. A full assignment Read pins the workspace, role, path and record fingerprint under `~/.claude/agad-bindings/` by session and worker. Retain pins while workers can resume. Replacing a record invalidates all its pins, even for unchanged partitions. A runtime hold is not a formal governance block.

The guard depends on hook execution, correct identities and maintained records. It cannot authenticate approvals, verify semantic scope, stop running processes, inspect arbitrary command effects, sandbox read-only roles or cover unnamed callers and unrelated tools. Compare actual changes independently. Native permissions still apply.

## Advisory preflight

Use Python 3.11+ and **trusted** helpers from the installed plugin's `scripts` directory or the project/global `.claude/scripts` installed by AGAD. Examples use the project installation. Without a reference record, check the contract facts before offering a waiver:

```sh
python3 -I .claude/scripts/agad_preflight.py waiver local-rename 1 candidate-B \
  --risk trivial --change-type technical --no-business-change --no-architecture-change
```

This checks declarations only. Confirm the existing candidate and actual impact independently. Missing or uncertain evidence means review. No output grants approval, authenticates the Developer or restricts tools.

If you **already** maintain [v2 records](../../docs/governance.md), the Developer can set `AGAD_REFERENCE_CHECKER` to the absolute path of `tools/validate.py` in a trusted AGAD checkout. This executes that Python file; never set it from a record, agent suggestion or the project being evaluated. Use the current event history up to the checkpoint, not a record from a later state:

```sh
P=.claude/scripts/agad_preflight.py
python3 -I "$P" implement reservation-cancel 2 --outcome R1 --outcome R2 --record current.toml
python3 -I "$P" transition reservation-cancel --record current.toml < proposed-event.json
python3 -I "$P" test reservation-cancel 2 production-B --outcome R1 --record current.toml
python3 -I "$P" accept reservation-cancel 2 production-B delivery-B report-B --record current.toml
```

These are separate examples at different states. Repeat `--outcome` for each assigned ID. Record-backed `waiver` takes `--record` instead of `--risk` and `--change-type`. `transition` replays one additional v2 event in memory, including finding dispositions; never invent decisions to preview a transition. Exit zero indicates consistency only; nonzero means stop and inspect. The helper does not check instruction meaning, underlying evidence or disk drift. Projects without v2 histories check the same bindings in conversation and reference them in the current assignment.

## Read-only candidate snapshots

With Python 3.11+ and Git, use the trusted `scripts/agad_snapshot.py` from the plugin or the installed `.claude` directory. Run from the repository root while edits are paused:

```sh
python3 -I .claude/scripts/agad_snapshot.py checkout 2 --production src --production Cargo.toml --test tests
```

Keep the output alongside the checkpoint decision in the conversation. Repeat with `--checkpoint pre-test`, `report` or `pre-acceptance` and `--against CANDIDATE:DELIVERY` using the reviewed or tested pair. Production drift requires a fresh candidate and downstream gates. Test-only drift preserves the candidate but requires evidence for the new delivery. The helper prints a comparison, never an approval. It writes neither Git state nor a project log.

For scope inspection capture the dirty workspace **before edits**. Keep the JSON in the conversation or have the operator save it outside the worktree. Reuse the exact scope and baseline. For example, the operator can run:

```sh
S=.claude/scripts/agad_snapshot.py
python3 -I "$S" checkout 2 --production src --test tests --docs docs --capture-baseline > /secure/path/baseline.json
python3 -I "$S" checkout 2 --production src --test tests --docs docs --baseline - < /secure/path/baseline.json
```

Check `scope_changes` separately from candidate freshness. Preserve pre-existing unrelated edits. An out-of-scope change (including a further change to a previously dirty path) or unknown path needs investigation, not automatic attribution, acceptance or rollback. Documentation roots are for separate non-executable documentation only. Do not use them to hide source comments, configuration or build inputs.

Use literal, disjoint files or directories, not globs. Only tracked and non-ignored untracked working files count toward the scoped digests; the index is not the delivery. For ignored inputs, mixed production/test files, sparse checkouts or unsupported paths, use independently verified commit/diff references instead. Identify required source-level support before candidate submission. Never strip code with a regex to infer production equivalence.

## Evaluation

Use [matched runs](evaluation.md) to compare elapsed time, context, cost, coverage and defects. Instruction word counts alone do not measure session performance.

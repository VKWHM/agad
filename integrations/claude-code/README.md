# AGAD for Claude Code

The [core workflow](../../docs/workflow.md), [role boundaries](../../docs/roles.md), [handoffs](../../docs/handoffs.md), [decision record](../../docs/decision-record.md), [external claims](../../docs/external-claims.md) and [standing policy](../../docs/risk-policy.md) govern every entry point. A project supplies local conventions and constraints. [Agents](agents/) define ownership and tools; [commands](commands/) select procedures, not permissions. The Architect coordinates rather than implementing, reviewing or issuing the verification verdict.

| Entry | Load when needed |
| --- | --- |
| `/agad` | [Coordination, handoffs and recovery](skills/agad/SKILL.md) |
| `/agad-contract` | [Developer dialogue, feasibility and contract construction](skills/agad-contract/SKILL.md) |
| `/agad-implement` | [Production changes, repairs, debugging and final inspection](skills/agad-implement/SKILL.md) |
| `/agad-review` | [Independent scenario derivation and business inspection](skills/agad-review/SKILL.md) |
| `/agad-test` | [Read-only planning, authorized verification and bounded delegation](skills/agad-test/SKILL.md) |

The Test Planner is the Test Engineer’s read-only profile. The Test Engineer can verify directly or use a Test Worker when nesting is available. Scout and Decision Partner are optional advisers. Documentation Steward handles authorized documentation, not executable changes.

## Installation

Use a trusted AGAD checkout and Claude Code. Choose one installation. The optional evidence helpers require Python 3.11+.

```sh
# Plugin: register the local marketplace and install agad@agad
./integrations/claude-code/scripts/install.sh plugin
# From the target project root:
claude --tools "Read,Glob,Grep,Edit,Write,Bash,Agent,WebSearch,WebFetch,AskUserQuestion" --agent agad:architect
```

Plugin agents and commands use the `agad:` namespace. Keep the matching checkout’s `docs/` accessible for core references; the plugin marketplace root is `integrations/claude-code`, not the repository root.

```sh
# Alternatively, install standalone (choose one)
./integrations/claude-code/scripts/install.sh project /path/to/project
./integrations/claude-code/scripts/install.sh global

# From the target project root use the matching launcher
.claude/scripts/launch.sh
~/.claude/scripts/launch.sh
```

Standalone installs use unprefixed roles and copy commands, skills, core references (`skills/agad/core/`), and optional helpers under `.claude/`. Existing project `CLAUDE.md` is preserved; reconcile it with [the template](templates/CLAUDE.md) if needed. Optional `--lean` requests a 320,000-token compaction window for the session, not a budget or approval reset. Compare actual usage before changing defaults.

When upgrading, refresh the plugin or rerun the standalone installer and start a new session. The updated launcher no longer loads the old AGAD hook settings. Standalone upgrades leave existing files in place, so remove any manual references to the old guard from your own settings if you added them.

## Targeted repository discovery

The plugin command above and the standalone launcher explicitly list the built-in tools used across AGAD roles. Claude Code can omit [Glob and Grep](https://code.claude.com/docs/en/tools-reference#glob-tool-behavior) by default on macOS, Linux and WSL when Bash is present. The launcher respects an explicit `--tools` selection or `--restricted`. Role restrictions and native permission checks still apply. Start a new session to pick up launch changes.

For a known location, Implementer reads the relevant lines directly. For broad discovery, Scout searches without shell access and returns source locations. Architect can supply those findings with the assignment if nested delegation is unavailable.

## External facts

Scout can open web pages with WebFetch when launched as an ordinary subagent. With [agent teams](https://code.claude.com/docs/en/agent-teams) enabled, an agent launched with a `name` becomes a teammate, which has no WebFetch in sessions that read pages through the built-in `web-fetch` subagent. Launch research Scouts without a name.

The Architect launches every role this way and continues it by agent ID. Named teammates also send a notice whenever they go idle, and each notice starts a new Architect turn. To rule teammates out entirely, set `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` to `0` in your settings `env`. Role definitions set the model and effort for each agent and take precedence over personal routing rules during AGAD work.

`agad_quote.py` checks that a quote appears on an https page:

```sh
python3 -I .claude/scripts/agad_quote.py 'https://example.com/docs' 'at least four consecutive words'
```

It exits 0 when found, 1 when not found and 2 when the page could not be checked. It ignores spacing, backticks and quote style. It cannot read pages rendered by script, and it does not judge what a quote means.

## Execution and inspection

Claude Code permissions, sandbox settings and project rules control tool access. AGAD communicates authorized scope through the Architect’s brief and decision references. Agents can use ordinary read-only shell diagnostics within their role. A worker can continue after a scope handoff once it has checked the updated brief, current files and outstanding jobs.

The Implementer inspects the complete production change against the starting state, including new files and earlier edits. The Architect checks actual scope and candidate freshness at handoff, verification and acceptance. These checks can detect deviations after an edit. AGAD no longer intercepts individual tool calls to block edits outside assigned paths. Keep required verification commands and evidence tied to the approved contract.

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

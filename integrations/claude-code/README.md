# AGAD for Claude Code

An integration of **Architecture-Governed Agentic Development (AGAD)** designed natively for **Claude Code** (`claude`).

---

## 1. Philosophy: Human Authority, Explicit Gates, Honest Limits

1. **The Developer owns business meaning, architectural approval, code review and final acceptance.** Only explicit, attributable Developer authority approves these gates; the standing-policy exceptions below replace individual approvals, never authority. Silence, permission prompts, agent messages and passing checks are not approval.
2. **The Architect develops shared understanding through dialogue** and asks the Developer directly (`AskUserQuestion`) about business and architectural gaps. Unknown meaning stays unknown.
3. **The default gate order is mandatory:** contract approval → implementation → business review or Developer waiver → finding dispositions → provisional approval → tests → code review and acceptance. Early test *planning* is allowed; test writing/execution is not.
4. **Freshness:** revisions are immutable; any production change invalidates review, provisional approval and test evidence. Technical repairs, test-only corrections and revisions each have a defined path.
5. **Native tool restrictions where Claude Code offers them:** the Architect coordinates named AGAD roles. Read-only roles may investigate using Bash under native permissions (no file or external state modifications); auxiliary Scout research is optional where nested delegation is supported. Native permission prompts are not governance approvals.

### What this integration does and does not enforce
The Architect role definition is authoritative for workflow. Read-only shell access is an instruction, not an OS sandbox. Claude Code ignores per-agent permissionMode for plugin agents and may inherit the parent’s mode for project/global agents. Do not bypass native permissions. [Nested delegation](https://code.claude.com/docs/en/sub-agents#let-subagents-spawn-their-own-subagents) depends on harness support; nested agent-type lists are not enforced. The plugin ships **no hook or state machine**. It does not enforce write paths for the Implementer, Test Engineer or Test Worker, authenticate approvals or enforce candidate freshness. The Developer must refuse out-of-order work. For machine-checked transitions see the [Oh My Pi integration](../oh-my-pi/README.md) and [reference validator](../../tools/validate.py).

---

## 2. Specialized Roles

| Role | Agent Config | Model | Effort | Tools | Disallowed | Focus |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Architect** | `architect.md` | `claude-opus-5-5` | `medium` | `Read, Glob, Grep, WebSearch, AskUserQuestion, Agent(scout, implementer, business-reviewer, test-engineer, documentation-steward, decision-partner), Bash` | `Edit, Write` | Dialogue, contract, coordination, delegation briefs. |
| **Implementer** | `implementer.md` | `claude-sonnet-5-5` | `high` | `Read, Edit, Write, Bash, Glob, Grep, Agent(scout)` | — | Approved outcomes in approved production paths; local verification. |
| **Business Reviewer** | `business-reviewer.md` | `claude-sonnet-5-5` | `high` | `Read, Glob, Grep, Bash, Agent(scout)` | `Edit, Write` | Scenario-first business review; not code review. Bash is for read-only observation only. |
| **Documentation Steward** | `documentation-steward.md` | `claude-haiku-5-5` | `high` | `Read, Glob, Grep, Edit, Write, Agent(scout)` | `Bash` | Maintain authorized documentation as soon as implementation exists. |
| **Test Engineer** | `test-engineer.md` | `claude-sonnet-5-5` | `medium` | `Read, Edit, Write, Bash, Glob, Grep, Agent(scout, test-worker)` | — | Read-only planning, independent verification strategy and final test verdict. |
| **Test Worker** | `test-worker.md` | `claude-haiku-5-5` | `high` | `Read, Edit, Write, Bash, Glob, Grep` | `Agent` | Assigned test writing or execution after authorization. No verdict. |
| **Scout** | `scout.md` | `claude-haiku-5-5` | `low` | `Read, Glob, Grep, WebSearch, Bash` | `Edit, Write, Agent` | Read-only evidence. |
| **Decision Partner** | `decision-partner.md` | `claude-opus-5-5` | `high` | `Read, Glob, Grep, Bash, Agent(scout)` | `Edit, Write` | Advisory only. |

---

## 3. Bundled Plugin, Skills & Slash Commands

AGAD is packaged as a standard **Claude Code Plugin**:

- **Manifests**: `.claude-plugin/plugin.json` and root `plugin.json` following the portable Agent Plugins standard.
- **Marketplace**: `.claude-plugin/marketplace.json` enabling installation via `claude plugin marketplace add` and `claude plugin install`.
- **Slash Commands**:
  - `/agad`: Master AGAD workflow command to guide feature lifecycle with the Architect.
  - `/agad-contract`: Drafts, refines, and validates Living Domain Contracts.
  - `/agad-review`: Conducts independent business reviews (derives domain scenarios and edge cases before code inspection).
  - `/agad-test`: Coordinates automated verification against approved outcomes under provisional approval.
- **Skills**:
  - `skills/agad/`: All-in-one AGAD workflow coordinator skill.
  - `skills/agad-contract/`: Living Domain Contract drafting and validation skill.
  - `skills/agad-review/`: Independent business review skill.
  - `skills/agad-test/`: Outcome verification and test engineering skill.

---

## 4. Quickstart & Installation Options

### Option A: Install as a Native Claude Code Plugin (Recommended)
You can install the bundled AGAD plugin directly into your Claude Code environment:

```sh
# One-liner with the setup script:
./integrations/claude-code/scripts/install.sh plugin

# Or manually using native Claude Code CLI commands:
claude plugin marketplace add /path/to/agad/integrations/claude-code
claude plugin install agad@agad
```

Once installed, AGAD slash commands (`/agad`, `/agad-contract`, `/agad-review`, `/agad-test`) and subagents are immediately available in any Claude Code session!

### Option B: Install into an existing project
Run the setup script to copy AGAD subagents, commands, and project instructions into a specific project:

```sh
# Set up in target project root:
./integrations/claude-code/scripts/install.sh project /path/to/your/project

# Or install agents and commands globally into ~/.claude/:
./integrations/claude-code/scripts/install.sh global
```

Then simply open your project in Claude Code:

```sh
cd /path/to/your/project
claude
```

---

## 5. Launching Claude Code with Architect as the Main Agent

You can launch Claude Code with the **AGAD Architect** directly as the primary interactive agent using any of these approaches:

### Method 1: The `--agent` CLI Option (Direct)
```sh
# Plugin
claude --agent agad:architect
# Project or global installation
claude --agent architect
```
This immediately launches Claude Code into an interactive session with the Architect persona (`claude-opus-5-5`, Medium effort).

### Method 2: Included Launcher Script & Shell Alias
Run the included launcher script:
```sh
./integrations/claude-code/scripts/launch.sh
```
Or add an alias to your `~/.zshrc` or `~/.bashrc`:
```sh
alias claude-agad="/path/to/agad/integrations/claude-code/scripts/launch.sh"
```

#### Long sessions and interrupted work

Use the launcher from the target project. It defaults to Architect; an optional role comes first. For long tasks, `--lean` requests a 320,000-token [auto-compact window](https://code.claude.com/docs/en/model-config#set-the-auto-compact-window) for this invocation (Claude Code 2.1.221+). For plugin installs use the qualified agent name with Claude directly:

```sh
# Project or global installation
/path/to/agad/integrations/claude-code/scripts/launch.sh --lean

# Plugin installation
claude --agent agad:architect --autocompact 320000
```

This is a window for compaction, not a spending limit. It leaves model, reasoning effort, concurrency, tool permissions and required checks unchanged. Omit `--lean` for the native default or pass `--autocompact` **instead** for a different window. If your window is already smaller, keep it. Compaction can add latency or cause re-reads; compare similar tasks by elapsed time, cache reads/writes, output, defects and verified coverage before adopting it routinely.

Regardless of window, continue focused work in place. For an isolated repair after a long interruption, the Architect can brief a fresh worker of the same role with current authority, scope, delta and evidence instead of resuming stale history. Reconcile running jobs first. Workers retrieve the needed parts of existing reports, including skips and errors, rather than rerunning checks to redisplay output. New candidates still need fresh verification. No extra summary agent, project log or approval is required.

### Method 3: Set as Project Default (`.claude/settings.json`)
In your project root, configure `.claude/settings.json`:
```json
{
  "agent": "architect"
}
```
Every time you run `claude` inside this project, it automatically launches with the Architect as the default main agent.

### Method 4: Switch Interactively Inside Any Active Session
If you are already in a running Claude Code session:
- Type `/agent architect` to switch the main agent persona to Architect.
- Or run the `/agad` slash command to start an architecture-governed workflow.

---

## 6. The Collaborative Workflow

```mermaid
flowchart TD
  D[Developer ↔ Architect: intent and domain dialogue] --> C[Developer approves versioned contract]
  C --> I[Implementer: production candidate]
  I --> B[Business review or Developer-approved trivial waiver]
  B --> A[Architect ↔ Developer: resolve findings]
  A -->|Revision| D
  A -->|Provisional approval of exact candidate| T[Test Engineer: approved outcomes]
  T -->|Technical defect, unchanged contract| I
  T -->|Unresolved business semantics| D
  T --> R[Developer: code review and final acceptance]
  R -->|Changes requested| D
  R -->|Accept| F[Accepted]
```

### Step 1: Dialogue & Intent Clarification
Start an interactive Claude Code session with `/agad` or mention `@architect`:
- The **Architect** clarifies the desired change and ubiquitous vocabulary.
- If domain concepts, edge cases, or boundaries are ambiguous, the Architect **asks the Developer directly**.

### Step 2: Living Domain Contract
The Architect proposes a versioned contract:
- **Intent**: The observable behavior to achieve.
- **Rationale**: Design decisions and trade-offs.
- **Vocabulary**: Precise domain definitions.
- **Architecture**: Invariants and boundary rules.
- **Requirements**: Concrete, checkable outcomes (`R1`, `R2`, ...).
- **Scope**: Disjoint production paths, test paths, and test commands.

The Developer approves the exact revision explicitly. A meaningful change later means a new revision and fresh approval.

### Step 3: Implementation and read-only planning

Before approval the Architect checks how a comparable feature is wired, configured and tested. After approval the Test Engineer inspects verification feasibility alongside implementation, or first if work must be serial. Planning uses only Read, Glob and Grep. It does not write tests, run commands, grant approval or replace verification.

For example, if a payment route must be tested without contacting a provider, the planner looks for an existing local client and checks whether the required target discovers the new test. The Architect relays missing wiring or registration before candidate submission. New scope still requires approval. A parser's internal limit is not an expected public response unless an approved source says so.

The `implementer` agent builds the approved outcomes:
- Edits only approved production paths; may run shell commands and local tests.
- Summarizes files changed, checks run, and outcomes satisfied in natural Markdown.

### Step 4: Business Review
The `business-reviewer` explores real-world domain scenarios and checks for edge cases or potential invariant violations. It reports alignment and surfaces business questions to the Architect and Developer. The Developer may instead waive review for one candidate of a trivial technical change. Every finding needs a Developer disposition.

### Step 5: Provisional Approval & Testing
After review (or eligible waiver) and provisional approval or eligible policy authorization for the exact candidate, the Test Engineer verifies approved outcomes. It handles small tasks and complex diagnosis directly. For substantial work it can delegate test writing or execution to the Test Worker, or read-only research to the Scout. Without nested delegation it verifies directly.

Only the Test Engineer assigns the worker. It reconciles concurrent edits before final checks, inspects test diffs and actual results, and issues one verification report for the exact delivery. The worker has no independent approval or verdict authority. No additional gate is required.

### Step 6: Code Review & Acceptance
The Developer conducts human code review of the actual diff and test results and may accept or request changes. Any production change after approval makes the candidate stale and repeats review (or an eligible new Developer waiver), provisional approval, mandatory tests and final acceptance. Fresh review depth is proportionate to the actual change; prior evidence is context, not approval.

### Read-only candidate snapshots

With Python 3.11+ and Git, use the trusted `scripts/agad_snapshot.py` from the plugin or the installed `.claude` directory. Run from the repository root while edits are paused:

```sh
python3 -I .claude/scripts/agad_snapshot.py checkout 2 --production src --production Cargo.toml --test tests
```

Keep the output alongside the checkpoint decision in the conversation. Repeat with `--checkpoint pre-test`, `report` or `pre-acceptance` and `--against CANDIDATE:DELIVERY` using the reviewed or tested pair. Production drift requires a fresh candidate and downstream gates. Test-only drift preserves the candidate but requires evidence for the new delivery. The helper prints a comparison, never an approval. It writes neither Git state nor a project log.

Use literal, disjoint files or directories, not globs. Only selected tracked and non-ignored untracked working files count; the index is not the delivery. Review scope omissions and unrelated edits separately. For ignored inputs, mixed production/test files, sparse checkouts or unsupported paths, use independently verified commit/diff references instead. These instructions do not enforce permissions or authenticate decisions.

### Documentation Steward
The Architect can run the Documentation Steward as soon as implementation exists, alongside business review and without provisional approval. It may maintain authorized Markdown directly and correct Rustdoc comments only in coordinated source paths before candidate submission. Later Rustdoc corrections return through Implementer and require a fresh candidate. No extra gate.

### Optional risk-based authority

The original human checkpoints remain the default. See [risk-based policy](../../docs/risk-policy.md) for exact eligibility, independent review, candidate freshness, full checks, protected invariants, and empirical evaluation. Only verified developer-approved policy can authorize eligible gates; absent reliable source verification, use the human path. Domain acceptance and critical changes remain explicit. Acceptance never grants merge/deployment authority.

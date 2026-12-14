# AGAD for Antigravity CLI

Native **Markdown custom agents** for Antigravity CLI (`agy`). This is an instruction-guided integration like AGAD's Codex adapter: **natural Markdown handoffs**, no enforced JSON envelopes, no second governance engine, no fabricated human approvals.

## Install and start

From a full AGAD checkout, install into an existing project. The installer copies named roles to `.agents/agents/`, `agad-agy` skills to `.agents/skills/` and governing references to `.agents/agad/docs/`. It refuses conflicting files and preserves existing root `AGENTS.md`.

```sh
bash integrations/antigravity/scripts/install.sh /path/to/project
cd /path/to/project
agy --agent agad-architect --model gemini-4-argon-high
```

Or use `bash /path/to/agad/integrations/antigravity/scripts/launch.sh architect` **from the target project directory** after installation. `launch.sh` also supports `implementer`, `business-reviewer`, `test-engineer` and `scout` for individual direct sessions. In an existing project, **merge** `integrations/antigravity/AGENTS.md` into its current `AGENTS.md` yourself; the installer does not replace it.

Open `/agents` to inspect available agents. The `agad-architect` main agent can delegate via `invoke_subagent`. Scout assistance is optional where nested invocation is supported. Read-only roles have no shell because the adapter has no verified read-only shell mode.

## Requested model preferences

| Role | Desired direct-session model | Custom-subagent `model` field |
| --- | --- | --- |
| Architect (primary) | `gemini-4-argon-high` | `inherit` |
| Implementer | `gemini-3.8-flash-high` | `flash` |
| Business Reviewer | `gemini-3.8-flash-high` | `flash` |
| Test Engineer | `gemini-3.8-flash-medium` | `flash` |
| Scout | `gemini-3.8-flash-low` | `flash` |
| Decision Partner (advisory) | Unspecified; inherits invoker's model | `inherit` |

We interpreted "Gemini Argon 4" as **Gemini 4 Argon High**, "Gemini 3.8 High" as **Gemini 3.8 Flash High**, and the final "Gemini 3.8 Flash Low for secret" as **Scout**. The multiple Test Engineer references were resolved using the last explicit model: **Gemini 3.8 Flash Medium**.

**Important Antigravity limitation:** As of the documented CLI custom-agent schema (October 2026), nested agents only accept `model: inherit|flash|pro`, not exact model IDs or per-role thinking levels. A `flash` subagent **is not guaranteed to run** at the High/Medium/Low effort in the table. To pin models exactly, launch each role as its own interactive/main session using `scripts/launch.sh <role>` and manually carry over the natural-language handoff. This is not transparent delegated-agent pinning. The profiles require account/model availability (check `agy models`); the scripts deliberately do not silently substitute an unavailable model.

## Working with AGAD

Use [coordination and recovery](skills/agad-agy/SKILL.md) with the Architect. Load [contract dialogue](skills/agad-agy-contract/SKILL.md), [business review](skills/agad-agy-review/SKILL.md) and [verification](skills/agad-agy-test/SKILL.md) as needed. The [core workflow](../../docs/workflow.md) defines the gates, including the distinction between early scenario planning and authorized execution.

### Natural-language handoff example

```md
**Change:** checkout-27 · **Contract:** rev 3 (developer approved)
**From → to:** Architect → Implementer
**Outcomes:** R1, R2
**Scope:** src/checkout/** (production); tests only by Test Engineer
**Evidence:** Existing checkout adapter in src/checkout/adapter.ts
**Stop if:** Customer authentication or payment capture semantics are unclear
**Return:** changed files, candidate commit/diff, checks actually run, deviations, risks
```

For a candidate report, include `rev 3`, immutable commit/diff reference, outcome mapping, actual commands/results, and unverified conditions. Human approval is an explicit conversational decision with its source; an agent's summary cannot stand in for it.

## Capabilities and limits

These custom agents provide **role instructions and native tool exposure**, not enforceable filesystem scopes, identity verification, role-isolated approval state, or automatic state-transition checks. Native Antigravity permission prompts and sandboxing are additional safety controls, **not** AGAD domain approvals. Avoid broad `--dangerously-skip-permissions` settings when using financial or production repositories.

The source of truth remains AGAD's [core workflow](../../docs/workflow.md), [role contracts](../../docs/roles.md), and [handoffs](../../docs/handoffs.md). Model and tool configuration stays here, outside the harness-independent core.

References: [Antigravity custom agents](https://www.agy.dev/docs/subagents/), [Antigravity CLI model flags](https://www.agy.dev/docs/cli/headless/), [Antigravity workspace rules](https://www.agy.dev/docs/rules/).

## Validation

Validate the reference record from the AGAD root with `python3 tools/validate.py examples/accepted.toml`. Use an interactive `agy` session on an authenticated, supported host to inspect runtime behavior; record validation does not establish effective subagent model selection or governance enforcement.

### Optional risk-based authority

The original human checkpoints remain the default. See [risk-based policy](../../docs/risk-policy.md) for exact eligibility, independent review, candidate freshness, full checks, protected invariants, and empirical evaluation. Only verified developer-approved policy can authorize eligible gates; absent reliable source verification, use the human path. Domain acceptance and critical changes remain explicit. Acceptance never grants merge/deployment authority.

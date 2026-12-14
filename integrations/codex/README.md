# AGAD for Codex

Use `$agad` for a governed change. The [core workflow](../../docs/workflow.md) and [standing policy](../../docs/risk-policy.md) define authorization. Project instructions supply local constraints; [named roles](.codex/agents/) define ownership, models and sandbox modes. The [skills](skills/) provide coordination and recovery, contract construction, independent business review and verification on demand.

## Installation

Run one of these from `integrations/codex` in a trusted AGAD checkout:

```sh
./scripts/install.sh plugin
./scripts/install.sh project /path/to/project
./scripts/install.sh global
./scripts/install.sh profile
```

- **Plugin:** registers the local marketplace and installs `agad@agad`. The plugin manifests expose skills only. Use the script rather than the marketplace alone to install the named roles and core references too.
- **Project:** installs `.codex/agents/`, `.agents/skills/` and `.agents/agad/docs/` in the target. Existing `AGENTS.md` is preserved; merge [the entry point](AGENTS.md) if needed.
- **Global:** installs the same roles, skills and references under your home directory without replacing project instructions.
- **Profile:** also writes `~/.codex/agad.config.toml` for `codex -p agad`. Keep the source checkout available: the profile references its instruction file.

## Use

Start with `$agad` or select `$agad-contract`, `$agad-review` or `$agad-test` for the relevant phase. Ordinary requests need not activate AGAD. The Architect coordinates named roles and presents decisions in conversation. Scout and Decision Partner are optional. Documentation Steward works within existing documentation permissions.

Codex sandbox modes do not authenticate approvals, establish freshness or restrict workspace writes to individual contract paths. Those boundaries rely on the [handoff evidence](../../docs/handoffs.md) and the people and roles using it. The [reference checker](../../tools/validate.py) checks declared record consistency, not observed execution.

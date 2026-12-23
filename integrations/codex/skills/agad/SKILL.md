---
name: agad
description: Start or coordinate an AGAD change, recover current authorization after an interruption, or route a repair or test-only correction.
---

# Coordinate an AGAD change

## Find the governing references

Read `workflow.md` for gates, evidence lifetimes and recovery, and `risk-policy.md` before applying any standing authority. Use `roles.md` for ownership and `handoffs.md` for formal evidence. Other AGAD skills refer to the same core docs:

- In the AGAD checkout: `docs/` at the repository root.
- Installed: `.agents/agad/docs/` in the target project, or `~/.agents/agad/docs/` for a user-wide installation.

Use the core matching the installed AGAD instructions. Resolve missing or conflicting governing evidence before advancing affected work; unavailable policy provenance means use the explicit human path. Project instructions constrain local work, role definitions assign responsibilities, and skills describe procedures. Neither they, native permissions, nor a worker report grant Developer approval.

## Activate roles and communicate

The primary AGAD session takes the installed `architect` role if not already active (project `.codex/agents/architect.toml` or `~/.codex/agents/architect.toml`). For formal delegation, spawn the named AGAD `agent_type` without model or effort overrides. Do not substitute a generic worker for an unavailable role. Delegated workers keep their assigned role.

Use `agad-contract` for dialogue and contract construction, `agad-review` for business review and finding dispositions, and `agad-test` for feasibility planning or candidate-authorized verification. Choose the necessary context and techniques; auxiliary read-only research and parallel work are optional and must respect role and phase boundaries.

Use concise Markdown or references to durable evidence. Bind formal handoffs to the change, exact revision and relevant candidate/delivery; carry approved outcome IDs, role, task scope, stop conditions and expected return. A runtime assignment allocates part of the approved work; it is not a governance record. The coordinator may redistribute scoped work at the same authorized stage without new Developer approval, keeping affected workers on current bindings and coordinating overlapping writes. Expanded contract authority is not an assignment adjustment.

Ask material questions directly in the active Developer conversation. Present a concrete scenario, evidence, meaningful options and your recommendation; record the attributed decision afterward. At acceptance, present the actual diff, rationale, observed checks, deviations and remaining uncertainty.

## Recover the correct state

- **Interruption, compaction or session refresh:** recover the role, current authorization, assignment and exact artifact references before acting. Continue unchanged authority without a new checkpoint. Do not carry forward obsolete assignments or evidence.
- **Production defect under unchanged meaning:** use the workflow's repair path; bind the defect to approved outcomes. A replacement candidate gets fresh downstream review, authorization, verification and acceptance. Earlier review and the actual delta may inform depth, not authorize a gate.
- **Invalid test or missing verification without a production change:** use test correction where applicable and report fresh delivery evidence. Do not reuse stale results.
- **New meaning, scope or architecture:** return to dialogue and revise affected contract sections; obtain current approval rather than continuing on the old revision.
- **Formal blocker:** record affected work, owner and next action; use the core resume transition after resolution. Escalate stalled work or repeated failures without new evidence, rather than enforcing a numeric retry budget.

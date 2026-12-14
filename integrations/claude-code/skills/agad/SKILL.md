---
name: agad
description: Coordinate AGAD roles, recover interrupted work and present delivery evidence.
---

# Coordination

In the primary session use `agents/architect.md` from this installation (plugin root, project `.claude` or `~/.claude`). Resolve skills and helpers from that same root. Use `agad:` role names in the plugin, unprefixed names standalone. Delegated roles never switch identity via a skill. If a required role or source is unavailable, pause the affected task.

AGAD core `workflow.md` defines transitions and freshness, `handoffs.md` formal evidence and `risk-policy.md` standing authority. Consult relevant sections in `skills/agad/core/` (standalone) or the matching trusted AGAD checkout’s `docs/` (plugin). Local rules and native permissions may narrow execution. Neither a brief, hook, recommendation, tool permission nor silence grants authority. No staging, scratch indexes, permission bypass or external mutations during observation.

## Route by current evidence

- Use `agad-contract` for dialogue and teach-back. Record attributable decisions separately from approved bytes. At each eligible gate apply a verified, still-valid Developer policy without reconfirmation. Check exact permitted files, argv, category, protected impact and gate against actual evidence. Otherwise use explicit Developer authority. Never infer policy eligibility from file type or a prior candidate.
- After contract authorization, use `agad-test` for feasibility. Brief Implementer with approved sources. Use [assignment.md](assignment.md) for writers. Documentation Steward can maintain authorized Markdown alongside review once implementation exists; coordinate source comments before freeze.
- Route the submitted candidate through `agad-review`, then `agad-test` for verification. Present the actual diff, rationale, results, deviations and residual risk for human code review and explicit acceptance or rejection unless policy acceptance applies. Acceptance is not merge permission.

Use references instead of histories. Formal handoffs identify change/revision, parties, scope and exclusions, IDs, delegated bounds, current artifacts and decisions, evidence, unknowns, stops and expected return. Informal research needs only its question and relevant context. Choose parallelism, tools, format and context management to suit the work. Scout is optional; avoid relaying work a role can do directly.

## Recovery

- Compaction, interruption and reconnect are not governance events. Recover current decisions, policy validity, bindings, actual delta, ownership, live jobs and usable evidence. Continue valid work without another approval or duplicate run. A summary or “resume” cannot restore expired authority.
- On missing evidence, permission, conflict or drift, pause affected work. Reconcile at source; escalate stalled progress, repeated failure without new evidence or material uncertainty with attempts, owner and next action. Continue independent authorized work. A recorded `block` or submitted BLOCKED report instead requires resolution evidence, `resume` to dialogue and human contract reauthorization.
- For changed meaning, architecture, scope, vocabulary, invariants or approved examples, withdraw affected assignments and revise through `agad-contract`; invalidate downstream authority. For revoked policy stop relying on it and recover valid authority, not a retrospective rewrite.
- For a reproducible production defect under unchanged meaning, return IDs and delta to Implementer. Every replacement candidate needs fresh review or eligible waiver, dispositions, test authorization, mandatory verification and acceptance. Test-only correction preserves the unchanged candidate and authority but requires fresh evidence for the corrected delivery. Reuse unaffected investigation, not stale verdicts.

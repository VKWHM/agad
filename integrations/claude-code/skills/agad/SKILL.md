---
name: agad
description: Start or resume an AGAD change, coordinate named roles, or route a repair or test correction.
---

# Coordinate an AGAD change

## Establish the current state

In the primary session read `agents/architect.md` from the active plugin root, project `.claude` or `~/.claude`. Resolve all skills and helpers from that installation. Use `agad:` role names in the plugin and unprefixed names standalone. An unnamed session cannot acquire a guarded role by invoking a command.

Find the core in `skills/agad/core/` for standalone installs or the matching trusted checkout’s `docs/` for the plugin. During observation never stage files, create scratch indexes, bypass permissions or mutate external state. Follow [assignment.md](assignment.md) for writer grants, pins, snapshots and retirement.

Read `workflow.md` for transitions and freshness, `handoffs.md` for evidence and `risk-policy.md` for standing authority. Recover the latest attributable decision and the artifacts it covers. If a role or necessary source is unavailable, pause affected work and identify who can supply it. Delegates keep their assigned identity when consulting a skill.

## Advance one checkpoint at a time

1. **Agree on intent.** Use `agad-contract` to investigate, ask material questions and teach back the exact revision. Obtain contract authorization before implementation or formal test planning.
2. **Build.** Use `agad-test` to resolve material feasibility gaps and record planning evidence before critical implementation. Assign approved production outcomes to Implementer. Inspect the submitted snapshot, outcome mapping, delegated choices, actual local checks and deviations. Freeze the production candidate before review.
3. **Review.** Use `agad-review` for independent business review or a permitted Developer waiver. Present the result and obtain dispositions for every finding. Obtain separate authorization to write and run tests against this candidate.
4. **Verify.** Give Test Engineer the current authorization and unchanged candidate. Use `agad-test` to reconcile coverage, gaps and actual required results against the delivery, which includes the production snapshot, tests and execution evidence.
5. **Decide.** For a passing delivery, show the actual diff, rationale, results, deviations and remaining risks. Record human code review and explicit acceptance or rejection unless eligible policy acceptance applies. Reconcile feedback before further edits. Acceptance grants no permission to commit, merge or deploy. Start a linked run for later work after acceptance or cancellation.

## Check authority at each gate

Apply a verified and still eligible standing policy without asking for the same approval again. Otherwise obtain an attributable Developer decision. Silence, tool access, a brief and passing checks confer no approval. For standing authority verify the immutable Developer policy, source, project, category, gate, exact files including tests, check IDs and argv. Check protected paths and invariants against the actual delta for every candidate. Record each application separately as Architect with policy ID, evidence and current artifact references. Use `authorize_under_policy`, `authorize_tests_under_policy` or `accept_under_policy` for the corresponding gate. Never attribute an automated decision to the Developer.

- Only eligible non-normative documentation, formatting or proven behavior-preserving local mechanical work can use policy for contract or acceptance. Contract authority covers only the initial revision of evidenced existing behavior without new decisions or exclusions.
- Eligible noncritical domain or other technical work can use policy for testing alone. Every policy test authorization requires fresh independent alignment with zero findings.
- Policy acceptance requires trivial or routine technical work, clean review, evidenced equivalence, full coverage, no gaps and all required checks passing.
- Keep protected, financial, security-sensitive, architectural, critical or uncertain changes with the Developer. Instructions and check definitions do not qualify as formatting. If policy is unverified, changed or revoked, stop relying on it and recover valid authority.

## Hand off work

Delegate to the named AGAD role. If it is unavailable, report the blocker instead of substituting a generic worker. For research, send just the question, scope and useful context. Choose tools, parallelism and context management within local restrictions. For governed work identify sender, recipient, change, exact revision, decisions, relevant candidate or delivery, approved IDs, sources, paths, exclusions, delegated bounds, unknowns, stop conditions and expected return. Use durable references. Apply the scenario-first restrictions in `agad-review` before sharing candidate evidence. The recipient verifies them before acting.

Coordinate overlapping writers. Redistribute work within the same authorized scope and phase by refreshing affected assignments. Expanding authority requires revision.

Once implementation exists, Documentation Steward may reconcile authorized Markdown alongside review. Coordinate Rustdoc comments before candidate freeze. Route frozen source corrections through repair. Present material contradictions to the Developer. Documentation adds no checkpoint.

## Recover without losing decisions

- **Interrupted session.** Recheck role, decisions, assignments, actual changes, running jobs and evidence. Continue valid work without repeating approvals or completed checks. Discard stale results.
- **Reproducible production defect.** Use `request_repair` with approved IDs and evidence under unchanged meaning. Send the delta to Implementer. Repeat review or waiver, dispositions, test authorization, all mandatory checks and acceptance for the replacement candidate.
- **Invalid test or missing evidence.** Use `request_test_correction` when production and meaning are unchanged. Retain current candidate authorization and obtain fresh delivery and report evidence.
- **Changed meaning, vocabulary, architecture, scope, invariant or approved example.** Withdraw affected work. Return to dialogue, amend the contract and obtain human approval. Downstream authority expires.
- **Stalled work.** Use evidence to decide when to retry. There is no numeric retry limit. Stop dependent retries when attempts yield no new evidence or material uncertainty arises. Give the Developer attempts, impact, owner and next action. Continue independent authorized work. A formal `block` or submitted blocked verdict requires resolution evidence, `resume` into dialogue and human contract reauthorization.

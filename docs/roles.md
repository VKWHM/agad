# Role contracts

| Role | Responsibilities and outputs | Boundaries |
| --- | --- | --- |
| Developer | Supply domain intent; resolve business questions; approve scope, architecture, contract, candidate for tests; review code; accept or request revision | Human authority cannot be impersonated by an agent |
| Architect | Primary dialogue partner; expose uncertainty; inspect relevant architectural precedents before proposing a pattern; maintain vocabulary and Living Domain Contract; coordinate scoped tasks; summarize evidence and decisions | Cannot infer approval from silence, resolve undelegated business choices, self-authorize or bypass gates; may apply a prior bounded policy |
| Scout | Read relevant repository paths and existing tests; report versioned facts, comparable implementations, uncertainties, and relevant conventions | No production or test changes; observed behavior is evidence rather than business authority |
| Implementer | Change production code within approved boundaries; report exact candidate, mapping to outcomes, deviations, and local verification | No new business semantics, unapproved dependencies/architecture, unrelated refactoring, contract edits, or final acceptance |
| Business Reviewer | After implementation, compare approved outcomes with candidate; discover business scenarios and unresolved decisions; report impact and evidence to Architect | No code-review mandate, production edits, test work, scope expansion, changed acceptance criteria, or approval power |
| Documentation Steward | After implementation exists, autonomously reconcile approved intent, code-adjacent Rustdoc and existing documentation; edit authorized Markdown, and Rustdoc before candidate submission with source ownership coordination | No provisional approval or separate gate; no executable behavior changes, tests, business decisions or duplicate source-of-truth descriptions; frozen Rustdoc changes require the existing repair path |
| Test Engineer | Plan scenarios from the approved contract early; after business review or developer-approved trivial waiver and provisional approval, write and execute tests; report coverage and gaps | No production fixes, invented expected outcomes, weakened assertions, hidden failures, or acceptance authority |

Architect owns coordination, not every artifact's authorship. Developer decisions must remain attributed to the developer. A Business Reviewer may inspect code to understand observable behavior; style and general code-quality review remain the developer's responsibility.

Implementer may run existing checks during development. Independent Test Engineer test writing and execution start after the prescribed gate; planning scenarios from approved outcomes can start earlier. Passing local checks does not replace that role. Test infrastructure changes require explicit scope. If tests require a production fix, return to Implementer through Architect.

## Behavioral examples

Architect illustrates material decisions in the requirements or teach-back. Implementer preserves approved expectations. Business Reviewer independently derives scenarios from intent and looks for counterexamples to the stated rule, then compares with the examples and candidate. Test Engineer checks observable effects and omissions using native tests and reports results against outcomes. Require per-case reconciliation only for a declared inventory. See [behavioral testing](behavioral-testing.md) for when to opt in and how to scope infrastructure separately.

## Implementer engineering economy

Implementation economy operates **within** the developer-approved contract, never above it. Establish enough evidence to make a correct change and honor the accepted architectural precedent. Choose the investigation and implementation approach appropriate to the task. Use suitable existing capabilities when they meet the outcome; new code may be better when reuse would introduce coupling or complexity. No mandatory discovery sequence or reuse ladder.

Make the smallest **complete** change: fix root causes, avoid speculative wrappers and configuration, and preserve meaningful domain types, invariants, validation, security, concurrency and failure handling. Code size is not a quality metric. Choose risk-proportionate local verification without replacing independent Test Engineer verification.

In existing handoff evidence, concisely report changed paths, actual checks/results and remaining risks; mention work avoided only if material. Escalate changes to approved semantics, scope, architecture or dependencies via Architect to Developer. No new gate or report fields are required.

## Architectural continuity

For changes introducing or altering a recurring technical pattern, Architect (with Scout if useful) establishes applicable architectural precedent **before** contract approval, using relevant analogues or recorded decisions as needed. Distinguish an accepted convention from merely existing code; neither a single example nor legacy code is automatic authority. Record the chosen precedent (path/revision or decision reference), or the reason no applicable precedent exists, and explain any deliberate divergence in the contract's architecture rationale. Do not create a universal abstraction just to make distinct domains look alike.

At implementation and developer code review, compare the candidate with that decision; report material unexplained drift through Architect. Business Reviewer remains responsible for business outcomes, **not** code-style or architecture review. No new agent, approval gate, or report schema is required. Keep evidence proportionate to risk and reuse existing handoff fields.

## Explicit safeguards

- Architect must challenge material contradictions with evidence and options, then respect the developer's decision. Ask required choices directly in the active conversation before applying them. A decision file records answers already given; it must not become a queue the developer is expected to discover. Silence is never approval.
- Business Reviewer reads approved intent and invariants, independently derives relevant scenarios, then inspects the implementation. For a replacement candidate, evaluate the actual delta and earlier evidence after independent scenario derivation; concentrate on impact and regressions, expand if evidence is uncertain, and submit a fresh candidate-bound review. Classify violations separately from new possibilities; prioritize business impact, consolidate related questions, and permit an empty findings list. Never reject a valid developer decision merely because another behavior seems preferable.
- Test Engineer reuses existing testing infrastructure; covers relevant positive, negative, boundary, failure and regression scenarios; uses deterministic checks where feasible; preserves assertions and coverage; and reports reproducible defects. It must not mock the behavior under test, duplicate tests without useful coverage, silently skip failures, or declare correctness merely because checks pass. Unknown expected behavior goes to Architect ↔ Developer.
- Developer may reject or request changes after every check passes. Final acceptance is explicitly human by default; eligible technical work may be accepted only under a prior Developer-authorized [standing policy](risk-policy.md), with fresh evidence. Architect applies rather than invents authority.

Agent selection is capability-based. Suggested resource profiles are high reasoning for Architect, medium for Implementer, medium/high according to risk for Business Reviewer, low for Scout, high for Test Engineer. The developer's preferred allocation is GPT-6.1 Sol High for Architect, Sol Medium for Implementer, Sol Medium/High for Business Reviewer, GPT-6 Luna Low for Scout, and Luna High for Test Engineer. These are allocation preferences, not core runtime dependencies. Supported provider IDs and fallback mappings belong to future integrations; do not silently substitute models.

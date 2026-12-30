# Workflow, checkpoints, and iteration

The state machine is normative; storage and representation are not. Human checkpoints remain the default; [risk-based standing policy](risk-policy.md) provides only the explicitly eligible alternatives below. Each independently scoped change starts in `dialogue`. An unrelated authorized change can continue while this change is blocked.

| From | Event | Actor | To | Required evidence |
| --- | --- | --- | --- | --- |
| dialogue | approve_contract | Developer | authorized | Exact immutable revision; Architect teach-back; approved outcomes and architecture; no relevant unknowns |
| dialogue | authorize_under_policy | Architect | authorized | Immutable prior developer policy, eligible technical scope, teach-back and assessment |
| authorized | submit_implementation | Implementer | implemented | Same revision; fresh immutable candidate; outcome mapping; delegated choices and actual verification |
| implemented | submit_business_review | Business Reviewer | reviewed | Same revision/candidate; independent scenarios before inspecting implementation; classified findings and alignment |
| implemented | waive_business_review | Developer | reviewed | Exact revision/candidate; Architect presents rationale; trivial technical change with no business or architecture change |
| reviewed | provisionally_approve | Developer | test_authorized | Architect presented review/waiver; each finding dispositioned; exact revision/candidate |
| reviewed | authorize_tests_under_policy | Architect | test_authorized | Eligible policy, current candidate, aligned independent review with no findings |
| authorized, implemented, reviewed, test_authorized | plan_tests | Test Engineer | unchanged | Approved revision and outcome IDs; scenario-plan evidence only; no test code or execution |
| test_authorized | approve_test_gap | Developer | unchanged | Exact revision/candidate and non-invariant outcomes; reason, impact and revisit trigger |
| test_authorized | submit_tests | Test Engineer | tested / test_failed / blocked | Exact revision/candidate and delivery/report; outcome coverage and actual required-check results; pass/fail/blocked |
| tested | accept | Developer | accepted | Passing required checks, authorized gaps, exact tested delivery, human code-review evidence and explicit acceptance |
| tested | accept_under_policy | Architect | accepted | Eligible technical policy, fresh delivery/report, full coverage and passing checks, clean review and equivalence evidence |
| implemented, reviewed, test_authorized, tested, test_failed | request_repair | Architect | authorized | Reproducible defect tied to approved outcomes; unchanged contract; no new business meaning |
| tested, test_failed, test_authorized | request_test_correction | Architect | test_authorized | Invalid test or missing verification tied to approved outcomes; unchanged production candidate and expected behavior; fresh report/delivery required |
| any nonterminal except blocked | revise | Architect or Developer | dialogue | Intent reconciliation, reason and affected scope; invalidate downstream authorization |
| any nonterminal except blocked | block | any role | blocked | Blocker, owner and next action |
| blocked | resume | Architect or Developer | dialogue | Resolution evidence; current contract reauthorization |
| any nonterminal | cancel | Developer | cancelled | Explicit decision and reason; retain history |

`accepted` and `cancelled` are terminal. Later work starts a linked new run. Scout evidence does not advance state. An empty business review is valid; a skipped review requires the explicit waiver event. Provisional approval is required even after a waiver.

## Freshness and revisions

Contract revisions are immutable and monotonically increasing per change. A meaningful change to intent, scope, vocabulary or an invariant produces a new revision, reason and developer contract approval. An amendment contains the necessary differences, not a fresh reconstruction of the whole feature.

A technical fix within approved semantics uses `request_repair` under the same revision; it does not ask the developer to decide the same business rule again. Every new candidate repeats implementation → business review or new trivial waiver → provisional approval → testing → final acceptance. New business uncertainty cannot use this repair path. A defective test can instead use `request_test_correction`: preserve the unchanged production candidate and its provisional approval, correct only test artifacts under approved semantics, and generate fresh delivery/report evidence.

The candidate identifies the production snapshot. Delivery identifies that snapshot plus exact test artifacts and execution evidence. Production changes invalidate provisional approval and test evidence. Test-artifact changes after a report require a new report for the exact final delivery. Filenames alone cannot establish freshness.

## Early planning and risk-based review

Developer authorized early scenario planning and a developer-approved review waiver for trivial changes in the follow-up audit. Early planning uses approved expected outcomes; it cannot create requirements or write/execute tests early. A semantic revision makes old plans stale and requires a new plan binding before use.

A waiver applies only to one candidate of a trivial technical change. It records the developer's explicit decision, source and rationale as presented by Architect. Routine features receive lightweight review; new business functionality receives standard review; domain changes and financial/security-critical behavior receive deeper review and explicit resolution of material questions. No universal waiver or agent-selected shortcut exists.

During dialogue, illustrate consequential decisions with [behavioral examples](behavioral-testing.md) in the requirement or teach-back. Use native tests and the existing report by default. At the contract checkpoint, distinguish any need for machine-checked case evidence from permission to build tooling. Neither follows from risk alone. New expected meaning or a change to the approved example set requires revision. Additional tests derived from settled rules stay within the existing test authorization and scope. Carry declared case IDs into fresh verification after repairs.

### Impact-proportionate repeated review

A production change always creates a fresh candidate and repeats the existing downstream gates. Review depth, not review authority, adapts to the actual change. Business Reviewer derives scenarios independently from the approved contract before inspecting the new candidate. The reviewer may then use a previous reviewed candidate, its report and the diff as supporting evidence, focusing new investigation on changed behavior, affected invariants, cross-boundary effects and regression risk. A substantiated behavior-preserving edit can justify a very short review; a correctness repair, uncertain impact, missing baseline, concurrency, financial or security-sensitive change requires broader examination as needed. Do not assume equivalence from a small diff or repeat unaffected investigation without reason.

Record fresh alignment, applicable findings and the basis for the chosen depth in the existing review evidence for the exact new candidate. Old reports, waivers, finding dispositions, provisional approvals and passing test results cannot authorize the new candidate. Resolve current findings, obtain fresh test authorization, run every required check under the existing test policy and obtain fresh acceptance. Eligible standing policy can authorize these gates anew; otherwise use explicit Developer approval. Prior developer decisions about unchanged semantics remain valid; do not reopen them merely because a candidate changed. Changed business meaning or architectural authority still requires a revised approved contract. No new gate, waiver or mandatory review checklist is introduced; eligible policy applications have their own recorded events.

## Checking understanding both ways

This applies only to critical or protected outcomes that the Developer decides in this change. Other choices keep the ordinary teach-back.

1. **Decide before the recommendation.** Present the case, the options, their consequences and all material risks. Say that a recommendation exists and will follow the Developer's first answer, or immediately on request. If the answer differs from it, explain the consequence once and ask which should hold. The Developer's choice stands.
2. **Predict one new case.** Before requesting contract approval, give a short case the discussion has not covered and ask what should happen. Choose one where a likely misunderstanding would lead to a different answer. Record the result the rule implies before asking, and do not hint at it.
3. **Compare.** A match is recorded with the Developer's words. A mismatch means the rule, its wording or the explanation is wrong: show both results in plain language and settle which one is intended. The outcome is `unknown` until then. “Not sure” is a useful answer; explain with a different example and try again.

Skip the prediction when the Developer has already stated the result of an equivalent case in their own words, or when the rule is an unchanged earlier decision. Ask about one case per outcome, in domain terms. It tests the rule, never the Developer. This adds no state, event or approval.

## External claims before approval

Before requesting contract approval, Architect records the external claims its outcomes depend on, has those behind critical or protected outcomes rechecked by someone who has not seen the draft, and names any remaining unverified claim in the request. See [external claims](external-claims.md). This adds no state, event or approval.

## Decisions across changes

Before the first question of a change, Architect recovers earlier Developer decisions that affect it. Lasting decisions from the change are recorded as they are made and published in its pull request description. This adds no state, event or approval. See [decision record](decision-record.md).

## Escalation and direct dialogue

Unknown business meaning → Architect ↔ Developer, with scenario, evidence, options and trade-offs. Known technical defect → Architect → Implementer under the unchanged approved contract. Permission failures, unavailable evidence or tools, and contradictory repository facts block the affected work with an owner and next action. Never fabricate execution results or silently substitute behavior.

There is **no numeric retry default**. Agents choose their debugging and recovery approach; escalate to Developer when progress stalls, the same failure recurs without new evidence, or material uncertainty appears. Present relevant attempts, evidence and the decision needed; stop dependent retries pending the answer. Native context compaction or a session refresh needs no approval if the same role, authorization and authoritative bindings are preserved. The reference checker does not assess progress semantically; future runtimes must provide evidence and enforce the stop.

Ask material policy questions directly in the active conversation. Record answers afterward. No response, elapsed time, or a question left in a repository file is approval.

## Human checkpoints

Contract approval authorizes implementation; provisional approval authorizes test writing/execution; final acceptance follows actual checks and, by default, human code review. These remain separate recorded gates; eligible standing policy replaces individual human decisions only as defined in [risk policy](risk-policy.md). The developer can reject a passing implementation. Unambiguous conversational approval is valid when attributed and durably referenced; no special approval UI is required.

## Documentation preservation (advisory, no new gate)

Documentation Steward work does **not** depend on business-review disposition, provisional approval, or the Test Engineer's gate. Once an implementation exists, it may reconcile missing, stale or duplicated documentation concurrently with business review; it may also maintain authorized documentation independently of a change. It follows the approved contract and established repository documentation permissions rather than asking for per-edit approval. No change needed is a valid outcome.

Markdown changes in separate documentation paths do not change the production candidate. Rustdoc may be edited directly **before** the Implementer submits the immutable production candidate, only in coordinated authorized Rust source paths, without changing executable code. After submission, source/Rustdoc corrections return through the existing repair and fresh-candidate process. The OMP adapter may run a scoped Rustdoc pass automatically just before candidate submission; other integrations must coordinate that draft stage themselves.

The Steward cannot decide business behavior, override an approved contract, or modify tests. The Architect presents material contradictions and the Steward's advisory findings during final review. This adds no approval state, workflow transition or test authorization. Preserve decision rationale and repository-specific knowledge-base write restrictions; link to authoritative facts instead of copying them.

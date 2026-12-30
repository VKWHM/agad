# Governance rules and enforcement limits

| ID | Rule | Automated reference check |
| --- | --- | --- |
| G01 | Only Developer grants authority; policy-bound contract, test and acceptance events are limited exceptions to individual approval | Actor, unique decision and explicit statement source |
| G02 | Implementation requires current approved contract and teach-back | State order, revision, rationale, vocabulary, architecture and teach-back reference |
| G03 | Test writing/execution follows business review or developer trivial waiver, then candidate-specific test authorization | State order and candidate binding; early scenario-plan event does not authorize tests |
| G04 | In-scope unknown semantics block authorization | Knowledge-state validation; unknowns cannot be test expectations |
| G05 | Preserve verified existing behavior within approved scope unless directed otherwise | Versioned provenance and outcome mapping; no redundant preservation approval |
| G06 | Delegated choices need owner, bounds, escalation and rationale | Contract declaration and implementation choice record |
| G07 | Review must distinguish approved violations from newly discovered possibilities | Structured findings, classification, business impact and evidence; every finding dispositioned |
| G08 | Revisions and production fixes invalidate downstream approval; repeated review depth is impact-proportionate | Monotonic revision, fresh candidate, repeated review/waiver and provisional approval; review depth is a semantic judgment |
| G09 | Final acceptance requires actual outcome-linked checks and human code review unless eligible technical standing policy applies | Mandatory checks all pass; invariants covered; exact fresh delivery/report; explicit acceptance or eligible policy with clean review, full coverage and equivalence evidence |
| G10 | Business Reviewer and Test Engineer cannot alter production semantics | Role policy; filesystem and content enforcement belongs to future runtimes |
| G11 | Approvals must be attributable, durable and authentic | References/uniqueness checked; identity authentication belongs to future runtimes |
| G12 | Stalled progress or new uncertainty returns control to Developer; no numeric retry default | Operational policy; no semantic progress detector or retry engine is implemented |
| G13 | Early planning uses only approved outcomes; waiver is trivial, technical and candidate-specific | Plan type/outcome checks; developer waiver cannot change business meaning or architecture |
| G14 | Test gaps need real scoped developer decisions; invariant checks are not optional | Prior gap approval bound to candidate/revision; mandatory checks cannot be waived in a report |
| G15 | Technical repairs do not reopen settled business decisions | Architect repair path retains revision, binds defect to approved outcomes and restarts downstream gates |
| G16 | Test corrections preserve approved semantics and unchanged production | Architect correction path requires new delivery/report; no reuse of stale passing evidence |
| G17 | Recurring architectural patterns consider existing accepted precedents before new design; divergences have explicit rationale | Optional structured precedent evidence is shape-checked in reference records; evaluating architectural equivalence requires human review |
| G18 | Developer-approved project policy may authorize eligible gates; protected/critical work and all domain acceptance remain human | Policy snapshot, allowed paths/checks, gate flags, risk, clean review, full coverage and candidate/delivery bindings; semantic assessment is an operational obligation |
| G19 | Preserve approved examples and their requirement provenance. Use native verification by default | Only revisions declaring `requirements[].examples` require snapshot digests and per-example evidence for covered outcomes, subject to G14. Trusted baselines and actual execution require external verification |
| G20 | External claims carry an evidence level; an `inferred` claim cannot support a critical or protected outcome | Operational obligation. Such an outcome is recorded as `unknown`, which G04 blocks; the checker does not read the claims table or verify sources |
| G21 | For critical or protected outcomes, the Developer's prediction of a new case agrees with the recorded rule before approval | Operational obligation. An unsettled mismatch is recorded as `unknown`, which G04 blocks; the checker does not assess understanding |

`tools/validate.py` replays one independently scoped change. The accepted TOML example is fictional and is not evidence of real developer approval. The checker does not execute agents or production commands.

## Reference record version 2

Version 2 replaces the initial version 1 example. Older records are rejected explicitly, not silently migrated. The abstract specification remains draft 0.1.0; this is a reference-data format change, not a harness integration.

Use TOML for new reference records. The Python 3.11+ tools read `.toml` with the standard library and continue to read legacy JSON. Both formats replay the same version 2 fields and event order. See [the reservation record](../examples/accepted.toml) for nested tables and arrays. Quote dates and times as strings and use finite numbers. TOML has no null value. Keep legacy records containing explicit nulls in JSON unless omitting those fields preserves their meaning.

Changing files from JSON to TOML requires converting the contents. Preserve field names, types, IDs and array order. Recheck the replay state and example digests before replacing a record. Example digests use the existing normalized encoding, so comments and table formatting do not change them. External artifact pins hash the actual bytes and must be reviewed if a referenced file changes.

Contracts contain intent, rationale, shared vocabulary, architecture boundaries, risk, change type, typed requirements, invariant IDs and required check IDs. Contract approval references Architect teach-back. Reports contain structured business findings and actual per-check results. Test gaps are authorized by a separate developer event before a PASS report cites them. A PASS label cannot override a failing or omitted mandatory check.

The change event sequence and reservation record illustrate the format. Human transcript sources, artifact references and declared role identities are external evidence: the checker validates their consistency, not their truth. An arbitrary string is not authenticated approval; a future runtime must resolve and verify each source.

Version 2 optionally supports [machine-checked case evidence](behavioral-testing.md#optional-version-2-record-fields). Discussing examples or protecting a critical outcome does not select this format. Agree on the need in the contract before declaring structured examples. New test infrastructure requires separate justification and explicit Developer-approved scope. The checker enforces declared evidence, not the choice of tooling or the authenticity of that decision.

Once declared, structured examples bind contract authorization and every test report. An evidenced failed example can establish failure even when other checks pass. Removing, weakening or redefining an approved expectation requires a revised decision in either format.

## What remains operational

A compliant future execution environment must enforce role write scopes, human identity, immutable artifact resolution, append-only decision history, stale approval rejection and stopping on stalled progress or new uncertainty. It must ensure a scenario-plan event really contains planning rather than hidden test execution and that a trivial waiver really meets its declared scope.

Automated reference checks cannot decide whether a scenario is valuable, review depth is sufficient for the actual change, a business rule is correct, a repair changes semantics, or two different evidence references describe the same stalled attempt. Exploratory communication is outside the event schema; no informal message can replace a required validated record. Those judgments remain with Developer–Architect dialogue and actual repository evidence. Record validation never supplies human authority or proves standing policy eligibility. See [risk policy](risk-policy.md).

Malformed or unknown events fail closed. Block only affected work; independent change records retain their own authority. Ask needed choices directly, then record the answer. See the [source invariant audit](invariants.md) for which guarantees are mechanically checked and which remain role/runtime obligations.

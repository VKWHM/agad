# Behavioral examples and verification

An approved example describes a result someone can observe. In a retry, returning the original payment ID is only part of the promise. The customer must also see one charge. Check both effects independently.

## Start with the decision

Use the smallest representation that makes the decision clear. Keep an existing native table, fixture or test if it already captures the behavior. For a new rule, the Architect can show just the rows that change or need a decision during the normal contract discussion.

| ID | Requirement | Given | When | Expected |
| --- | --- | --- | --- | --- |
| PAY-01 | P1 | New merchant key | Submit once | One response, one payment, one charge |
| PAY-02 | P1 | New merchant key | Submit once, then retry after success | Two responses, same payment, one charge |

A timeout with an unknown outcome is a separate question. Send material unknowns to the Developer before recording an answer. Do not turn a current implementation detail into a business rule.

Use stable IDs for cases that need to survive refactoring, especially protected outcomes and confirmed regressions. Include relevant negative effects. Link to the decision through the owning requirement. Reuse a single source of truth and load only the affected cases. Skip new artifacts for changes where existing evidence suffices.

## Use the existing gates

1. **Architect and Developer** clarify outcomes, review changed rows and pin the approved revision. Discussion examples are specifications. Early Test Engineer planning starts only after contract approval. Neither authorizes writing executable fixtures or running tests.
2. **Implementer** receives relevant expectations and reports contradictions. Preserve expected values, case identities, assertions and test selection.
3. **Business Reviewer** independently derives cases from intent and invariants before inspecting the candidate. Where feasible, do this before reading detailed examples. Compare the sets, then check the candidate. Distinguish a missing test for a settled rule from a missing decision or violation. Route findings through the existing dispositions.
4. **Test Engineer** works after candidate-specific test authorization. Map examples to existing tests first. Add coverage within authorized paths and commands. Observe the public outcome and relevant effects independently of the code computing the answer. Compare discovered and executed IDs, including after filters or fixture changes. Report missing evidence and reproducible failures.
5. **Architect** summarizes changed expectations, verification gaps and residual risks. Preserve the detailed evidence with the delivery. Apply the existing acceptance rules.

A derived case within approved meaning can be tested under current authority. Associate it with the requirement in supplementary evidence. To change the approved example set, use the existing contract revision path. A production defect requires repair and fresh downstream gates. A defective fixture with unchanged meaning follows the test correction path. Never regenerate baselines to make a failure disappear.

## Choose checks by risk

| Concern | Useful check |
| --- | --- |
| Simple mapping | Native parameterized cases |
| Lifecycle | Transition table including invalid transitions |
| Invariant over many inputs | Generated properties with reproducible seeds |
| External interaction | Check observable effects at the integration boundary |
| Concurrency or recovery | Controlled interleavings, replay and failure injection |
| High consequence of false success | Demonstrate detection with a known bad fixture or isolated mutation within approved test scope |

Keep mandatory checks intact. Additional techniques depend on evidence and risk. Test infrastructure changes still need explicit scope. Review changes to defaults, parsers, comparisons and selection as carefully as changed expectations. Never let an unknown field, empty selection or skipped case silently pass. No universal runner, minimum case count or mutation quota is required.

## Try the synthetic pilot

From the AGAD root with Python 3.10 or later, run these commands.

```sh
python3 tools/validate.py examples/payment-retry.json
python3 examples/payment_retry.py
python3 -m unittest discover -s tests -p test_behavioral_examples.py -v
```

The [fictional record](../examples/payment-retry.json) illustrates declared decisions and evidence. The [small runner](../examples/payment_retry.py) reads the same examples and uses an in-memory ledger. The conformance suite injects an extra charge while keeping the response unchanged and checks that PAY-02 fails. This exercise covers serial retries only. It makes no provider calls and supplies no evidence about a deployed payment system.

## Optional version 2 record fields

Keep existing records unchanged when there are no examples. For machine-checked traceability, use these fields together.

- On an in-scope `confirmed` or `existing` requirement, include a nonempty `examples` array. IDs must be unique across the revision. Each example inherits the requirement ID and source.
- Inline cases contain `id`, optional `given`, `when` and `expect`. Each fact is nonempty text or an object with named fields. Projects validate their own domain types. For a native artifact use only `id`, `ref` and `digest`, e.g. a path with a case selector and the SHA-256 of the referenced file bytes in lowercase prefixed by `sha256:`. The project must resolve the selector and verify those bytes against the approved pin.
- Run `python3 tools/validate.py --example-digests RECORD.json` to print each participating revision and its digest. This mode reads contracts only and ignores events. The digest covers the ID-indexed examples and owning requirement IDs, statements, kinds and sources. Record the reviewed value as `example_digest` on the contract authorization, including policy authorization. Preserve it with trusted approval evidence.
- On every `submit_tests`, supply the independently computed `example_digest` of the cases used and an `example_results` array. Each row has exactly `id`, `status` (pass, fail, blocked) and `evidence`. The surrounding report binds the revision, candidate and delivery. Failed or blocked runs can report partial observations.
- Passing requires passing evidence once per example of each covered requirement. A missing case leaves that requirement uncovered. Only the existing prior Developer-approved gap for the whole non-invariant outcome permits omission. Never hide a failed or blocked result in a passing report. Mandatory checks, invariants and automatic acceptance rules still apply.

Run normal validation after recording evidence. The reference checker compares declarations. A party rewriting both the record and its digests can fabricate consistency. Keep authority and reviewed baselines outside the candidate's control. Where available, CI should compare with that trusted revision, verify referenced artifacts and capture actual execution IDs and results. Replay cannot authenticate approval, inspect files or prove that assertions were effective.

## Evaluate before expanding

Compare similar changes by risk. Track review minutes, interruptions, test maintenance after refactoring, missed regressions, defects caught and the cost of additional checks alongside [approval measures](risk-policy.md). Keep the simplest representation that preserves confidence.

Inspired by Matteo Vaccari's [Tests as data](https://martinfowler.com/articles/tests-as-data.html).

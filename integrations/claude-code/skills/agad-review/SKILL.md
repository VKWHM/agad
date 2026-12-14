---
name: agad-review
description: Derive independent business scenarios and assess an AGAD candidate against approved outcomes.
---

# Review business alignment independently

For a primary request, use `agad` to establish the Architect and current state. Delegates follow only their assigned part of this procedure.

## Architect — prepare the review

Confirm the submitted candidate belongs to the authorized revision. Give Business Reviewer approved intent, outcomes and invariants first. Withhold candidate contents, suggested scenarios, implementation rationale and previous conclusions until the reviewer records scenarios. Use separate calls if needed or a clean reviewer if the original context compromises independence.

Only the Developer may waive review for this exact existing candidate. First present evidence that the change is trivial and technical with no business or architectural change. Record explicit approval, rationale and source. If uncertain, obtain review. A waiver cannot erase findings. The trusted `agad_preflight.py waiver` helper checks declarations only.

## Business Reviewer — derive, then inspect

1. Record realistic scenarios by approved ID before inspecting candidate evidence. Where practical, do so before reading detailed examples. Include relevant success, denial, boundary, partial failure and concurrent actions. Ask which wrong rule could still satisfy every example.
2. Recover the exact candidate and full approved sources. Trace what each actor observes, including side effects that must never occur. For example, a retry might return the original receipt while also creating a second charge. Identify any evidence you cannot obtain with permitted observation.
3. For a replacement, now consult earlier evidence and the actual delta. Focus on affected invariants, cross-boundary effects and regressions. Explain any reduced depth with equivalence evidence. Broaden for sensitive behavior, missing baselines or uncertainty.
4. Return revision, candidate, scenario basis, coverage, evidence, uncertainty and fresh alignment (`aligned`, `misaligned` or `uncertain`). An empty findings list is valid. For each finding give an ID, scenario, relevant approved IDs or explicitly none, evidence, business impact and a focused question.

Classify a contradiction of an approved rule as `violation`, an uncovered possibility as `new_scenario`, unclear meaning as `ambiguity` and a potential adverse consequence as `risk`. Keep new possibilities separate from approved requirements.

## Architect — resolve and authorize

Present the review or waiver. Record the Developer’s disposition for every finding against the current candidate. The Developer may resolve it under the contract, require revision, exclude it with reason and revisit trigger, or accept risk consistent with mandatory outcomes. Route defects and semantic changes through the coordinator.

Obtain distinct provisional Developer approval before testing, even after a waiver. Only an eligible standing policy with fresh independent alignment and zero findings can replace this decision.

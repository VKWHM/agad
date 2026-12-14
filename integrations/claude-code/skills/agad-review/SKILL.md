---
name: agad-review
description: Coordinate or perform scenario-first independent AGAD business review.
---

# Business alignment

For a primary request use the `agad` coordinator. Architect supplies approved intent, revision, outcomes and invariants to an independent Business Reviewer. Keep candidate material, prior conclusions, suggested scenarios and implementation history out of the derivation context. Use a clean reviewer if contaminated. Separate calls are useful when the harness cannot withhold inspection context; the requirement is independence, not a call count.

**Derive first.** Record realistic success, denial, boundary, failure or concurrency scenarios by affected ID and business impact before accessing candidate evidence. Do not infer requirements from discovered possibilities.

**Then inspect.** Bind the scenarios to the exact submitted candidate and full approved source. Trace observable effects and counterexamples, not style. Prior reports and deltas can now focus fresh review on changed behavior, invariants and regressions. Explain reduced depth with equivalence evidence; broaden for uncertainty, sensitive behavior or missing baselines.

Return revision, candidate, scenarios, evidence, uncertainty and alignment (aligned, misaligned or uncertain). For each finding include ID, violation/new scenario/ambiguity/risk, scenario, requirement or none, evidence, impact and focused question. Empty findings are valid.

Architect presents results for Developer disposition of every finding: resolved under contract, revision, exclusion with reason and revisit trigger, or accepted risk consistent with mandatory outcomes. A waiver instead of review requires explicit Developer action after rationale for this existing candidate of a trivial technical change with no business or architecture change. Use `agad_preflight.py waiver` to check declarations if useful. Uncertainty means review. Neither path itself authorizes tests.

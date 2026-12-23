---
name: agad-review
description: Perform or coordinate independent AGAD business review of an approved production candidate, including scenario derivation and finding dispositions.
---

# AGAD review

Use `agad` to locate the core workflow and handoff obligations. The Architect briefs the named Business Reviewer with the approved outcomes and exact candidate reference while keeping candidate content and implementation-derived conclusions out of scenario derivation. Preserve that separation whether using one session or separate calls.

1. Derive scenarios from intent and invariants **before inspecting the candidate**. Consider plausible success, failure, boundary and concurrency cases as relevant. Where practical, derive them before reading detailed examples; look for behavior that could satisfy the examples but violate the rule.
2. Inspect the exact candidate against those scenarios. For replacements, use prior review and the actual delta only after independent derivation. Focus on affected behavior, invariants and regression paths; widen review where risk or uncertain evidence warrants it.
3. Report exact bindings, fresh alignment, scenario coverage and classified findings: violation, new scenario, ambiguity or risk. Give evidence, business impact and the decision or remediation question, using the core handoff format. An empty findings list is valid. Do not turn a new possibility or stylistic preference into a requirement.

The Architect presents the review or the rationale for a Developer waiver under the core eligibility rules, binds Developer dispositions to current findings, and obtains the distinct test authorization specified in the workflow and risk policy.

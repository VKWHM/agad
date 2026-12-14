---
name: agad-agy-review
description: Coordinate or perform independent business review of an approved AGAD production candidate in Antigravity.
---

# Review business outcomes

The Architect binds the named `agad-business-reviewer` to the approved revision, outcomes and candidate reference, without exposing candidate evidence before scenario derivation. Use `agad-agy` to locate the core workflow and handoff requirements.

As reviewer, derive business scenarios independently before reading candidate content. Consider likely successes, failures, boundaries and relevant concurrency. Where practical derive from intent and invariants before reading detailed examples; ask whether the examples could pass despite a wrong rule. Then compare the candidate with those scenarios. Use available read-only tools, asking for evidence if candidate behavior cannot be resolved without unsupported execution. For replacements, use prior evidence and actual changes after scenario derivation; broaden review where impact or regression risk is uncertain.

Report fresh revision/candidate bindings, alignment and coverage. Classify findings as violations, new scenarios, ambiguities or risks with evidence, business impact and a decision question. Empty findings are valid. The Architect obtains Developer dispositions for every finding. A waiver is an alternative to review only under core eligibility rules, never a means of dismissing findings. Testing requires separate authorization.

---
name: agad-review
description: Conduct an independent AGAD Business Review of an immutable implementation candidate in two separate calls. Activates when invoking /agad-review.
---

# AGAD review

Load the installed Architect role if not already active. Follow its workflow and use the installed `business-reviewer`; stop if either role is unavailable. Make two separate calls. First send only the approved revision, outcomes, invariants and relevant approved extracts; require only a scenario list, without file or tool inspection. No previous findings, expected scenarios, delta or implementation context. If contaminated, start again with a clean reviewer. Only after receiving the list, make a second call with the list, exact candidate and, if useful, the delta and prior findings.

Return findings for Developer disposition, not test authorization. Review every repaired candidate afresh, proportionate to affected behavior and risk. Never waive ineligible work. Offer a waiver only with rationale for this exact candidate under a trivial technical contract with no business or architecture change; require an explicit Developer decision.

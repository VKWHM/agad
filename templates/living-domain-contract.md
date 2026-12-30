# Living Domain Contract

- Change / contract ID:
- Revision / supersedes:
- Status: draft | approved | superseded
- Intent and business value:
- Vocabulary (term, meaning, misleading synonym):
- Scope / exclusions:
- Risk and why (trivial / routine / standard / critical):
- Change type: technical | business
- Architect teach-back of intended observable behavior, separate from recommended mechanism:
- For each critical or protected outcome decided here: new case, result the rule implies, Developer's answer in their words, match or how it was settled:
- Architecture boundaries / allowed changes (for recurring patterns: accepted precedent + source, or no applicable precedent; justify deviations):
- Invariants (stable IDs linked to required outcome checks):
- Mandatory verification checks and rationale:

| ID | Requirement / observable outcome | confirmed / existing / delegated / unknown | Source | In scope? | Developer decision / bounded delegation |
| --- | --- | --- | --- | --- | --- |

For delegated items: owner, bounds, exclusions and escalation trigger.
For unknowns: question, impact, owner and blocked work.

## External claims

What must be true outside this repository for the outcomes to work? Write "None" if nothing. Levels: `executed`, `primary` (exact quote from the owner's source for the version in use) or `inferred`. See [external claims](../docs/external-claims.md).

| ID | Claim | Level | Source, version and date read | Exact quote or observed result | Supports | Rechecked |
| --- | --- | --- | --- | --- | --- | --- |

Illustrate protected or ambiguous behavior in the requirement or teach-back: under what conditions does the answer change, and what must **not** happen? Cite existing native tests where useful. Don't duplicate them in a table or create a case inventory by default.

Only if [machine-checked case evidence](../docs/behavioral-testing.md#optional-version-2-record-fields) is needed, explain why in the rationale. Justify and obtain explicit Developer scope for any new infrastructure separately.

## Decisions and iteration

Decision ID, developer statement/source, rationale, affected IDs, revisit trigger. Escalation owner; stop when progress stalls or uncertainty appears. Ask unresolved material choices in the active conversation before proceeding; record the answer here afterward.

Earlier decisions that apply (`#<pull request>/D<number>`), or what was searched if none do. Publish this change's lasting decisions using the [decision record template](decision-record.md).

## Authorization

Developer decision reference, exact revision, approved scope and timestamp. Approval does not imply acceptance of implementation.

Optional standing policy: policy ID and approval source; category, exact allowed paths/checks, protected/architecture impact assessment and behavior-preservation evidence. No policy authority for unresolved outcomes.

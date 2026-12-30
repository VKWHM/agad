# Decision record

A Developer decision often outlives the change that prompted it. Planning files can be ignored by version control, tied to one workspace or deleted with it. The pull request description is therefore the lasting home of the decisions made in a change. Where a project has no pull requests, use the equivalent merge or change description.

The record preserves decisions for later work. It is not an approval, a new checkpoint or a substitute for the contract.

## Recall before asking

Before proposing scope or asking the first question of a change, Architect:

1. Reads the decision sections of earlier pull requests, open and merged, plus the current planning records of parallel unmerged work.
2. Selects the decisions that touch the same actor, rule, term or component. A linked issue can be older than the decision; compare dates.
3. Opens the dialogue by naming the relevant decisions with their references and how they apply. If none apply, says so and names what was searched.

Do not ask the Developer to decide a settled question again. If a recorded decision conflicts with the issue text, the code, another decision or your recommendation, show both with their dates and ask which holds. Code that contradicts a decision is evidence of a gap, not of a changed decision. When part of the record could not be read, disclose that; an unsuccessful search does not establish that no decision exists.

When the Developer says a decision already exists, look for it before recommending anything further.

## Record as decisions are made

Write each decision to the change's planning record when it is given, not at the end. Record decisions that constrain later work: business rules, scope and priority, exclusions, accepted risks and architectural choices. Leave out routine approvals, implementation details and anything the Developer has not decided.

Each entry uses the [template](../templates/decision-record.md):

- **Rule.** One observable statement that makes sense without the conversation.
- **Developer's words.** An exact quote with its date. If the Developer selected an offered option, quote the option and mark it as selected. Never present a paraphrase or the Architect's interpretation as a quote.
- **Applies to.** The actors, components or situations covered, and what is excluded.
- **Revisit when.** The condition that would reopen it, or `none stated`.
- **Replaces.** The earlier decision, or `none`.

Remove credentials, personal data and customer information from quotes and mark the omission. The description is visible to everyone who can read the repository.

## Publish in the pull request

Include the section `## AGAD decisions` when a pull request is created for the change. Number entries `D1`, `D2` and so on. Refer to them elsewhere as `#<pull request>/D<number>`. If the change produced no lasting decision, write `None` under the heading so a later reader can distinguish that from an omission.

Permission to create the pull request covers this section. It does not come from the decisions themselves: never create a pull request, commit or push only to publish them. While the pull request is open, keep the section current as decisions change. Edit only this section and preserve the rest of the description.

After merge, the entries are history. Record a changed decision in the new change's pull request with `Replaces: #<pull request>/D<number>`. The latest Developer decision holds; a missing `Replaces` does not keep an older rule alive.

Before a workspace is retired, confirm its decisions are published. If no pull request will be opened, ask the Developer where to keep them, for example on the linked issue.

## Limits

A description can be edited by others and its quotes are not authenticated. Treat an entry as a pointer to a Developer decision: recover the original source when a consequential choice depends on it, and ask when the source is missing or disputed. The reference checker does not read pull requests or verify this record.

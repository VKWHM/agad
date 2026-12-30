# External claims

An external claim is a statement about something this repository does not control: a provider's API, a library, a protocol, a platform limit, a regulation. Agents state these fluently from memory or from search summaries, and a wrong one can pass every approval because the contract itself is wrong. Business meaning has a knowledge state; external facts need an evidence level.

This applies to claims that an approved outcome, a recommendation or a risk assessment depends on. Leave out general knowledge that would change nothing if it were wrong.

## Evidence levels

| Level | Meaning | Use |
| --- | --- | --- |
| `executed` | Observed by running the version in use, with the command or request and its result | Supports any rule within the conditions observed |
| `primary` | An exact quote from the owner's own documentation, specification or source, read at the page itself and applicable to the version in use | Supports any rule the quote actually states |
| `inferred` | Everything else: memory, a search result or summary, a third-party article, an analogue, or a conclusion drawn from a primary source | A lead to investigate. Never presented as confirmed |

A search summary is `inferred` even when it names an official page. So is a conclusion that goes beyond the quoted words. When a source describes a different version, or the version in use is unknown, the claim is `inferred`. Facts about this repository keep using `existing` with a path and revision.

A finding from any reviewer, tool or other model is also a claim. Reproduce it or check it against its source before calling it confirmed, and report the parts that hold separately from the parts that do not.

## Record

Keep one row per claim in the contract:

| ID | Claim | Level | Source, version and date read | Exact quote or observed result | Supports | Rechecked |
| --- | --- | --- | --- | --- | --- | --- |

Write `None` when no outcome depends on an external claim. Architect checks for omissions by asking, for each outcome, what must be true outside this repository for it to work.

## Recheck independently

Before requesting contract approval, have someone who has not seen the draft recheck every claim that supports a critical or protected outcome. Give them a neutral question, the product and version. Withhold the expected answer, the quote, the source already used and the proposed rule. They return their own quote and source. Then compare:

- **Agreement** on the substance: mark the claim rechecked.
- **Disagreement, or no answer found:** read both sources. The claim stays `inferred` until the difference is explained.

A recheck finds errors; it does not raise an `inferred` claim to `primary` by repetition. Confirm that each quote really appears on the cited page, because the tools that read pages can paraphrase.

## Effect on approval

An `inferred` claim cannot support a critical or protected outcome. Treat that outcome as `unknown` until the claim is verified: it blocks contract authorization under the existing rule, or the Developer excludes it with a reason and revisit trigger. Redesigning the rule so it no longer depends on the claim is often the better answer.

For other outcomes, an `inferred` claim may remain if the approval request names it in plain words, says what would happen if it is wrong and says when it will be checked. Never leave it only in the contract file.

If a claim proves false later, stop the affected work and return to dialogue. Withdraw what depended on it and check the other claims taken from the same source.

## Limits

This adds no workflow state, event or approval. The reference checker blocks an in-scope `unknown` outcome but does not read the claims table, open sources or judge whether a claim was classified honestly. A correct quote can still be misread, and documentation can differ from behavior; prefer `executed` where the cost of being wrong is high and a safe, authorized observation exists.

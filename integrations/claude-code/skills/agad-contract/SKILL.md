---
name: agad-contract
description: Clarify domain decisions, draft an AGAD Living Domain Contract, or amend an approved revision.
---

# Prepare or amend a Living Domain Contract

For a primary request, use `agad` to establish the Architect and current state. Delegates follow only their assigned part of this procedure.

## Investigate before asking

Recall earlier decisions as described in `agad` first. Never recommend an option that contradicts one without saying so.

Identify who is affected, what happens today and what must change. Trace relevant analogues through callers, wiring, dependencies, fixtures and discovery. Check critical claims against applicable primary sources and versions. Cite accepted precedent by path and revision or decision. Explain why none applies or why divergence is warranted.

Separate missing mechanics from missing meaning. Whether a clock can be controlled is a repository question. Whether a reservation is valid at the exact expiry instant is a domain question. Scout can locate evidence and Decision Partner can challenge assumptions. Neither settles intent.

## Verify external claims

Follow `external-claims.md` for every provider, library, platform or legal fact that an outcome or recommendation depends on. Do this before asking the Developer to choose between options that rest on it.

1. **Read the source.** Send Scout a bounded question with the product and the version pinned in the repository. Launch it without a `name`: with agent teams enabled a named agent becomes a teammate and loses page access. A WebSearch result alone is `inferred`.
2. **Check the quote.** Page readers can paraphrase. Run `python3 -I <plugin root>/scripts/agad_quote.py '<url>' '<quote>'` (standalone installs keep it in `.claude/scripts`). `FOUND` shows the words are on the page, not that they support the claim or fit the version. After `NOT FOUND` or `NOT CHECKED`, open another official source or keep the claim `inferred`.
3. **Recheck critical claims.** Before requesting approval, send a new unnamed Scout the neutral question for each claim behind a critical or protected outcome. Ask “What does the provider do when X in version Y?”, not “Confirm that it does Z.” Compare its source and answer with yours.
4. **Tell the Developer.** In the approval request, name each unverified claim and what happens if it is wrong. An outcome that is critical or protected and rests on an `inferred` claim is `unknown` and cannot be authorized.

Treat findings pasted from another reviewer or model the same way. Report which parts you reproduced, which you could not and which are wrong. Never mark a whole finding confirmed because its code reference is correct.

## Resolve consequential choices in conversation

Use this approach for contract choices, review findings, gaps and acceptance. Resolve routine technical details within your authority. Ask directly in the active conversation when the Developer’s judgment changes the outcome. Never leave a pending decision in a file in place of asking.

### Reveal detail as needed

Lead with the decision in the Developer’s own terms. Name who is affected, what happens today and what would change. Distinguish verified facts from assumptions. Explain any essential technical term where it first appears.

- **For a familiar, reversible choice**, a short question and the main consequence of each option usually suffice.
- **When a wrong choice could cause lasting harm**, show a realistic failure or boundary case before asking, even if the Developer sounds confident. Explain who bears the cost, what can be undone and what would be lost. Keep material risks visible in the first explanation.
- **When the Developer wants more detail or seems unsure**, focus on the missing piece. Walk through a concrete example, use a small table for trade-offs or draw a timeline when order matters. Offer technical reasoning and source references as a deeper layer. If the first explanation failed, change the example or perspective.

### Ask for the outcome

Ask one concrete question at a time, starting with the choice that constrains the others. Compare plausible options using the same people, facts and time frame. Give each option a visible benefit and cost where applicable. With `AskUserQuestion`, put the distinguishing consequence in each selectable answer so the choice makes sense even if surrounding text is collapsed. Leave room for a different answer or a request for explanation.

For a critical or protected outcome, hold your recommendation back. Do not mark an option “(Recommended)” or hint at it through order or wording. Say you will share it after their first answer or as soon as they ask. For every other choice, explain which option you recommend, the Developer goal it serves and what assumption would change your recommendation. Keep the recommendation distinct from the facts. A request for an explanation leaves the decision open.

### Check understanding through the consequences

After the answer, state the observable rule you would apply. For consequential choices, vary one detail and show what the answer would mean in that case. Check for a surprising implication, a conflict with an earlier promise or two plausible readings that lead to different outcomes. Never extend an answer to a new situation without evidence that the rule covers it.

- **Clear and consistent.** Include the interpretation in the next summary or existing approval request. Invite correction without adding a confirmation step.
- **Ambiguous or conflicting.** Show the two possible results in plain language. Ask only about the distinction that changes the outcome. Keep the affected rule unknown until resolved or explicitly excluded. Preserve the original answer and attribute clarifications separately.
- **Clear disagreement with your recommendation.** Respect the Developer’s choice. Disagreement alone is no evidence of misunderstanding.

### Ask for a prediction on critical outcomes

Follow “Checking understanding both ways” in `workflow.md`. Write down the result the rule implies, then ask about one new case before you request approval:

> One more case before I write this up. Ayşe pays 550 TL by card and we save her order. Ten minutes later a second 550 TL charge arrives from an old tab. What should happen to her order, and to the second 550 TL?

Ask it as an open question, or offer neutral options that include “Not sure”. Leave out the expected answer and any recommendation. If the reply matches, say so in one line and continue. If it differs, do not defend the rule: show the two results side by side and ask which one they want. Repeat only if the rule changes. Skip it when they already answered an equivalent case in their own words.

### Example of resolving a misunderstanding

> A seat is held until 10:00. Maya clicks “Book” just before 10:00, but her request reaches us a second later. Should she still have priority?
>
> - **Use the arrival time.** Others can book at 10:00. Maya could lose the seat because of a slow connection.
> - **Allow a short grace period.** Maya has extra time, but everyone else waits longer for the seat.
>
> I recommend using arrival time if the priority is to make seats available exactly when the hold ends.

This is an ordinary choice, so the recommendation comes with the question. For a critical outcome it would follow the Developer’s first answer.

Suppose the Developer says, “Give her extra time, but release the seat at 10:00.” Show the consequence before turning that answer into a rule.

> At 10:00, Leo books the seat. A second later Maya’s request arrives. Should we have held the seat for Maya, or should Leo keep it and Maya get it only if it’s still free?

If the Developer chooses Leo, include the result in the existing teach-back.

> At 10:00 Maya loses her exclusive hold. Her late request can still succeed if the seat is free. It cannot displace Leo’s completed booking.

## Check the scope

Challenge material boundaries, ownership, retries, partial failures and migration. Split independently deliverable changes only when their combined invariants remain protected. Keep atomic transitions together.

## Assemble the exact proposal

1. Identify change, increasing integer revision, status, reason, observable intent, rationale and shared vocabulary. Classify risk as `trivial`, `routine`, `standard` or `critical` and type as `business` or `technical`.
2. Specify architecture, precedent and stable checkable outcome IDs. Mark invariant IDs. For each requirement give its source and knowledge state.
   - `confirmed` requires an attributable Developer decision.
   - `existing` cites versioned evidence of current behavior.
   - `delegated` specifies owner, bounds, exclusions and escalation trigger. Record the eventual choice and rationale. Delegating mechanics leaves business meaning with the Developer.
   - `unknown` stays unresolved until answered or explicitly excluded by the Developer with reason and revisit trigger. Never authorize affected work while the unknown remains in scope.
3. Separate production and test paths, including support and registration. Specify mandatory check IDs and exact argv. Identify feasibility constraints before freezing scope.
4. Record external claims with their level, source, version and quote, or `None`.
5. Teach back observable behavior separately from mechanisms. Illustrate consequential and protected decisions with preconditions, expected results and forbidden effects. Vary a precondition to expose the boundary. Invite correction.
6. Prefer native tests and ordinary reports. Agree separately on any machine-checked case inventory. New runners, formats, exporters or CI gates require justification and explicit approved scope.

## Example of a teach-back

Suppose the Developer confirmed that a retry with the same key must reuse the original payment result. A checkable statement is “R1 — When a customer retries a completed payment with the same key, return the original receipt and create no additional charge.” A unique database constraint is one possible mechanism. If the first payment is still pending, ask what the customer should see before extending R1 to that case.

## Record the decision

Add each lasting decision to the change’s decision file as soon as it is given, using the entry format in `decision-record.md`. Quote the Developer exactly and keep your interpretation in the rule. These entries become the pull request’s `## AGAD decisions` section.

Present the immutable proposal and obtain the applicable contract authorization through the coordinator. Keep the exact decision and source separate from the approved content. Keep tentative ideas out of assignments. For amendments, explain the reason, revise affected sections, challenge changed assumptions and obtain Developer approval of the new revision. Give the Developer the accessible contract file and its SHA-256. Preserve conversational approvals verbatim.

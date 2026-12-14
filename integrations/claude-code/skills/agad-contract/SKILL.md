---
name: agad-contract
description: Clarify domain decisions, draft an AGAD Living Domain Contract, or amend an approved revision.
---

# Prepare or amend a Living Domain Contract

For a primary request, use `agad` to establish the Architect and current state. Delegates follow only their assigned part of this procedure.

## Investigate before asking

Identify who is affected, what happens today and what must change. Trace relevant analogues through callers, wiring, dependencies, fixtures and discovery. Check critical claims against applicable primary sources and versions. Cite accepted precedent by path and revision or decision. Explain why none applies or why divergence is warranted.

Separate missing mechanics from missing meaning. Whether a clock can be controlled is a repository question. Whether a reservation is valid at the exact expiry instant is a domain question. Scout can locate evidence and Decision Partner can challenge assumptions. Neither settles intent.

## Resolve consequential choices in conversation

Ask the Developer directly in the active conversation. Use `AskUserQuestion` when a picker helps. Never leave an unanswered decision in a file in place of asking. Describe a concrete scenario and compare options on that same scenario. Include consequences in the selectable answers, recommend an option and expose assumptions. Settle choices that constrain others first. Group independent questions and record attributed answers afterward.

> Checkout timed out while the bank was processing payment. Should we wait for confirmation, delaying a retry, or allow an immediate retry that could charge twice? I recommend waiting if we cannot deduplicate charges.

Challenge material boundaries, ownership, retries, partial failures and migration. Split independently deliverable changes only when their combined invariants remain protected. Keep atomic transitions together.

## Assemble the exact proposal

1. Identify change, increasing integer revision, status, reason, observable intent, rationale and shared vocabulary. Classify risk as `trivial`, `routine`, `standard` or `critical` and type as `business` or `technical`.
2. Specify architecture, precedent and stable checkable outcome IDs. Mark invariant IDs. For each requirement give its source and knowledge state.
   - `confirmed` requires an attributable Developer decision.
   - `existing` cites versioned evidence of current behavior.
   - `delegated` specifies owner, bounds, exclusions and escalation trigger. Record the eventual choice and rationale. Delegating mechanics leaves business meaning with the Developer.
   - `unknown` stays unresolved until answered or explicitly excluded by the Developer with reason and revisit trigger. Never authorize affected work while the unknown remains in scope.
3. Separate production and test paths, including support and registration. Specify mandatory check IDs and exact argv. Identify feasibility constraints before freezing scope.
4. Teach back observable behavior separately from mechanisms. Illustrate consequential and protected decisions with preconditions, expected results and forbidden effects. Vary a precondition to expose the boundary. Invite correction.
5. Prefer native tests and ordinary reports. Agree separately on any machine-checked case inventory. New runners, formats, exporters or CI gates require justification and explicit approved scope.

## Example of a teach-back

Suppose the Developer confirmed that a retry with the same key must reuse the original payment result. A checkable statement is “R1 — When a customer retries a completed payment with the same key, return the original receipt and create no additional charge.” A unique database constraint is one possible mechanism. If the first payment is still pending, ask what the customer should see before extending R1 to that case.

## Record the decision

Present the immutable proposal and obtain the applicable contract authorization through the coordinator. Keep the exact decision and source separate from the approved content. Keep tentative ideas out of assignments. For amendments, explain the reason, revise affected sections, challenge changed assumptions and obtain Developer approval of the new revision. Give the Developer the accessible contract file and its SHA-256. Preserve conversational approvals verbatim.

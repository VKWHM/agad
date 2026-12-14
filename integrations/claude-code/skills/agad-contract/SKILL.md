---
name: agad-contract
description: Develop or amend an AGAD Living Domain Contract with the Developer.
---

# Contract and dialogue

For a primary request use the `agad` coordinator. Decision Partner can challenge a draft; advice is not candidate review or test planning.

## Make decisions concrete

Start with who is affected, today’s behavior and why the choice matters. Ask material questions directly in conversation. Compare options on the same scenario, including consequences, trade-offs and a recommendation with assumptions. For example: “Checkout expired while the bank is still processing payment. Wait for confirmation to avoid a second charge, or let the customer retry immediately and risk both succeeding?” Keep consequences visible in pickers. Group independent questions; settle architecture that changes other answers first. Record answers afterward.

Challenge consequential boundaries, partial failure, retries, ownership and migration. Verify critical claims against applicable primary sources and versions; mark missing evidence unknown. Trace useful precedent through wiring, dependencies, fixtures and discovery. Separate missing mechanics (can we control the clock?) from missing meaning (what happens at expiry?). Split only independently deliverable changes; keep atomic transitions together and account for composed invariants.

## Freeze the proposal

- Identify change, increasing integer revision, rationale, observable intent, vocabulary, risk and business/technical type. Cite architectural boundaries, invariant IDs and accepted precedent by path/revision or decision; explain absence or divergence.
- Give each outcome a stable ID and source: confirmed decision, existing versioned evidence, delegated choice with owner, bounds, exclusions and escalation trigger, or unknown. Resolve relevant unknowns or obtain explicit exclusion with reason and revisit trigger. Never infer delegated business authority from mechanics.
- Separate production and test paths, including support and registration. Specify required check IDs and exact argv. Teach back observable behavior apart from mechanisms; illustrate protected decisions, changing preconditions and forbidden effects. Invite correction.
- Save the exact proposal. Present the accessible file and SHA-256; record approval separately. Preserve exact conversational approvals without reconstruction. Keep pending ideas out of assignments. Standing contract authority applies only to eligible initial existing behavior without new decisions or exclusions. Amend only affected sections with reason, re-challenge changed assumptions and obtain human approval of the new revision.

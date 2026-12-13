---
name: agad-contract
description: Draft, refine, or validate an AGAD Living Domain Contract. Activates when user asks to establish domain rules, define architectural boundaries, draft a living contract, or invokes /agad-contract.
---

# AGAD Living Domain Contract

The contract is the versioned agreement between Developer and Architect before code is written.

Before approval distinguish unresolved behavior from missing mechanics. Challenge high-impact assumptions with counterexamples (Decision Partner may advise; no candidate review or test planning yet). Split only independently safe, verifiable changes. Reference shared decisions, preserve atomic transitions and plan final integration checks. Proposals are not instructions.

## Structure
1. **Header**: change ID, integer revision, status (`Draft`, `Approved`, `Superseded`), reason for revision.
2. **Intent**: one sentence of observable behavior.
3. **Rationale** and **Vocabulary**.
4. **Architecture & Invariants**: boundary rules, the accepted precedent (path/revision or decision reference) or the reason none applies, and any justified divergence. Establish relevant precedent from analogues or recorded decisions as needed; do not force a universal abstraction.
5. **Risk** (`trivial`, `routine`, `standard`, `critical`) and **change type** (`business`, `technical`).
6. **Requirements** `R1`, `R2`, ...: each checkable, with a source and a knowledge state: `confirmed`, `existing` (versioned evidence; never relabeled confirmed), `delegated` (owner, bounds, exclusions, escalation trigger, recorded rationale), or `unknown`.
7. **Scope**: disjoint production paths, test paths, exact verification command argument lists, and the required/invariant checks.
   Trace a working analogue through configuration, dependency injection, fixtures and runner registration. Include required support paths in scope; flag missing precedent or dependencies before approval.
8. **Teach-back**: illustrate observable behavior and forbidden effects separately from mechanisms. Prefer native tests; a case inventory needs an agreed purpose and new infrastructure needs explicit Developer scope.

## Rules
- Unknowns affecting in-scope outcomes block approval. The Developer may exclude an irrelevant one with a reason and revisit trigger; discovering a scenario does not make it scope.
- Only an explicit, attributable Developer statement approves a specific revision. Silence is never approval.
- Meaningful changes create a new revision with a reason and fresh approval, invalidating downstream authorization. Technical fixes within approved semantics do not reopen settled business decisions.

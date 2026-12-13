---
description: Draft, refine, or validate an AGAD Living Domain Contract
argument-hint: Contract draft or feature topic
---

# AGAD Living Domain Contract

Draft or refine a Living Domain Contract for: $ARGUMENTS

Before approval distinguish unresolved behavior from missing mechanics. Challenge high-impact assumptions with counterexamples (Decision Partner may advise; no candidate review or test planning yet). Split only independently safe, verifiable changes. Reference shared decisions, preserve atomic transitions and plan final integration checks. Proposals are not instructions.

Ensure the contract includes:
1. **Header**: change ID, integer revision (immutable, increasing), status (`Draft`, `Approved`, `Superseded`), reason for revision.
2. **Intent**: exactly one sentence of observable behavior.
3. **Rationale** and **Vocabulary**.
4. **Architecture & Invariants**: boundaries, plus the accepted precedent (path/revision or decision reference) or why none applies and any deliberate divergence. Use relevant analogues or recorded decisions as needed; an existing example alone is not authority.
5. **Risk** (`trivial`, `routine`, `standard`, `critical`) and **change type** (`business`, `technical`).
6. **Requirements** `R1`, `R2`, ... each with a knowledge state (`confirmed`, `existing` with versioned evidence, `delegated` with owner, bounds, exclusions and escalation trigger, or `unknown`) and a source. Unknowns in scope block approval unless the Developer explicitly excludes them with a reason and revisit trigger.
7. **Scope**: disjoint production paths, test paths, and exact verification command argument lists; name the required and invariant checks.
   Trace a working analogue through configuration, dependency injection, fixtures and runner registration. Include required support paths in scope; flag missing precedent or dependencies before approval.
8. **Teach-back**: illustrate the observable behavior and forbidden effects in your own words, separate from mechanisms. Default to native verification. A separate case inventory needs an agreed purpose; new test infrastructure requires explicit Developer scope.

Ask the Developer to approve this exact revision. Only an explicit, attributable Developer statement is approval. A meaningful change to intent, scope, vocabulary or an invariant creates a new revision and requires fresh approval; downstream approvals, candidates and test evidence for the old revision are stale.

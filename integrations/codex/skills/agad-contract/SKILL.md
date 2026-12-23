---
name: agad-contract
description: Draft, refine, or validate an AGAD Living Domain Contract. Activates when user asks to establish domain rules, define architectural boundaries, draft a living contract, or invokes $agad-contract.
---

# AGAD Living Domain Contract

Use as Architect to prepare the versioned agreement with the Developer. Use `agad` to locate the governing core workflow, role contracts and risk policy. Scout evidence and Decision Partner advice are optional inputs, not decisions.

## Structure
1. **Header**: change ID, integer revision, status (`Draft`, `Approved`, `Superseded`), reason for revision.
2. **Intent**: one sentence of observable behavior.
3. **Rationale** and **Vocabulary**.
4. **Architecture & Invariants**: boundary rules, the accepted precedent (path/revision or decision reference) or the reason none applies, and any justified divergence. Establish relevant precedent from analogues or recorded decisions as needed; do not force a universal abstraction.
5. **Risk** (`trivial`, `routine`, `standard`, `critical`) and **change type** (`business`, `technical`).
6. **Requirements and invariants**: stable, checkable IDs with source and knowledge state: `confirmed` (Developer decision), `existing` (versioned evidence), `delegated` (owner, bounds, exclusions and escalation trigger; record actual choices and rationale), or `unknown`. Delegating mechanisms does not delegate business meaning.
7. **Scope**: disjoint production and test paths, exact mandatory verification argv and invariant checks. Distinguish this authorization from an individual work assignment.
8. **Teach-back**: state observable outcomes separately from mechanisms. Illustrate material preconditions, expected outcomes and forbidden side effects. Use `behavioral-testing.md` to distinguish native evidence, an agreed machine-checked case inventory, and independently scoped test infrastructure.

Investigate repository-answerable questions first. Resolve or explicitly exclude material unknowns using the core workflow; do not relabel observed behavior as confirmed. Present the exact revision for the appropriate contract gate. For standing authorization, record the actual risk assessment and decision provenance as specified in `risk-policy.md`; a draft or example discussion supplies no authority.

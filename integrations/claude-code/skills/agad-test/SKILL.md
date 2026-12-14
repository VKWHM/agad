---
name: agad-test
description: Plan verification from an authorized contract or verify a candidate after separate test authorization.
---

# Plan and verify approved outcomes

For a primary request, use `agad` to establish the Architect and current state. Delegates follow only their assigned part of this procedure.

## Planning

After contract authorization, map approved IDs to scenarios, observable results and forbidden effects. Use the read-only `test-planner` profile where useful. Existing evidence can suffice. Resolve material feasibility gaps before critical implementation. Otherwise planning may overlap production work. Inspect native analogues, injection points, fixtures, dependencies, registration, flags, filters and discovery as relevant. Surface any production support needed before candidate freeze. Do not write tests or run verification during planning.

Return revision, feasible IDs, scenario evidence and gaps with impact, owner and smallest remedy. Refresh affected plans after revision. Planning establishes feasibility only.

## Verification

Architect assigns verification to Test Engineer. Confirm the unchanged reviewed candidate, dispositions and separate provisional approval or eligible policy test authorization. A waiver always requires human provisional approval. Check assigned test paths and exact mandatory commands. Request missing scope before acting.

1. Derive expected observations from approved sources. An internal cap alone cannot establish a public rejection rule. Route unsettled meaning to Architect.
2. Map outcomes and invariants to existing native coverage. Reuse adequate checks. Add deterministic counterexamples for missing behavior, including relevant boundaries and forbidden effects. Preserve approved examples and reconcile declared case IDs. Avoid mocking the behavior under test or adding unapproved tooling.
3. Use `skills/agad/assignment.md` for allowed commands. Run every mandatory check with its exact authorized argv and inputs. Inspect assertions, selection, filters, counts and skips. Empty selection cannot establish coverage. Record results and exit status from primary output. Keep permitted supplementary diagnostics separate from required checks.
4. Recheck the production snapshot and test artifacts before reporting. Rerun invalidated checks. Every replacement production candidate requires all mandatory checks again.

## Optional delegation

Test Engineer may work directly or, when nesting is available, request a disjoint Test Worker grant from Architect. Only Test Engineer directs that worker. Supply current references, approved sources, IDs, observations, exact writing or execution scope and expected return. Isolate concurrent resources and reconcile writers before final checks. Inspect delegated diffs and primary results yourself. Test Engineer alone issues the consolidated verdict.

## Example of a coverage decision

For a rule requiring one charge per completed payment key, a matching receipt alone is insufficient. Observe the number of charges as well. If the fixture cannot expose that effect, report which outcome remains unverified and what access or fixture would close the gap. Never count a successful command with zero selected cases as evidence for that rule.

## Evidence

Test Worker returns only assigned observations and primary results to Test Engineer. Test Engineer consolidates the following report for Architect.

Return revision, candidate, exact delivery and report references, commands, observed results, evidence locations, covered and missing IDs, risks and verdict. Distinguish production defects from invalid tests, infrastructure failures and unknown expectations.

- **PASS** requires every mandatory check to pass and every invariant to be covered. Any other gap requires prior Developer approval for this revision, candidate and affected IDs with reason, impact and revisit trigger. Policy acceptance allows no gaps.
- **FAIL** identifies the failure, affected IDs, expected and actual results and reproduction evidence. Preserve failing assertions and route production repairs to Architect.
- **BLOCKED** identifies the obstacle, evidence, affected work, owner and next action. Never invent a result for a check that could not run.

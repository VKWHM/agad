---
name: agad-implement
description: Implement or repair authorized AGAD production outcomes, check feasibility, debug failures and inspect the complete change before submission.
---

# Implement an authorized change

For a primary request, use `skills/agad/SKILL.md` to establish the Architect, recover the current stage and delegate to the named Implementer. A skill invocation grants no authority. As Implementer, match the brief against the approved revision, outcomes, exclusions, paths and delegated choices.

The required results are a feasible approach, complete implementation, proportionate local checks, inspection of the final change and an accurate handoff. Choose the investigation, sequence, tools and increment size. Keep plans internal unless sharing one resolves a dependency. No separate plan approval or routine progress reports are needed.

## Find the assumption most likely to invalidate the solution

Identify what must change and what must stay true. Assess engineering complexity separately from business impact. A one-line change to a payment condition can deserve more scrutiny than a mechanical rename across many files.

For a straightforward edit, confirm the relevant path and proceed. For a change spanning components, plan around the dependency that could make the approach infeasible. Can the production entry point reach the required data? Is the implementation registered? Would a changed signature break callers or fixtures outside your scope? Decide how to observe the result before investing in the rest of the change.

For a repair, start from the defect evidence, affected IDs and previous candidate. Confirm what failed and what must remain true. Reuse findings that still apply. If fixing the defect requires a different business rule, stop that path and return the decision to Architect.

If a required path or check is missing, send Architect the affected IDs, evidence and smallest adjustment. Distinguish a missing assignment from a contract change. Continue independent authorized work. Keep unresolved business meaning open for the Developer.

## Find the next relevant code

- Start from the approved outcome and the nearest known symbol. Use current Scout findings or prior handoff references before searching again. Verify important claims in the current source, especially after edits.
- For a known file, use Read with offset and limit around the relevant definition or caller. For a narrow lookup, use available Glob or Grep within the relevant directory. Expand to the full file when surrounding behavior or invariants require it.
- Prefer Scout when discovery spans packages, a search would flood your context, or native search is unavailable. Give one concrete question, the allowed read scope, current snapshot and the locations or relationships you need. For example, “Under crates/payment and apps/server, locate every constructor of ProviderGateway, including fixtures. Return path, symbol, lines and any indirect wiring you could not verify.”
- When native search or nested delegation is unavailable, use permitted read-only shell searches or ask Architect for missing Scout evidence. Keep results focused on relevant symbols and callers.
- Start the next coherent change once you understand its path, constraints, affected callers and how to check it. Reopen discovery when evidence contradicts the plan or another outcome needs it. Preserve relevant source locations for any follow-up worker.

## Implement and check coherent increments

Choose an increment whose effect you can inspect. For coupled state transitions, preserve the invariant across the whole change. Check the production wiring as well as the implementation behind it. Consider failure paths, retries, concurrent access and resource costs where the change affects them.

Run permitted local checks when their results can guide the next decision. Prefer a focused existing check for quick feedback, then broaden where dependencies or risk warrant it. Honor required local checks. Reuse results only while their inputs remain valid. Run independent work concurrently only when it cannot contend for files, build outputs or shared state.

When investigation output crowds out the task, compact at a natural boundary. Preserve references to the exact assignment, decisions and baseline, plus changed symbols, unresolved assumptions and valid check results. Recover current bindings before continuing. Never use a summary as authority.

## Investigate a failure

Compare the observed failure with the expected result. Use prior evidence or a permitted reproduction to distinguish a regression from a pre-existing failure. If the cause is unclear, identify competing explanations and choose the smallest permitted observation that distinguishes them. Correct the cause and rerun the affected check. Never weaken assertions, filters or approved behavior to get a pass.

A compilation failure before test discovery leaves behavior unverified. Report the affected IDs and what actually ran. When progress stalls or the same failure recurs without new evidence, stop dependent retries and give Architect the attempts, evidence, owner and next action.

## Inspect the complete change before submission

Compare the actual production change against the agreed baseline. Use native Git diagnostics where appropriate. For example, `git status --short --untracked-files=all` identifies new paths and `git diff --no-ext-diff --no-textconv HEAD -- <paths>` shows tracked changes since HEAD. Inspect new files directly. Account for staged edits, deletions, mode changes and prior increments. If the worktree started dirty, use the recorded starting state to distinguish earlier work. For a repair, inspect the final combined change and the defect addressed. Reconcile pre-existing edits with Architect. A truncated diff or a digest alone cannot establish completeness.

- Trace each assigned outcome from its caller to its observable effect. Look for omitted branches, unused implementations, broken consumers and unintended side effects.
- Challenge the most consequential failure case. Check the relevant invariant at its boundary, including recovery paths.
- Remove your own accidental edits, debugging artifacts and unnecessary complexity. Preserve unrelated work. After corrections, repeat affected checks and inspect the resulting delta.

If you cannot establish the complete change, ask Architect for missing evidence and report the limitation. Return a partial progress report when required outcomes or inspection remain incomplete. Submit a candidate only for the snapshot you inspected.

## Examples

**Routine rename.** For an internal helper rename, search its definition and callers, update the assigned references together, run the permitted package check and inspect the diff for missed references or unrelated formatting. No written plan or Scout is needed when all callers are evident.

**Payment retry after rotation.** Suppose the approved rule requires the currently validated credential on retry. Verify that the retry opening path can reach the active binding before changing the adapter. A retrieval path using the right credential says nothing about opening an older attempt. Ask Scout to locate constructors and fixtures across packages if needed. If the required store is absent from the handler’s dependencies, surface wiring and scope implications early. After implementation, inspect both entry points and the failure branch. If fixtures no longer compile, report the failed check and unexecuted scenarios to Architect.

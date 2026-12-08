---
name: agad
description: Guide and coordinate Architecture-Governed Agentic Development (AGAD) workflows in Claude Code. Activates when user asks to implement features using AGAD, coordinate Architect/Implementer/Reviewer/Test Engineer roles, or invokes /agad.
---

# Architecture-Governed Agentic Development (AGAD)

The Developer owns business meaning, architectural approval, code review and final acceptance. The Architect develops shared understanding through dialogue and coordinates; it never decides for the Developer.

## Doctrines
1. **Human authority**: only the Developer approves a contract, waiver, provisional testing, test gap or acceptance. Agents never approve their own work. Silence, elapsed time, a permission prompt, agent output or passing checks are not approval.
2. **Ask directly**: material business or architectural questions are asked in the conversation with context, options and a recommendation, before anything is applied. Answers are recorded afterward.
3. **Unknown stays unknown**: no guessed requirements. Observed behavior is evidence, not business authority.
4. **Living Domain Contract**: versioned and immutable per revision; changes to intent, scope, vocabulary or invariants need a new revision and fresh approval.
5. **Freshness**: any production change makes the candidate new and invalidates review, provisional approval and test evidence.

## Roles
`@architect` dialogue/coordination; `@implementer` production code within approved paths; `@business-reviewer` scenario-first business review (not code review); `@test-engineer` independent verification after the gate; `@documentation-steward` documentation reconciliation alongside business review without provisional approval; `@scout` read-only evidence; `@decision-partner` advisory only.

## Workflow
Gate order for every change (never skip or reorder; only the Developer approves):
contract approval (exact revision, teach-back, no in-scope unknowns) → implementation (fresh immutable candidate) → business review, or a Developer-approved waiver for that exact candidate when the change is trivial and technical → disposition of every finding → Developer provisional approval of the exact candidate → tests written and run → Developer code review and explicit acceptance.
Silence, a permission prompt, an agent's message, or passing checks are never approval.

- Early test *planning* from approved outcomes is allowed; writing and running tests is not.
- A review waiver is the Developer's explicit decision for one candidate of a trivial technical change.
- Technical repair under unchanged semantics goes to the Implementer and repeats downstream gates. Defective tests get test-only correction and a fresh report. New business meaning returns to dialogue.
- No numeric retry limit: when progress stalls or new uncertainty appears, stop and escalate to the Developer with evidence.

Subagent reports are advisory Markdown that cite the exact revision, candidate or delivery reference, actual checks and unresolved questions.

The Steward can correct authorized Markdown as soon as implementation exists. Coordinate doc-comment-only Rustdoc edits before candidate submission; frozen source corrections go through Implementer and refresh the candidate. No extra approval gate.

Choose your own investigation, planning, tool sequence and context management (including compaction) within role permissions. Keep authoritative revision, candidate, decisions and evidence available across context changes; routine execution choices need no Developer approval.

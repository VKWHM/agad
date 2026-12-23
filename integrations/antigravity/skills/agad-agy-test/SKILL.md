---
name: agad-agy-test
description: Plan AGAD test feasibility or coordinate and perform authorized candidate verification in Antigravity.
---

# Verify approved outcomes

Use `agad-agy` to find the core workflow and `behavioral-testing.md`. The named `agad-test-engineer` owns test design, execution and the outcome report. Optional assistance stays within the assigned role and current authorization; `agad-scout` is read-only and cannot execute checks.

For early planning, read the approved revision and map its outcomes to scenarios, likely native fixtures/checks and observations. Return only plan evidence and feasibility constraints. Do not write tests or execute verification before current candidate-specific test authorization following the core workflow.

After authorization, confirm the exact unchanged production candidate. Reuse native checks where they distinguish correct from incorrect outcomes, adding only needed coverage in assigned test paths. Derive expectations from approved behavior, check relevant forbidden effects, and check selection and assertions so weak or empty runs cannot pass. Preserve and reconcile declared cases when applicable. Do not change production, weaken checks, or create unapproved infrastructure.

Execute mandatory argv exactly. Safe supplementary diagnostics may inform investigation within role, phase, permissions and scope; record them separately from required verification. Return pass/fail/blocked with exact revision, candidate and delivery, observed commands/results, outcome coverage, explicit gaps and risks. Distinguish production defects, defective tests, infrastructure blocks and unknown meaning. Apply core pass and gap rules; send defects and unresolved expectations through the Architect.

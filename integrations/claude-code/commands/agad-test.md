---
description: Plan AGAD verification read-only or run authorized candidate checks
argument-hint: Approved contract outcomes to verify
---

# AGAD test

Task: $ARGUMENTS

Load the installed Architect role if not already active and follow its workflow. After approval of the exact revision, use `test-planner`, the read-only Test Engineer planning profile. Complete planning before assigning critical implementation; otherwise planning may run in parallel. Planning uses only Read, Glob and Grep, never Bash even if a tool is missing. Request paths or approved extracts instead. Planning produces feasibility and gaps, not tests or a verdict.

Assign verification only to `test-engineer` after independent Business Review (or an eligible explicit Developer waiver) and separate provisional approval for the exact unchanged candidate. Verified standing-policy test authorization is an alternative only within approved scope after a fresh aligned independent review with no findings, never after a waiver. Supply approved sources in both phases, not pending or implementation-derived expectations. Mandatory checks, invariant coverage and separate delivery acceptance remain. If a required role or authority is unavailable, stop the affected phase and report; do not substitute a generic worker or self-elevate.

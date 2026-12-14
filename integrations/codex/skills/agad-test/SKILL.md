---
name: agad-test
description: Plan AGAD verification feasibility from an approved contract, or design, run and report verification after candidate-specific test authorization.
---

# AGAD test

Use `agad` to locate the core workflow, scope and evidence rules; consult `behavioral-testing.md` for case strategy. Architect hands the work to the named Test Engineer. The Engineer owns the strategy and report. Optional bounded assistance is limited to the helper's actual role, current phase and authorized assignment; a read-only Scout cannot write or run tests. Do not delegate approval or report ownership.

## Planning

Once the revision is approved, map approved outcome IDs to likely scenarios, native checks, fixtures and required observations. Flag feasibility blockers and coverage unknowns; inspect relevant sources read-only as needed, but do not author tests or execute verification. Return scenario-plan evidence only. Bind any plan used later to the current revision.

## Verification

Recover provisional Developer approval or eligible standing test authorization for the exact reviewed candidate before writing or running tests. A valid waiver requires separate human provisional approval. Derive expectations from approved outcomes, not candidate behavior. Reuse adequate native tests and add missing coverage in assigned test paths. Check relevant outcomes and forbidden effects, including negative and boundary cases. Inspect selection, filters, fixtures and assertions so an empty or weakened run cannot stand in for coverage. Reconcile declared case IDs when applicable; do not build unapproved tooling.

Run mandatory checks with the exact authorized argv, preserving filters and inputs. Safe supplementary diagnostics that fit the role, phase, permissions and authorized scope can inform investigation; report them separately and never use them as replacement verification. Do not edit production or alter expectations to hide failure.

Report pass, fail or blocked for the exact revision, candidate and delivery, with actual commands/results, covered and missing outcomes, defects, approved gaps and remaining risks. Distinguish implementation defects, invalid tests, infrastructure blockers and unknown expected behavior. Apply core gap and pass criteria; approval of a gap is not discretionary and never excuses a mandatory check. Route defects and ambiguity through the Architect; test-only correction requires fresh evidence.

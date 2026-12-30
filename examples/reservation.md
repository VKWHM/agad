# Worked example: reservation cancellation

This fictional example demonstrates process, not a recommended business policy.

The Developer requests cancellation of a draft reservation. Architect asks what “draft” means and whether sent reservations can be cancelled. Developer confirms draft cancellation, excludes sent reservations from this change, and asks the Architect to preserve their verified existing behavior. No separate approval is needed for each existing convention.

Architect may ask a Scout simply “Where is the reservation lifecycle implemented, and what are its callers?” without a formal handoff envelope. Scout returns relevant paths, observed facts and uncertainty; the formal contract contains the evidence that supports its decisions. Architect inspects the existing reservation lifecycle and records it as the relevant architectural precedent, without assuming that every historical implementation is authoritative. No new abstraction or competing lifecycle API is needed. The compact machine-readable example records this evidence as an optional `architecture_precedent` annotation; the checker verifies its structure, not the repository facts.

Contract reservation-cancel revision 1 defines R1: cancelling a draft transitions it to cancelled. R2: attempts on sent reservations preserve the existing rejection. No outcome depends on a provider, library or other external behavior, so the contract records its external claims as “None”. The developer approves revision 1. Implementer submits candidate production-A.

Business Reviewer finds F1: cancelling an already-cancelled reservation has unspecified semantics. It reports a newly discovered scenario, not a requirement violation. Architect presents the question. Developer chooses idempotent success, producing R3 and revision 2. Revision 1 authorization no longer applies. This outcome is neither critical nor protected, so the ordinary teach-back is enough. For a critical rule, Architect would also ask about a case not yet discussed, such as “The customer cancels twice at the same moment from two devices. What should each one see?”, and compare the answer with R3 before asking for approval.

After explicit approval of revision 2, Implementer submits production-B. Business Reviewer reports alignment, with a non-blocking question about future notifications. Developer excludes notifications with a revisit trigger and provisionally approves production-B for testing.

The Architect can present revision 2 as three rows. Only the last row introduced a new decision.

| Case | Requirement | Initial state | Action | Expected observation |
| --- | --- | --- | --- | --- |
| CANCEL-01 | R1 | Draft | Cancel | State becomes cancelled |
| CANCEL-02 | R2 | Sent | Cancel | Existing rejection |
| CANCEL-03 | R3 | Cancelled | Cancel again | Success with no additional effect |

The table is for discussion. Its labels do not require new test names, a fixture or a second copy of the cases in the [reference record](accepted.toml).

After authorization, Test Engineer finds that `cancel_draft` and `reject_sent` already cover R1 and R2. For R3, a faulty implementation could return success twice yet apply cancellation twice. The engineer adds a native `repeat_cancel` test checking both responses and observing one cancellation effect, then runs the required reservation check. No new runner or CI change is needed.

The existing report for production-B and delivery-B can say: “Reservation check passed. R1 `cancel_draft` and R2 `reject_sent` passed unchanged. R3 `repeat_cancel` observed two successes and one effect.” Developer reviews the diff and evidence, then explicitly accepts delivery-B.

If a test exposes a defect in production-B, Architect requests a technical repair without another business decision, and Implementer creates production-C under revision 2. Business Reviewer independently derives scenarios from revision 2, compares the change with B and prior review evidence, and concentrates on impacted cancellation behavior and regression risk. A small correction to a diagnostic-only message can justify a short review if business effects are unchanged; a change to the idempotency guard needs deeper review of retries and effects. A later behavior-preserving private-helper rename likewise permits a concise fresh review that substantiates unchanged behavior. Either way, the Reviewer submits fresh evidence for C, Developer disposes of current findings and provisionally approves C, and Test Engineer reruns mandatory checks before Developer reviews and explicitly accepts the new delivery. B's approval or passing evidence never authorizes C. If the expected outcome itself is unknown, return to Developer–Architect dialogue and version the contract.

Early test scenario planning is allowed from the approved contract. This change introduces business behavior, so it cannot use the trivial technical review waiver. If repeated repair attempts stop making progress, Architect asks the Developer directly how to proceed; no fixed retry count applies.

The accompanying TOML record keeps only the successful revision-2 cycle for a small executable illustration; its decision references and identities are fictional.

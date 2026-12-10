# Evaluating execution autonomy

This change is a hypothesis, not an established performance improvement. Compare the previous AGAD prompts with the outcome-governed, execution-autonomous prompts on identical tasks and harness versions.

- Select representative routine bug fixes, ambiguous feature work, cross-context architectural changes, and critical failure-path changes. Include tasks where no code change is needed, and repeated candidates with behavior-preserving edits versus material correctness repairs. Evaluate proportionate fresh review depth while keeping all candidate-specific gates and required checks identical.
- Match model, effort, repository snapshot, approved contract, permissions and available tools; run each variant multiple times. Counterbalance task order and use independent scoring.
- Record elapsed time, input/output tokens (including delegated agents and compactions), tool calls, worker launches, unnecessary human interruptions and rework. Report missing measurements rather than estimating them.
- Score approved outcome coverage, regressions, architectural drift, independent scenario-first review, correct approval and revision binding, and actual required-check evidence. Reject any run that bypasses a gate or changes unauthorized scope, even if faster.
- Compare medians and variation within each harness; do not aggregate unlike models into a claim about methodology. Preserve examples of failures and investigate trade-offs before declaring a winner.

No new checkpoint, agent role, model substitution or runtime state transition is introduced. Run the existing governance and integration checks alongside this comparison; static conformance does not establish agent behavior or performance.

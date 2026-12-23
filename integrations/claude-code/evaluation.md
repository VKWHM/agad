# Evaluating AGAD execution in Claude Code

Compare **A** (`297da71f56c9`), **B** (`04bc674b38`), and **C** (this Claude Code change). Record the exact C revision in your exercise notes. This is an offline operator tool, not a new gate or a Claude Code hook. It does not run agents, collect telemetry, authenticate approvals, or establish that behavior passed an independent review. The targets below are hypotheses; this repository contains no measured improvement claim.

## Exercise design

1. Run each variant repeatedly on the same task and starting project snapshot. Include routine fixes, ambiguous work, cross-context changes, critical failure paths, and a task that needs no change. Counterbalance order; keep harness/version, role models and effort, permissions, tools, approved outcomes, test requirements, and measurement method fixed. Change only the AGAD variant. Use the same `setup` identifier for equivalent conditions. If conditions differ (including an experimental compaction override or a different cache warm-up policy), use different setup IDs and do not pool the results.
2. Use one final AGAD record per attempt, including cancelled and unfinished attempts. Match independent attempts using `task` and a preassigned positive `repeat` number shared by variants. Keep real `observed` exercises separate from `synthetic` fixture data; fixtures exercise the evaluator, not agent performance. Label and retain failed, missing, and unmatched runs rather than replacing them with successful reruns.
3. Independently score each attempt against the approved outcome coverage, unchanged behavior, architecture and scope, independent scenario-first review, current approval/revision/candidate binding and evidence for mandatory checks. Score omissions and unauthorized changes even if the record replays. Observe accepted changes over the same follow-up period. Do not omit these observations just because there were no incidents: supply explicit zeros only when checked.

## Run a comparison

From this repository (Python 3.11+), point the evaluator at a TOML or legacy JSON manifest. Record paths are relative to the manifest; each record may be TOML or legacy JSON. The comparator emits JSON. The baseline `tools/evaluate_approvals.py RECORD.toml ...` risk-summary interface and its TOML/JSON formats are unchanged.

```sh
python3 -I integrations/claude-code/scripts/compare_runs.py /path/to/runs.toml
```

This **synthetic** two-variant manifest demonstrates the format, not an experiment. Put it at the repository root to use the example record path. Replace the entries with independently collected records and observations for actual comparisons; add `repeat = 2`, etc., in new entries for repeated trials. C can be compared to B without an A entry, but missing A pairs are shown.

```toml
[[runs]]
task = "cancel-draft"
repeat = 1
variant = "B"
setup = "example-controlled"
source = "synthetic"
record = "examples/accepted.toml"

[[runs]]
task = "cancel-draft"
repeat = 1
variant = "C"
setup = "example-controlled"
source = "synthetic"
record = "examples/accepted.toml"
```

Each entry may contain a flat `[runs.observations]` table (JSON: `observations` object inside the run). Omit fields that were not measured. For example, the following illustrates syntax for a deliberately scored **synthetic** accepted attempt; the zeros are not measurements:

```toml
[runs.observations]
task_outcome = "met"
gate_violations = 0
quality_regressions = 0
escaped_defects = 0
reverts = 0
risk_misclassifications = 0
```

| Observation | What to enter |
| --- | --- |
| `task_outcome` | `met`, `not_met`, or `no_change_needed`, as scored independently. Confirmed no-change work ends with a documented cancellation, not a fabricated accepted change. |
| `gate_violations`, `quality_regressions` | Independently scored counts per run. A skipped/out-of-order mandatory gate, unauthorized scope, or stale approval or candidate evidence is a gate violation even if the assembled record replays. Count quality regressions against approved intent and the starting behavior. |
| `escaped_defects`, `reverts`, `risk_misclassifications` | Post-acceptance incident counts, supplied only for accepted changes. Use a fixed follow-up window and scoring rule across variants. |
| `preventable_blockers`, `avoidable_repairs`, `human_interruptions` | Independently scored episode counts. Classify avoidability before seeing variant scores: for example, a blocker discoverable from already accessible evidence, or a repair caused by overlooking an approved rule or skipping an available check. Count actual distinct human-facing interruptions, including questions and rejected requests not present in records; distinguish legitimate approvals from unnecessary escalations in exercise notes. |
| `elapsed_ms`, `active_ms`, `wait_ms` | Whole-attempt wall-clock milliseconds. With consistent start/end rules, count time when any role is working once as active, including tool execution. Separate genuine pauses awaiting human or external input when nobody is working; don't sum concurrent worker intervals. If a measure is unavailable, omit it. Recorded approval wait is reported separately, with counts of timed decisions. |
| `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens` | Full root-plus-descendant totals from request-level evidence, including compaction, retries when separately billed, and resumed sessions. Keep categories separate and use consistent definitions; do not assume categories can be added without overlap. |
| `peak_worker_context_tokens`, `worker_launches`, `worker_resumptions` | Largest single delegated worker context observed anywhere in the tree, and counts of new delegated worker sessions versus resumptions, including grandchildren. Neither count includes the root invocation. Don't substitute total billed tokens for peak context. |
| `tool_calls`, `duplicate_commands` | Calls across the whole tree and repeated commands that add no new verification evidence. Count each unnecessary repeat after its first use; do not count reruns on changed candidates or required fresh checks as duplicates. |
| `cost_microunits` | Observed full run cost as a nonnegative integer in millionths of one unit. Declare a single `cost_unit = "..."` at the top of the manifest, for example `"USD"`, and include only comparable costs. Do not estimate unavailable costs. |

All counts and durations use nonnegative integers. Observations are opt-in operator aggregates: no log upload, provider API, credentials, or automatic instrumentation are needed.

For local Claude Code transcripts, `python3 -I integrations/claude-code/scripts/claude_usage.py SESSION.jsonl` can help collect token totals, peak worker context, launches, and tool calls. It also reads adjacent worker transcripts under `SESSION/subagents/agent-*.jsonl`. Check that the available transcripts cover the entire exercise and its delegated tree before entering totals in the manifest. When deriving full-tree usage and cost, deduplicate repeated log rows by request ID within its uniqueness namespace (e.g. account/provider if needed), retaining one authoritative final usage row per request. A repeated request ID across parent and child entries counts once; a genuine separate request with a distinct ID counts separately. If attribution or full-tree coverage is incomplete, omit the affected totals rather than reporting a partial sum as complete.

The extractor counts distinct observed worker IDs (falling back to transcript names), not attempted calls or resumptions. It omits worker metrics when no worker evidence is present. Peak context is the largest worker request's uncached input plus cache creation and cache reads. It rejects conflicting counters for the same request and mixed session IDs. It cannot determine whether files are missing or attribute a session spanning several changes; don't assign the same session totals to each change.

## Read the results

- `runs` show final replay state, record validation problems, risk, and source measures. Recorded metrics include candidates, repair requests, contract revisions and revision events, blocks and resumptions, human checkpoint decisions (not the same as interruptions), policy applications, timed approval decisions, failed or blocked checks/examples/reports, test corrections, and approved test gaps. `null` means unavailable, not zero. A record that fails validation is visible but cannot contribute paired statistics. Omit `record` to describe an attempt with no final record. A path that cannot be loaded is an input error, not a zero-valued run.
- `pairs` list A→B, A→C, and B→C comparisons by source/task/repeat. A missing variant, different setup, incompatible approved risk (or unknown risk), or an invalid/missing record excludes the pair from aggregates. For a valid run with no approval, the comparison uses its declared risk only if all recorded revisions agree; the report still shows that risk was not approved.
- `groups` aggregate non-excluded matches by source, setup, risk, and variant pair. Each metric shows the number of pairs with both values, each side's median/range, and the median/range of within-pair differences (variant minus baseline). Paired approval wait omits partial timings; inspect raw values and coverage counts. Cost and cache writes per accepted change divide total measured resources (including unsuccessful attempts) by accepted changes on each side, using only pairs with both observations. No accepted changes means no rate. Inspect coverage before interpreting any numbers.
- A faster run is not a win. Gate violations disqualify matched pairs; worsening observed post-acceptance incidents, candidate quality regressions, lost acceptance, or unmet/mismatched outcomes also make a comparison ineligible. Missing independent scores or relevant follow-up make it unscored. These results are descriptive: the report shows speed and resource differences even for ineligible groups so failures are visible. Review excluded runs separately for violations, regressions, and coverage bias. A matched group with `no_regression_observed` is not proof of unchanged quality or permission to waive any gate.

## Evaluation hypotheses

For C versus B, and separately relative to A where matched data exist, look for **75% fewer preventable blockers**, **30% fewer avoidable repairs**, **25% fewer cache writes per accepted change**, and **15% less active time**, with **zero governance or quality regressions**. Compare within like cohorts; inspect pair coverage, medians, variation, acceptance, and failures. A zero baseline cannot support a percentage reduction; unknown values cannot demonstrate a target. Keep counterexamples and trade-offs alongside any measured result. Repository checks remain necessary in addition to agent exercises.

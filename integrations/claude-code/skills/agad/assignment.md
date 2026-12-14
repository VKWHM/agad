# Assign and verify writer access

The approved contract and decision history establish authority. The assignment allocates part of that work to named writers. A grant cannot supply a missing decision. If any reference conflicts, stop affected work and tell Architect which IDs are affected, why it matters and the smallest remedy.

## Architect — prepare the assignment

1. Keep the immutable contract in the project’s `.omc/plans` or configured `AGAD_PLAN_DIR`. Keep one mutable `<change>.agad.json` in that same directory. Send each writer the absolute assignment path and unique assignment ID.
2. Record the approved digest, decision reference, revision and risk. For critical implementation, include the feasibility evidence in `planning`.
3. Give each writer explicit outcome IDs, exclusive literal workspace-relative files and trusted check argv arrays. Use `[]` for no checks. Keep planning records outside all grants. Limit Documentation Steward to authorized documentation.
4. For verification, replace the implementation grant with `test-engineer` and any disjoint `test-worker` partition requested by Test Engineer. Include top-level `candidate`, `review` and `test_authority` references. Implementer’s local checks cannot replace independent verification.

This example illustrates a critical implementation assignment. Replace all illustrative values with current evidence before use.

```json
{
  "change": "checkout",
  "revision": 2,
  "assignment": "build-1",
  "state": "active",
  "risk": "critical",
  "contract": ".omc/plans/checkout-r2.md",
  "sha256": "<approved digest>",
  "authority": "decision:17",
  "planning": "feasibility:r2",
  "grants": {
    "implementer": {
      "outcomes": [
        "R1"
      ],
      "files": [
        "src/cart.rs"
      ],
      "checks": [
        [
          "cargo",
          "check"
        ]
      ]
    }
  }
}
```

## Writers — check before acting or resuming

1. Use Read on the full absolute assignment path without offset or limit. Match the active assignment ID, revision, authority, outcomes, exclusions, files and checks against your brief and the original decisions.
2. For verification, confirm the unchanged candidate, independent review or eligible waiver and separate authorization to test. Reconcile partial edits and live jobs before continuing.
3. Use Edit or Write only on assigned files. Never edit through a shell. For investigation use native read tools. Where Bash is available, the only writer diagnostics are `pwd`, `/usr/bin/wc -l FILE` and `/usr/bin/diff -u FILE FILE` with plain relative workspace filenames.
4. Run assigned checks from the project root using the exact POSIX `shlex.join` rendering. For example, `["cargo", "check"]` permits `cargo check`. Adding flags, wrappers, pipes or redirections changes the command. Diagnostics grant no permission to execute project code.
5. Verify the assignment again at handoff. Reject stale results. Keep optional research within the caller’s phase and scope.

The hook pins the assignment and checks its fingerprint and contract digest on covered actions. Without hooks, check those references directly. Hooks cannot authenticate decisions, judge semantic scope or stop live processes.

## Architect — change or retire a grant

Set `state` to `hold` before revocation or repartition. Stop queued and running work. If a process cannot be stopped, involve the Developer and wait until it finishes. Reconcile partial changes against the current evidence.

Redistribute already authorized work without seeking approval again. Revise the contract if broader authority is needed. Replace the record at the same path with a new assignment ID. Every replacement invalidates all pins, even for unchanged partitions. Launch fresh writers and have each read the new record. Never revive a previous grant. Set completed assignments to `closed`.

## Architect — compare actual changes

Use trusted `scripts/agad_snapshot.py` from the project root on a stable, supported Git tree. Supply change, revision and repeated literal `--production`, `--test` and optional separate `--docs` paths. Keep the scope identical across comparisons.

| When | Evidence to compare |
| --- | --- |
| Before editing | Save `--capture-baseline` output. Preserve unrelated changes. |
| At submission | Pass the saved baseline on stdin with `--baseline -`. Investigate unexpected changes and retain the submitted candidate and delivery pair with the decision. |
| Before testing and at report | Use `--against CANDIDATE:DELIVERY` with the reviewed pair and `--checkpoint pre-test` or `--checkpoint report`. |
| Before acceptance | Use the tested pair with `--against CANDIDATE:DELIVERY --checkpoint pre-acceptance`. |

For mixed files or unsupported inputs, compare immutable diffs. Hashes cannot establish authorship or approval. With v2 records and a trusted checker, `scripts/agad_preflight.py` can check declared transitions and briefs. Otherwise inspect the references directly.

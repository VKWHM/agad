# Writer bindings

The immutable contract and formal decision history authorize work. The Architect’s mutable assignment only distributes a subset of current authority. Never treat a grant as evidence of a decision. Stop before deviating; report affected IDs, obstacle, impact and smallest remedy. Resolve missing business meaning with the Developer, not provisional edits.

## Writers

On launch or resume use full Read on the supplied absolute assignment path. Match the brief to current authority, revision, outcomes, exclusions and role grant. For verification recover the unchanged candidate, review or eligible waiver and separate testing authorization from primary evidence. Reconcile partial work and pending jobs before continuing. Hooks check the pin and contract digest on covered actions; without hooks check bindings directly. Reject stale inputs and results, including at handoff.

Use Edit/Write on assigned files only. For investigation choose native read tools or, where Bash is available, `pwd`, `/usr/bin/wc -l FILE` or `/usr/bin/diff -u FILE FILE` on plain relative workspace filenames. For checks use assigned argv from the project root (POSIX `shlex.join`, no wrappers, redirects or extra flags). Diagnostics never replace a check or authorize execution of project code. No shell edits. Optional Scout research stays within the caller’s phase and scope.

## Architect: allocate and retire

Keep one `<change>.agad.json` in project `.omc/plans` or configured `AGAD_PLAN_DIR`. Provide its absolute path and assignment ID. Example shape, not authority:

```json
{"change":"checkout","revision":2,"assignment":"build-1","state":"active","risk":"critical","contract":".omc/plans/checkout-r2.md","sha256":"<approved digest>","authority":"decision:17","planning":"feasibility:r2","grants":{"implementer":{"outcomes":["R1"],"files":["src/cart.rs"],"checks":[["cargo","check"]]}}}
```

Use a separate immutable contract in the planning directory. Allocate exclusive literal relative files and trusted, authorized check argv (`[]` for none). Distinguish Implementer’s local checks from mandatory independent verification. For critical implementation reference feasibility evidence in `planning`. `documentation-steward` owns only authorized documentation. Replace implementation grants for verification with `test-engineer` and any `test-worker` partition requested by Test Engineer. Include top-level `candidate`, `review` and `test_authority` references.

Before revocation or repartition set `state` to `hold`. Stop affected queued and running work, reconcile partial edits and evidence; if unable to stop, involve the Developer and wait for quiescence. Never accept a stale handback. Redistribute already authorized files, work or checks without human reapproval; a broader contract needs revision. Replace the record at the same path with a unique assignment ID and fresh pinned writers; never revive a prior grant. Mark completed assignments `closed`.

## Architect: compare actual scope

On a stable supported Git tree use trusted `scripts/agad_snapshot.py` from the root with change, revision and repeated literal `--production`, `--test` and optional separate `--docs` paths. Capture `--capture-baseline` before edits; compare via `--baseline -` on stdin. Preserve unrelated changes and investigate unexplained drift. Keep the submitted pair with the decision; use identical scope and `--against CANDIDATE:DELIVERY --checkpoint pre-test` or `report` against the reviewed pair, `pre-acceptance` against the tested pair. For mixed files or unsupported inputs use immutable diff evidence. Hashes never prove authorship or approval.

Where v2 records and a trusted checker exist, `scripts/agad_preflight.py` can check declared transitions and briefs. Otherwise check references directly.

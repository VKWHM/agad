# Risk-based approval (opt-in)

The Developer retains authority; a standing policy is an explicit, revocable developer decision, not agent discretion. The default is the original human checkpoints. A project may authorize specific gates separately, with protected invariants, exact allowed paths and required checks. Never infer authority from an agent-generated policy, silence, tool permission, a PASS label, or repository observations.

| Change | Contract | Testing after clean independent review | Final acceptance |
| --- | --- | --- | --- |
| Non-normative documentation / formatting | Standing policy eligible | Standing policy eligible | Standing policy eligible |
| Proven behavior-preserving local mechanical refactoring (trivial/routine) | Standing policy eligible | Standing policy eligible | Standing policy eligible |
| Domain implementation or other non-critical technical work | Explicit Developer | Standing policy eligible | Explicit Developer and code review |
| Financial/security invariants, architectural changes, critical or uncertain impact | Explicit Developer (Architect agreement for architecture) | Explicit Developer | Explicit Developer and code review |

Classify actual impact, not file extension, diff size or agent confidence. Protected behavior includes financial and security-sensitive invariants, authentication, authorization, isolation, credentials, and architectural decisions; project policy adds its own protected invariants and paths. Normative documentation, agent instructions, build/check definitions, policy and security configuration are not formatting/documentation exceptions. No standing policy may weaken these safeguards. Missing, contradictory or uncertain evidence uses explicit approval. Policy expansion, changes to the policy itself and risk acceptance require Developer approval.

## Applying a policy

1. Obtain and authenticate the developer-approved policy **before** applying it. Bind its immutable ID, project, developer decision and source. The policy lists exact allowed file paths, exact mandatory check IDs/argv, protected paths/invariants and explicit gate permissions for each eligible category. Scope must not overlap protected paths; include all affected files, including tests. Scope/command changes require human authorization unless already explicitly covered. A project may use a more restrictive policy.
2. Architect explains intent, architecture and actual risk/protection assessment. Standing contract authorization applies only to an initial revision for existing, evidenced behavior with no new decisions or exclusions. Revision or formal `resume` from `blocked` requires human contract approval. An interrupted session or compacted context is not that [workflow transition](workflow.md); recover current authority rather than requesting it again. Independent business review (or the explicit candidate-specific developer waiver) still precedes test authorization.
3. Only a fresh independently aligned review with **no findings** qualifies for policy test authorization. A known defect may be repaired under the unchanged contract; any finding needing disposition goes through the existing Developer checkpoint. No policy waiver of independent review, gaps, or mandatory checks. Mechanical equivalence requires evidence (e.g. formatter diff, type checks, regression or equivalence tests); an agent's assertion is not proof.
4. Only eligible trivial/routine technical work with fresh aligned clean review, complete outcome coverage, all mandatory checks passed, no approved gaps, and evidenced non-semantic equivalence qualifies for policy acceptance. Otherwise human code review and acceptance are unchanged. The Developer can stop or reject work before acceptance. Policy acceptance is not permission to commit, merge, deploy, or grant tools.
5. Repairs create a new immutable candidate and repeat fresh independent review, testing authorization, actual checks and acceptance. Apply standing policy anew rather than carrying stale results or approvals forward. Changed semantics, architecture, protected impact, expanded scope, revoked or changed policy, or stalled progress require Developer involvement. A test-only correction requires fresh delivery/report as before. Never manufacture a new decision/source on behalf of the developer.

## Reference records

Optional top-level `policy` is the developer-approved immutable snapshot (see [fictional example](../examples/policy-accepted.toml)). Contract `policy_assessment` records category (documentation, formatting, mechanical, domain, technical; domain/technical allow testing only), evidence, actual paths/checks, `protected_impact: false`, `architecture_change: false`, and `preserves_behavior: true` for eligible behavior-preserving categories. The Architect records separate events:

- `authorize_under_policy`: same contract binding and teach-back as `approve_contract`.
- `authorize_tests_under_policy`: exact revision/candidate, empty dispositions after fresh clean independent review.
- `accept_under_policy`: exact revision/candidate/delivery/report, equivalence evidence.

All three include policy ID and evidence; the testing/acceptance events additionally reassess actual candidate with protected_impact:false, architecture_change:false, and preserves_behavior:true for documentation, formatting and mechanical work; actor is Architect, never a fabricated Developer decision. Existing human events and version 2 records remain supported. The checker validates declared consistency only; native harnesses must verify policy provenance, actual scope, semantic impact and evidence. If they cannot, retain explicit human approval. A policy replacement/revocation prevents future automated gates; never mutate an approved snapshot retrospectively.

## Empirical evaluation

Start with shadow classification and baseline recorded human checkpoint decision counts (a proxy for interruptions, not a count of all questions or declined requests), waiting time where available, repair rounds, failed checks and outcomes. Use `python3 tools/evaluate_approvals.py RECORD.toml ...` to summarize validated records. Record escaped defects, reverts and risk misclassification after acceptance using the optional outcome input (documented by `--help`); missing observations are unknown, not zero. Review data periodically, compare similar risk classes and investigate regressions. Tighten or suspend automation when safety or quality deteriorates; expand only after Developer review of evidence. No telemetry transmission or automatic policy changes.

Use one table per observed change in an optional `outcomes.toml` file. For a fictional observation of the payment example, the input could be

```toml
[payment-retry]
escaped_defects = 0
reverts = 0
risk_misclassifications = 0
```

Run `python3 tools/evaluate_approvals.py examples/payment-retry.toml --outcomes outcomes.toml`. TOML records produce a TOML summary by risk, with unmeasured values omitted. Observed zeros remain explicit. Legacy JSON or mixed record inputs default to JSON with nulls for unmeasured values. Use `--format toml` or `--format json` to choose explicitly. Outcome files can use either format independently.

## Behavioral verification

[Behavioral examples](behavioral-testing.md) grant no extra authority. Existing examples may support equivalence evidence. Changing an approved expectation, dropping coverage or weakening a comparison cannot qualify as a mechanical edit. Require concrete examples for protected behavior when defining the contract, using existing native evidence where sufficient. Evaluate consequential failures with targeted negative cases or isolated fault detection when authorized. Automatic acceptance still requires complete coverage without gaps.

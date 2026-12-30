# Handoff contracts

Exploratory requests, advisory discussions, and auxiliary research can use any concise format with only the context needed for the task (including applicable read scope, relevant evidence and uncertainty). They need no formal record envelope and may occur before a contract exists. They grant no authority or workflow transition. Record observations and their provenance when they become evidence for a governed decision.

Formal handoffs that communicate authorization for scoped work or submit governed artifacts retain the existing record obligations: `change_id`, contract ID/revision, sender role, recipient role, immutable artifact references, in-scope outcome IDs, evidence sources, unresolved questions, stop conditions and expected return, as applicable to the stage. Approval and checkpoint records remain exact, attributable and durable; an advisory message or summary cannot substitute for them. Agents may reference authoritative artifacts instead of repeating their contents; the receiver must recover exact bindings and decisions before acting. Use the harness's actual record interface; no additional presentation format is required.

| Handoff | Payload | Receiver must verify |
| --- | --- | --- |
| Architect → Scout | Question, repository snapshot, allowed read scope, desired evidence | Exploration is needed and read-only |
| Scout → Architect | Facts with path/version, existing behavior, uncertainties; for external facts the source, version and exact quote | Observations are not approved semantics; the quote appears at the source and states the claim |
| Architect → Implementer | Developer-approved contract, architecture and allowed paths, exclusions, delegated choices | Approval is current; outcomes are implementable; unknowns do not affect scope |
| Implementer → Architect → Business Reviewer | Candidate ID, outcome mapping, changed paths, checks and deviations | Same contract/candidate; inspect business alignment independently |
| Business Reviewer → Architect ↔ Developer | Findings, alignment status aligned/misaligned/uncertain; evidence, impact, questions | Each finding is a violation, new scenario, ambiguity, or risk; speculation is labeled |
| Architect → Test Engineer | Provisional developer or eligible policy authorization, finding dispositions, exact candidate, approved outcomes/invariants | Approval follows business review and covers current candidate |
| Architect → Documentation Steward | Approved intent/revision, implementation diff or draft, relevant existing docs, authorized Markdown and prefreeze Rustdoc paths | No provisional approval required; current source edits are coordinated before candidate freeze; no test or new business semantics |
| Documentation Steward → Architect → Developer | Changed documentation paths or no-change report; evidence, stale/duplicate statements, unresolved gaps | Changes stay within approved paths; no test or production candidate changed |
| Test Engineer → Architect → Developer | Delivery reference, covered/missing outcome IDs, actual commands/results, defects, gaps and risks | Required checks passed; gaps are explicit; code diff is available for human review |

Business Reviewer first derives scenarios independently from approved requirements and invariants, then inspects the candidate. For a subsequent candidate, prior review and its exact candidate reference/diff may be supporting evidence; proportionate re-examination of affected business behavior, invariants and regression paths is sufficient if behavior outside that impact is substantiated as unchanged. Missing or uncertain evidence requires wider review. Each candidate still requires a fresh review report (or its own explicit trivial-change waiver), current finding dispositions and fresh gate authorization; historical evidence alone cannot advance a gate. Reports include alignment, classification and impact; an IDs-only findings list is insufficient in the reference format.

Each business finding includes an ID, classification, scenario, relevant requirement (or explicitly none), evidence, business impact, recommended question, and disposition. Dispositions are developer decision references: resolved under current contract, contract revision required, excluded with reason/revisit trigger, or accepted risk. Accepted risk cannot silently negate a mandatory approved outcome; change that contract first.

Test reports distinguish failing implementation, invalid test, infrastructure blockage, and unresolved expected behavior. Unknown expected behavior returns to dialogue. A report of PASS with missing required checks is invalid. A bounded, developer-approved test gap must record reason, impact and revisit trigger before acceptance.

For human acceptance, the Architect must present the actual code diff, rationale, tests executed, architectural deviations, and remaining uncertainties for developer review. Feedback returns through intent reconciliation before implementation changes.

See [templates](../templates/) for compact prose records. The TOML example demonstrates machine-checkable references, not a required storage format.

For policy gates, carry the immutable developer policy/source, exact scope and check commands, risk/equivalence evidence and current bindings; no human decision may be fabricated. See [risk policy](risk-policy.md).

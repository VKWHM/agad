# Recorded decisions

This is a record of decisions already given and technical representation conventions. It is not a pending approval queue. Material questions must be asked directly in the active developer–Architect conversation before dependent work proceeds.

## Developer direction

- AGAD means Architecture-Governed Agentic Development.
- Developer retains business authority, architectural approval, code review and final acceptance.
- Architect is the interactive coordinator; no independent Orchestrator or AI code reviewer.
- Business Reviewer discovers business scenarios after implementation and returns findings through Architect to Developer.
- Test writing/execution follows business review and provisional developer approval; final acceptance follows tests and human code review.
- This repository covers abstraction only. Harness implementations are deferred.

## Direct decisions in the follow-up audit, 2026-10-15

Asked: whether to preserve strict ordering or allow earlier planning and a trivial review waiver.

Developer answered: **Allow early planning and a developer-approved review waiver for trivial changes.** Planning does not authorize test writing/execution. Each waiver is an explicit developer decision for the exact candidate, with its trivial-risk rationale; new candidates require fresh review or waiver.

Asked: how to handle repeated unsuccessful repairs.

Developer answered: **Do not set a numeric budget; escalate when progress stalls or uncertainty appears.** The earlier assistant-proposed two-cycle default is removed. No agent may continue a stalled loop by silently broadening scope.

## Direct decisions in the harness audit, 2026-12-10

- Developer answered: **“Yes, simplify exploratory handoffs; preserve formal records.”** Read-only research and advisory exchanges need only task-relevant context. Exact records, permissions and checkpoints remain unchanged; informal communications cannot authorize governed work.
- Developer answered: **“Keep all existing gates; make repeated review depth proportional to the change.”** Every replacement production candidate still requires fresh independent business review (or an existing-policy, candidate-specific Developer waiver), finding dispositions, provisional approval, mandatory verification and final acceptance. Prior review evidence can inform the new review's depth, never replace the new review or carry approval forward. No change to event schema or transition rules.

## Representation conventions

Specification 0.1.0 is a draft, not a claim of developer final acceptance. Integer immutable contract revisions and distinct production-candidate/delivery references make approval freshness explicit. The reference record schema is versioned independently. Python is a standard-library reference validator, not a required core implementation language. These are reversible representation choices, not additional business policy.

TOML is the canonical authoring format for AGAD reference records. The schema stays at version 2. Preserve legacy JSON input, normalized digest encoding and tool-specific manifest formats. Native project tests and Markdown dialogue remain available.

### OMP communication and inspection, 2026-10-15

Asked: whether Markdown should replace agent handoffs only or also authoritative worker reports.

Developer selected **Markdown handoffs; validated records**: concise Markdown for briefs and advisory exchanges; retain machine-validated workflow reports, exact IDs and human approvals. The working Test Engineer's prompts, report contract and approved-check execution remain unchanged. This is an integration representation choice, not a change to core governance.

Developer requested the main Architect conversation on the left and a smaller, question-scoped Decision Partner conversation on the right, without adding consultation to Architect's model context. After the native extension layout limitation was identified, the developer explicitly allowed a **tmux pane**. Research remains read-only, with Scout delegation; consultation does not answer or approve the pending question.

Developer requested that consultation context Markdown briefs be generated cost-efficiently: strictly lazily upon the developer explicitly deciding to chat about a question, rather than proactively for every asked question. The generated brief is ephemeral and removed when the pane closes. When the developer wants to continue the task and answer the question, typing `/return` closes the pane and returns focus to the unchanged pending question on the left, allowing the developer to submit their explicit answer and resume the governed workflow.

Developer also requested durable inspection of spawned workers: history, recorded reasoning, costs, file reads and changes. Provider-recorded reasoning and usage may be retained; unavailable reasoning or prices must not be invented. Persistence is not approval authentication or proof that recorded model claims are correct.

## Deferred scope

Harness concerns remain outside the core. The developer subsequently requested a first modular OMP plugin inside `integrations/oh-my-pi`, with strict role mapping and native option/free-text questions. For its separate Decision Partner, the developer directly chose **Sol Medium, read-only, able to spawn/contact research Scouts**. This auxiliary advisor cannot approve work or change the six-role core model. The adapter implements those technical concerns separately; it is not a core dependency. The private repository has no distribution license selected; licensing is not a dependency of this private abstraction work. Ask the owner directly if publication or distribution is proposed.

## Decision record in pull requests (30 December 2026)

Context: in a downstream project, a scope decision recorded only in ignored planning files and an issue comment was missed four days later, and a new session recommended the opposite.

Asked: whether to keep a decision register that Architect reads before its first question. Architect proposed a committed file.

Developer answered: **“let's start with 2., make the recorded disicion posted in the PR desc.”** Lasting decisions are published in the pull request description instead of a committed file.

The entry format, the recall step and keeping the section current while the pull request is open are the Architect's implementation of that answer. See [decision record](decision-record.md). No approval gate, event or record schema changes.

## External claim evidence (30 December 2026)

Context: in a downstream project a payment-provider finding was reported as confirmed from a search summary that misdescribed the provider's documentation, and an approved contract required a request parameter that the pinned API version rejects.

Architect proposed a claims table with evidence levels, a rule that an inferred claim cannot support a critical rule, and a recheck by an agent that has not seen the draft. Developer answered: **“fix the 1.”**

Treating such an outcome as `unknown` applies the existing G04 block and keeps the Developer's right to exclude it. No event, record schema or checker change. See [external claims](external-claims.md).

## Two-way understanding and coordination overhead (30 December 2026)

Context: in a review of downstream sessions, the Developer often had to ask what a question meant, contract approvals typically followed within minutes, and teach-back ran only from Architect to Developer. The same review found repeated notices from named workers, one worker continued through ten context compactions, and a worker launched on the wrong model because of a personal routing rule.

Architect proposed, for critical rules only, asking the Developer what should happen in a new case before showing its recommendation, with a mismatch reopening the rule. It also proposed ignoring duplicate notices, starting a fresh worker for each milestone and stating that AGAD's model settings take precedence. Developer answered: **“could you fix 5. and 7.”**

Skipping the check for equivalent cases already answered, and one case per outcome, are the Architect's implementation. Coordination rules stay in the integration. No event, record schema or checker change.

## Risk-based authority (10 December 2026)

Developer explicitly approved standing authorization for non-semantic documentation/formatting; verified local mechanical refactoring under standing policy; conditional test authorization for non-critical candidates meeting review requirements; bounded repair/revalidation without repeated human interruption; automatic acceptance for eligible trivial/low-risk work; project-specific protection/automation boundaries; and empirical evaluation. All unselected restrictions remain. Conservative defaults and independently opted-in gates implement these decisions; see [risk policy](risk-policy.md). No agent-approved waiver, gap, business change, protected invariant, architecture change, merge or deployment authority is introduced.

## Behavioral verification (12 December 2026)

Adopt optional, source-linked examples within the current contract and verification gates. Keep project-native tests, independent scenario discovery and risk-proportionate evidence. Preserve version 2 compatibility and existing approval boundaries. [Issue #13](https://github.com/VKWHM/agad/issues/13) describes the rationale and scope.

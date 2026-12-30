# AGAD — Architecture-Governed Agentic Development

**Guide AI coding agents from the first design decision through the final code review.**

AGAD is a developer-led way to build software with AI coding agents. It separates understanding a problem, designing a solution, implementing it, reviewing business behavior and verifying results.

You do not need to know or document every requirement before starting. AGAD helps you discover what needs to be decided, make those decisions together with an Architect agent, and guide implementation as your understanding evolves. You retain authority over business behavior and architecture.

[Why AGAD?](#1-what-problem-does-agad-solve) · [Evidence](#2-why-guide-coding-agents) · [How it works](#3-how-does-agad-work) · [Get started](#5-how-do-i-use-agad) · [Contributing](#contributing)

> **Status:** 0.1.0 draft specification. The core is independent of coding tools, models and providers. Integrations are available with different levels of runtime enforcement.

## 1. What problem does AGAD solve?

A coding agent can produce working code from a short prompt. But working code is not necessarily the right code.

Imagine asking an agent to implement order cancellation. Can a shipped order be cancelled? Should a captured payment be refunded? What happens when the same request arrives twice? Unless these decisions are already established, the agent cannot know the answers. Yet it can implement plausible answers and write passing tests for them.

The problem becomes harder as a codebase grows:

- **Business meaning drifts.** Agents turn ambiguous requests into behavior without consulting the developer.
- **Architecture drifts.** A locally reasonable implementation introduces a competing pattern or abstraction.
- **Verification becomes circular.** Tests written around the implementation can confirm the agent's assumptions rather than the intended behavior.
- **Review becomes expensive.** The developer discovers consequential decisions only after reading a large diff.

Prewritten instructions and skills help when the right guidance is already known. But new features often involve decisions that have not been made yet, and important questions may only become apparent during implementation or review.

AGAD addresses these problems before, during and after implementation. It is intended for developers who want to delegate execution while retaining control over business behavior and architecture, especially in long-lived or business-critical systems.

## 2. Why guide coding agents?

There is practical evidence that guidance changes the quality of generated code.

In a [November 2026 case study published by Chrome for Developers](https://developer.chrome.com/blog/mwg-with-internal-component), note inc. compared two coding agents across six real UI tasks and 180 runs. The evaluation measured adherence to modern web standards using 19 automated browser checks.

| Coding agent | No guidance | Guidance available | Explicit guidance |
| --- | ---: | ---: | ---: |
| A | 60.8% | 76.5% | **94.0%** |
| B | 75.8% | 86.2% | **90.0%** |

The study also exposed a problem: generic guidance could lead agents to replace established internal UI components. The team introduced a priority order in its repository instructions to preserve existing components while adopting modern standards where appropriate.

### From predefined guidance to continuous guidance

The study demonstrates the value of giving agents guidance that already exists. But what if the guidance itself has yet to be developed?

Not every business rule, architectural decision or exceptional scenario can be anticipated and documented upfront. This is especially true when developing new functionality or evolving an existing system.

AGAD takes a different approach: **guidance is an ongoing part of development, not just an input prepared beforehand.**

| Predefined guidance | AGAD's continuous guidance |
| --- | --- |
| Supplies existing rules and engineering knowledge | Also helps discover the rules that are missing |
| Assumes relevant decisions have already been defined | Brings unresolved decisions to the developer as they arise |
| Guides the agent using prepared instructions | Evolves task-specific guidance through dialogue and evidence |

The two approaches complement each other. AGAD uses existing instructions, skills and architectural conventions wherever applicable, while maintaining a real-time feedback loop between the developer and the agents for decisions that cannot be predefined.

The study evaluated Modern Web Guidance, **not AGAD**. It motivates the value of guidance; it does not establish the effectiveness of AGAD's continuous-guidance approach.

## 3. How does AGAD work?

Instead of asking one agent to take a feature from prompt to completion, AGAD assigns distinct responsibilities and makes consequential decisions explicit.

| Responsibility | Who owns it? |
| --- | --- |
| Decide business behavior, approve architecture, review code and accept changes | **Developer (human)** |
| Clarify intent, propose a design and coordinate the work | Architect |
| Investigate existing code and architectural precedents | Scout (optional) |
| Implement approved outcomes, run local checks and inspect the complete change | Implementer |
| Independently explore business scenarios and identify inconsistencies | Business Reviewer |
| Plan scenarios and independently verify approved outcomes | Test Engineer |
| Keep authorized documentation aligned with the implementation | Documentation Steward |

The **Living Domain Contract** records the intended behavior, rationale, vocabulary, architecture, invariants and scope of a change. It distinguishes your decisions, existing behavior supported by evidence, choices you delegated and questions that remain open. Each approved revision is immutable.

The Architect investigates what the repository can answer and brings consequential choices to you. It explains the trade-offs using a concrete example and shows how your answer would apply if one detail changed. You can correct a misunderstanding before it becomes an implementation rule.

### The default workflow

```mermaid
flowchart TD
  D["Developer and Architect clarify intent"] --> C["Developer approves a contract revision"]
  C --> I["Implementer builds, checks and inspects the change"]
  C -.-> P["Optional read-only test planning"]
  I --> B["Business review or eligible developer waiver"]
  B --> A["Architect presents results and resolves findings with developer"]
  A -->|Meaning changes| D
  A -->|Provisional approval| T["Test Engineer verifies the candidate"]
  P -.->|Scenario evidence| T
  T -->|Production defect| I
  T -->|Test correction| T
  T -->|Unknown behavior| D
  T -->|Passing evidence| R["Developer reviews the diff and results"]
  R -->|Changes requested| D
  R -->|Final acceptance| F["Accepted"]
```

The three human checkpoints authorize different work.

1. **Contract approval** allows implementation and read-only test planning for the approved revision.
2. **Provisional approval** allows the Test Engineer to write and run tests for the exact production candidate. The Business Reviewer first derives scenarios from the contract, then inspects the candidate. Only the developer can waive that review for a specific trivial technical change with no business or architectural impact.
3. **Final acceptance** follows human review of the tested delivery, including its actual code diff, check results, deviations and remaining risks.

An optional [standing policy](docs/risk-policy.md) can authorize eligible checkpoints individually. Policy authorization for testing requires an independent, aligned review with zero findings. A waiver still requires human provisional approval.

### What happens when something changes?

| Situation | How work continues |
| --- | --- |
| Production code violates an approved rule | Repair under the same revision. The replacement candidate needs fresh review or an eligible waiver, test authorization, mandatory checks and acceptance. |
| A test is wrong and production is unchanged | Correct the test under the existing authorization and report fresh evidence for the updated delivery. |
| Intended behavior, architecture or scope changes | Return to the developer, revise the affected parts of the contract and obtain approval before dependent work continues. |
| A session is interrupted | Recover the decisions, current files, outstanding work and evidence. Reuse valid approvals and results. A formal block has its own [resume procedure](docs/workflow.md). |

Agents choose how to investigate, plan and debug within the approved scope. A research question can be brief. A [formal handoff](docs/handoffs.md) must identify the applicable decisions, scope and exact artifacts. Documentation can proceed alongside review once implementation exists. See the [role contracts](docs/roles.md) for details.

## 4. What does a real change look like?

Suppose you want to add cancellation of draft reservations.

1. The Architect examines the existing lifecycle and clarifies that sent reservations must retain their current behavior. You approve the contract.
2. The Implementer adds draft cancellation within the agreed scope.
3. The Business Reviewer finds an unanswered question. The Architect asks, “The cancellation succeeded, but the customer lost their connection before seeing the response. When they try again, should they see success or an error?”
4. You decide that repeated cancellation should succeed without additional effects. The Architect revises the contract, you approve it, and the implementation and review are updated.
5. You provisionally approve the new candidate. The Test Engineer reuses the draft and sent reservation tests and adds one for repeated cancellation (R3). The results show that both requests succeed but cancellation takes effect only once.
6. You review the actual diff and test results, then accept the change or request revisions.

The business decision is yours. The agents help discover the question, implement your answer and produce evidence that it works.

**Do I need to rewrite my tests?** No. If a test already checks both the response and the effect, run it after authorization and cite the result. [Behavioral examples](docs/behavioral-testing.md) don't require a new test format or runner.

[Read the complete worked example →](examples/reservation.md)

## 5. How do I use AGAD?

### With your coding agent

Clone this repository, choose your coding environment and follow its setup guide:

```sh
git clone https://github.com/VKWHM/agad.git
cd agad
```

| Integration | Approach |
| --- | --- |
| [Codex](integrations/codex/README.md) | Start with `$agad`. The installer provides named agents, skills and core references. |
| [Claude Code](integrations/claude-code/README.md) | Start with the Architect and use `/agad` for coordination. Plugin and standalone installations are available. |
| [Antigravity CLI](integrations/antigravity/README.md) | Start with `agad-architect`. Named agents use `agad-agy` skills and natural-language handoffs. |
| [Oh My Pi](integrations/oh-my-pi/README.md) | Experimental plugin with machine-checked workflow transitions and scoped delegation |

Start your Architect session with one small feature, for example:

> Help me implement reservation cancellation. First inspect our existing lifecycle and architectural conventions. Let's agree on the business behavior and scope before changing code.

Discuss the proposal, correct misunderstandings and approve the contract when it reflects your intent. Follow the human checkpoints through implementation, review, testing and acceptance.

### Working in Claude Code

The [Claude Code setup guide](integrations/claude-code/README.md#installation) covers both installation modes and command names. The Architect coordinates the full workflow. You can also enter at a specific phase under the same authorization rules.

| Command | When to use it |
| --- | --- |
| [`/agad`](integrations/claude-code/skills/agad/SKILL.md) | Start a change, resume interrupted work or route a repair. |
| [`/agad-contract`](integrations/claude-code/skills/agad-contract/SKILL.md) | Compare options, clarify consequences and agree on a revision. |
| [`/agad-implement`](integrations/claude-code/skills/agad-implement/SKILL.md) | Build or repair approved production behavior and inspect the resulting diff. |
| [`/agad-review`](integrations/claude-code/skills/agad-review/SKILL.md) | Request independent business review of a specific candidate. |
| [`/agad-test`](integrations/claude-code/skills/agad-test/SKILL.md) | Assess feasibility early or verify an authorized candidate. |

For a small edit, the Implementer can go straight to the relevant code. For a change spanning components, it first checks the assumption most likely to force rework. Scout can locate callers and fixtures across packages. The Implementer checks the critical paths directly, runs appropriate local checks and reports what remains unverified.

The read-only Test Planner can identify missing fixtures or observations before implementation. After test authorization, the Test Engineer can delegate bounded tasks to a Test Worker and remains responsible for the verification verdict.

### With another coding tool, or manually

AGAD's core does not require a particular harness. You can use the specification and templates with any coding agent, including separate manual sessions.

1. Read the [principles](docs/principles.md) and [role boundaries](docs/roles.md).
2. Copy the [Living Domain Contract template](templates/living-domain-contract.md) for one change.
3. Follow the [workflow](docs/workflow.md), exchange [handoff records](docs/handoffs.md) and record decisions using the [approval template](templates/approval.md).
4. Validate records against the [governance rules](docs/governance.md).

### What is actually enforced?

Enforcement varies by integration. In Claude Code, native permissions and sandbox settings control tool access. Agents communicate scope through the Architect’s brief and use ordinary read-only diagnostics. AGAD no longer intercepts each tool call or requires a separate assignment file. The Implementer and Architect compare actual changes with the approved scope, so an out-of-scope edit may only be detected after it happens. Oh My Pi provides additional runtime checks.

The reference validator checks record structure, declared authority, ordering and evidence freshness. It cannot authenticate the developer, inspect the production diff or prove business correctness.

AGAD uses TOML for human-authored reference records. Your tests keep their usual format. Existing version 2 JSON records still work. The [reservation record](examples/accepted.toml) shows how to report test results by requirement. The [payment retry pilot](examples/payment-retry.toml) shows how to opt into checking each reported result against an approved case.

Run the reference example with Python 3.11+ (standard library only):

```sh
python3 tools/validate.py examples/accepted.toml
```

Python is used for reference validation, not a requirement for software built with AGAD.

## Contributing

AGAD is open to contributions from developers who want to improve how humans and AI coding agents work together. There are two ways to contribute:

### Extend AGAD to other coding harnesses — open a pull request

Use a coding tool that AGAD does not support yet? You are welcome to contribute an integration directly through a [pull request](https://github.com/VKWHM/agad/pulls), without opening an issue first.

- Keep harness-specific instructions, model preferences, APIs and execution mechanics under `integrations/<harness>/`.
- Preserve the core methodology, role boundaries and developer authority, including bounded standing policy.
- Document setup, usage, supported capabilities, enforcement limitations and relevant verification.

### Improve the methodology — open an issue first

Have an idea for improving AGAD itself? Start with an [issue](https://github.com/VKWHM/agad/issues/new) rather than a pull request. Explain the problem you encountered, your proposed improvement and its trade-offs. Concrete examples and experience from real projects are especially welcome.

Methodology changes should be discussed and agreed upon before implementation because they affect every integration. If an integration requires a change to the core methodology, discuss that change in an issue first.

You do not need to have a complete solution to start a discussion. Questions, counterexamples and reports of where the workflow breaks down are valuable contributions too.

## Further reading

- [Governance rules](docs/governance.md) and [source invariant audit](docs/invariants.md)
- [Domain-driven design grounding](docs/ddd-grounding.md) and [recorded decisions](docs/decisions.md)
- [External claims](docs/external-claims.md): evidence levels for facts about providers, libraries and platforms
- [Decision record](docs/decision-record.md): how decisions carry over between changes through pull requests
- [Machine-readable worked example](examples/accepted.toml)
- [Risk-based approval and evaluation](docs/risk-policy.md)
- [Execution autonomy evaluation plan](docs/execution-autonomy-evaluation.md)
- [Comparing Claude Code runs](integrations/claude-code/evaluation.md) by time, token use, coverage and defects

The core specifies responsibilities, workflow, contracts, escalation and governance. Tool-specific prompts, APIs, models and delegation mechanics belong in the integration directories.

# AGAD — Architecture-Governed Agentic Development

**Guide AI coding agents as you develop, not only before you develop.**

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
| Implement the approved change | Implementer |
| Independently explore business scenarios and identify inconsistencies | Business Reviewer |
| Verify approved outcomes with tests | Test Engineer |
| Keep authorized documentation aligned with the implementation | Documentation Steward |

The central artifact is the **Living Domain Contract**: a compact, versioned description of what a change should do, why, the vocabulary it uses, its invariants and architecture, and the boundaries of authorized work. It distinguishes developer-confirmed requirements, verified existing behavior, explicitly delegated decisions and unresolved questions.

The contract evolves through feedback rather than trying to specify everything in advance. The Architect keeps the guidance current: when a material question emerges during implementation, review or testing, it returns to the developer through dialogue. The resulting decision is recorded in the contract, approved when it changes the agreed scope or meaning, and passed to the relevant agents before dependent work continues. Routine technical choices remain delegated within approved boundaries.

This is how AGAD provides continuous guidance without requiring the developer to supervise every line of code.

```mermaid
flowchart TD
  D["Developer ↔ Architect: clarify intent"] --> C["Developer approves contract"]
  C --> I["Implementer: production code"]
  I --> B["Business review or explicit trivial-change waiver"]
  B --> A["Developer ↔ Architect: resolve findings"]
  A -->|Meaning changes| D
  A -->|Provisional approval| T["Test Engineer: verify outcomes"]
  T -->|Technical defect| I
  T -->|Unknown business behavior| D
  T --> R["Developer: code review"]
  R -->|Changes requested| D
  R -->|Final acceptance| F["Accepted"]
```

By default there are three distinct human checkpoints:

1. **Contract approval** — authorization to implement the agreed change.
2. **Provisional approval** — authorization to test writing and execution on the specific production candidate after business review or an explicit waiver.
3. **Final acceptance** — the developer accepts the exact tested delivery after reviewing the code and evidence.

Test scenario planning can start earlier, from the approved contract. Documentation can be maintained once implementation exists, without introducing another approval gate. A changed production candidate requires fresh review (or an eligible explicit candidate-specific waiver), provisional approval, mandatory verification and final acceptance. Repeated review depth is proportionate to the actual change; prior review evidence can inform, but not replace, the fresh review. A change in intended behavior also requires a revised contract.

**Governance is not a debugging script.** Agents choose how to investigate, plan, use tools and manage context within approved boundaries. Only decisions that affect approved meaning, architecture, scope or acceptance return to the developer; independent review and verification remain mandatory; only eligible standing policy replaces individual human checkpoints. See the [execution-autonomy evaluation plan](docs/execution-autonomy-evaluation.md).

Exploratory research and advisory exchanges need only task-relevant context; formal handoffs and approval records retain exact bindings and evidence. The roles are responsibilities, not a requirement to run many agents simultaneously. Keep work small, reuse existing architecture and make review depth proportionate to risk. See the [workflow](docs/workflow.md) and [role contracts](docs/roles.md) for precise rules.

## 4. What does a real change look like?

Suppose you want to add cancellation of draft reservations.

1. The Architect examines the existing lifecycle and clarifies that sent reservations must retain their current behavior. You approve the contract.
2. The Implementer adds draft cancellation within the agreed scope.
3. The Business Reviewer discovers an unanswered scenario: what if a reservation is already cancelled?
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
| [Codex](integrations/codex/README.md) | Native plugin, skills and role agents; instruction-guided workflow with sandbox support |
| [Claude Code](integrations/claude-code/README.md) | Native plugin, skills, commands and role-specific tool restrictions |
| [Antigravity CLI](integrations/antigravity/README.md) | Markdown custom agents and natural-language handoffs |
| [Oh My Pi](integrations/oh-my-pi/README.md) | Experimental plugin with machine-checked workflow transitions and scoped delegation |

Start your Architect session with one small feature, for example:

> Help me implement reservation cancellation. First inspect our existing lifecycle and architectural conventions. Let's agree on the business behavior and scope before changing code.

Discuss the proposal, correct misunderstandings and approve the contract when it reflects your intent. Follow the human checkpoints through implementation, review, testing and acceptance.

### With another coding tool, or manually

AGAD's core does not require a particular harness. You can use the specification and templates with any coding agent, including separate manual sessions.

1. Read the [principles](docs/principles.md) and [role boundaries](docs/roles.md).
2. Copy the [Living Domain Contract template](templates/living-domain-contract.md) for one change.
3. Follow the [workflow](docs/workflow.md), exchange [handoff records](docs/handoffs.md) and record decisions using the [approval template](templates/approval.md).
4. Validate records against the [governance rules](docs/governance.md).

### What is actually enforced?

AGAD defines governance obligations; it does not universally enforce them. Instruction-guided integrations depend on agents following instructions and the developer maintaining the gates. Oh My Pi provides additional runtime checks.

The reference validator checks record structure, declared authority, ordering and evidence freshness. It cannot authenticate the developer, inspect the production diff or prove business correctness.

AGAD uses TOML for human-authored reference records. Your tests keep their usual format. Existing version 2 JSON records still work. The [reservation record](examples/accepted.toml) shows how to report test results by requirement. The [payment retry pilot](examples/payment-retry.toml) shows how to opt into checking each reported result against an approved case.

Run the reference example with Python 3.11+ (standard library only):

```sh
python3 tools/validate.py examples/accepted.toml
python3 -m unittest discover -s tests -v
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
- [Machine-readable worked example](examples/accepted.toml)

The core specifies responsibilities, workflow, contracts, escalation and governance. Tool-specific prompts, APIs, models and delegation mechanics belong in the integration directories.

### Risk-based approval (opt-in)

A Developer-approved project policy may authorize narrowly scoped technical work and clean non-critical testing without repeated human interruptions. Default human gates, independent review, protected financial/security/architectural decisions, and domain final acceptance remain. See [risk-based approval and evaluation](docs/risk-policy.md).

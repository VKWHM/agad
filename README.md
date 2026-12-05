# AGAD — Architecture-Governed Agentic Development

**Let AI write the code without letting it decide what your software should become.**

AGAD is a developer-led way to build software with AI coding agents. It separates understanding a problem, designing a solution, implementing it, reviewing business behavior and verifying results.

You remain responsible for the decisions that shape your software. Agents help you explore, implement and validate those decisions.

[Why AGAD?](#1-what-problem-does-agad-solve) · [Evidence](#2-why-guide-coding-agents) · [How it works](#3-how-does-agad-work) · [Get started](#5-how-do-i-use-agad)

> **Status:** 0.1.0 draft specification. The core is independent of coding tools, models and providers. Integrations are available with different levels of runtime enforcement.

## 1. What problem does AGAD solve?

A coding agent can produce working code from a short prompt. But working code is not necessarily the right code.

Imagine asking an agent to implement order cancellation. Can a shipped order be cancelled? Should a captured payment be refunded? What happens when the same request arrives twice? Unless these decisions are already established, the agent cannot know the answers. Yet it can implement plausible answers and write passing tests for them.

The problem becomes harder as a codebase grows:

- **Business meaning drifts.** Agents turn ambiguous requests into behavior without consulting the developer.
- **Architecture drifts.** A locally reasonable implementation introduces a competing pattern or abstraction.
- **Verification becomes circular.** Tests written around the implementation can confirm the agent's assumptions rather than the intended behavior.
- **Review becomes expensive.** The developer discovers consequential decisions only after reading a large diff.

AGAD addresses these problems before, during and after implementation. It is intended for developers who want to delegate execution while retaining control over business behavior and architecture, especially in long-lived or business-critical systems.

## 2. Why guide coding agents?

There is practical evidence that guidance changes the quality of generated code.

In a [November 2026 case study published by Chrome for Developers](https://developer.chrome.com/blog/mwg-with-internal-component), note inc. compared two coding agents across six real UI tasks and 180 runs. The evaluation measured adherence to modern web standards using 19 automated browser checks.

| Coding agent | No guidance | Guidance available | Explicit guidance |
| --- | ---: | ---: | ---: |
| A | 60.8% | 76.5% | **94.0%** |
| B | 75.8% | 86.2% | **90.0%** |

The study also exposed a problem: generic guidance could lead agents to replace established internal UI components. The team introduced a priority order in its repository instructions to preserve existing components while adopting modern standards where appropriate.

This is relevant to AGAD for two reasons: agents benefit from explicit guidance, and guidance must respect the architecture and decisions of the project in which they operate. The study evaluated Modern Web Guidance, **not AGAD**; its results are motivation, not an AGAD performance benchmark.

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

The contract evolves through feedback rather than trying to specify everything in advance.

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

There are three distinct human checkpoints:

1. **Contract approval** — authorization to implement the agreed change.
2. **Provisional approval** — authorization to test writing and execution on the specific production candidate after business review or an explicit waiver.
3. **Final acceptance** — the developer accepts the exact tested delivery after reviewing the code and evidence.

Test scenario planning can start earlier, from the approved contract. Documentation can be maintained once implementation exists, without introducing another approval gate. A changed production candidate requires fresh review, provisional approval and tests; a change in intended behavior also requires a revised contract.

The roles are responsibilities, not a requirement to run many agents simultaneously. Keep work small, reuse existing architecture and make review depth proportionate to risk. See the [workflow](docs/workflow.md) and [role contracts](docs/roles.md) for precise rules.

## 4. What does a real change look like?

Suppose you want to add cancellation of draft reservations.

1. The Architect examines the existing lifecycle and clarifies that sent reservations must retain their current behavior. You approve the contract.
2. The Implementer adds draft cancellation within the agreed scope.
3. The Business Reviewer discovers an unanswered scenario: what if a reservation is already cancelled?
4. You decide that repeated cancellation should succeed without additional effects. The Architect revises the contract, you approve it, and the implementation and review are updated.
5. You provisionally approve the new candidate. The Test Engineer verifies draft, sent and repeated cancellation against the approved outcomes.
6. You review the actual diff and test results, then accept the change or request revisions.

The business decision is yours. The agents help discover the question, implement your answer and produce evidence that it works.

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

Run the reference example with Python 3.10+ (standard library only):

```sh
python3 tools/validate.py examples/accepted.json
python3 -m unittest discover -s tests -v
```

Python is used for reference validation, not a requirement for software built with AGAD.

## Further reading

- [Governance rules](docs/governance.md) and [source invariant audit](docs/invariants.md)
- [Domain-driven design grounding](docs/ddd-grounding.md) and [recorded decisions](docs/decisions.md)
- [Machine-readable worked example](examples/accepted.json)

The core specifies responsibilities, workflow, contracts, escalation and governance. Tool-specific prompts, APIs, models and delegation mechanics belong in the integration directories.

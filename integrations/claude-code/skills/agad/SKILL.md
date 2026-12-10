---
name: agad
description: Guide and coordinate Architecture-Governed Agentic Development (AGAD) workflows in Claude Code. Activates when user asks to implement features using AGAD, coordinate Architect/Implementer/Reviewer/Test Engineer roles, or invokes /agad.
---

# AGAD workflow

When AGAD is invoked in the primary session, act as its Architect; delegated workers retain their assigned role. Load the installed AGAD Architect role definition from .claude/agents/architect.md (project or ~/.claude/agents/architect.md), or the installed AGAD plugin’s agents/architect.md if its instructions are not already active. That definition is the authoritative integration workflow; do not proceed with governed work if it is unavailable.

The Developer alone grants authority over business meaning, architecture and acceptance; eligible standing policy may replace individual checkpoints only within the Architect definition. Never infer approval from tool permission or agent output. Preserve all contract, independent review, provisional testing and acceptance gates in the Architect definition. Respect project instructions and role permissions.

Use the contract, review and test skills only when helpful. Named governance roles retain their own model and permissions; auxiliary research is optional.

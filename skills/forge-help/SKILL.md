---
name: forge-help
description: Choose a Forge skill by the result you need. Explain modes, model settings and Ponytail levels.
disable-model-invocation: true
---

# Forge help

Start with the user's desired result. Give the matching command and explain what it produces. Use the [router](../forge/SKILL.md), [guide](../../docs/guide/README.md) and [example prompts](references/recipes.md) for details.

| I want to… | Use |
| --- | --- |
| Understand the code or its history | `/how` explains current behavior. `/why` investigates why a decision was made. `/research` produces cited findings, normally with a local report. |
| Settle what to build | `/brainstorm` scopes a vague goal. `/grill-me` asks dependent questions until you agree on the brief. `/ambition` shows a ladder from the task as asked to its most ambitious checkable version. Ask to record terms and decisions for glossary and ADR updates. |
| Plan a change | `/forge-plan` delivers an implementation plan and stops. Use `/plan-complex-work` to design the workflow itself. |
| Work from the tracker | `/forge TICKET-123` handles the named issue. Ask for a spec **and its child tickets** to include the graph. `/to-spec` records one agreement. `/to-tickets` publishes implementation slices. `/track-decisions` tracks unanswered questions across sessions. |
| Improve a design | `/refine-architecture` ranks opportunities. `/architect` designs a specific change. |
| Compare or divide work | `/arena` gives candidates the same brief and combines their work into one result. `/swarm` divides coverage and selects each worker by its assigned task. `/orchestrate` runs this session as an orchestrator that gives each unit to a subagent or another session. |
| Get review findings | `/review-change` reviews a change against the standards its author worked under. Forge's review step and CI reviewers apply it. `/ponytail-review` gives a numbered code review. `/adversarial-review` seeks failures reviewers can reproduce. Request `/council` for a scored three-maker panel. |
| Clean up or check evidence | `/refine-comments` assesses source comments and edits them on a cleanup request. `/refine-code` simplifies code while preserving behavior. `/verify-benchmark` checks whether a measurement supports a performance claim. |
| Make the wording clear | `/bro` restates the last reply plainly. `/clarify-writing` revises prose. `/restate-goal` checks the agent’s understanding. `/refine-prompt` improves a task brief. |
| Catch up or hand off | `/recap-chat` summarizes this conversation. `/total-recall` reconstructs work across sessions. `/handoff` prepares another agent to continue. |
| Test a change or trace its impact | `/tdd` builds test-first at agreed seams. `/statechart-diagram` checks a state model. `/blast-radius` traces affected callers. |
| Learn or improve the workflow | `/teach` runs a course across sessions. `/retro` proposes durable improvements. |
| Prepare hands-on steps | `/wizard` creates a procedure for steps a human must perform. |
| Work on a PR | `/graphite` manages authorized stack operations. `/gh-pr-images` attaches existing images to a PR description. |
| Ship | `/quick-ship` publishes a reviewed PR. Explicit `/full-send` grants task-scoped delivery through merge. |

Choose **`/forge lite`**, **`/forge standard`** or **`/forge max`** for the session. Lite uses solo work and self-review, Standard adds independent review, and Max adds broader design exploration. `/forge-lite` and `/forge-max` are shortcuts. Standard is the default unless setup selects another.

`/ponytail` controls [simplicity guidance](references/ponytail.md). `/forge-setup` shows effective model assignments. Change defaults or install hooks only when requested. A request for help authorizes an explanation.

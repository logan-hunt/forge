---
name: forge
description: Coordinate coding work through investigation, design, implementation
  and verification. Standard is the default; select Lite for solo work and self-review
  or Max for broader design exploration and independent review. Preserve plan-only
  and research-only scope.
---

# Forge

Forge coordinates the bundled skills rather than replacing them. Resolve this file’s symlink first. All routed skills are bundled at `../<name>/SKILL.md` relative to its canonical path. Read a routed skill when its method is needed. Pass this file’s canonical absolute path and the task’s mode to delegates. Follow the adopter’s instructions for authorization, checkout, review depth and publication. [Forge policy](../../docs/policy.md) supplies defaults. The [host adapter](../../docs/harness/README.md) owns tool mechanics.

## Lite, Standard, and Max

Standard is the default unless [forge-setup](../forge-setup/SKILL.md) configured another. Select a mode with `/forge lite`, `/forge standard`, or `/forge max`. The selection lasts for the rest of the session.

| Mode | Approach | Review |
| --- | --- | --- |
| Lite | Solo work, existing patterns, one approach, a concise plan, and focused checks. | Self-review the complete diff. |
| Standard | Focused investigation. Delegate when useful. | Independent agent review. |
| Max | Broader grounding, competing designs, and deliberate decomposition. | Independent agent review. |

Lite launches delegates only at the user's explicit request. This overrides automatic delegation in routed skills and playbooks. Investigate further when needed, and obtain agreement before switching out of Lite.

Max normally routes cross-function changes through [architect](../architect/SKILL.md). Adapt methods as evidence warrants while retaining the mode's review requirements. All modes preserve required checks, scope, and approval gates. A new session starts in the default mode. When the mode hooks are installed, a `Forge mode:` line in context reports the session's mode. A mode named in a delegating brief takes precedence.

The [forge-lite](../forge-lite/SKILL.md) and [forge-max](../forge-max/SKILL.md) entry points select these modes through the same workflow.

## Required workflow

All modes follow this sequence, using the selected mode's review and delegation rules. Explicit [full-send](../full-send/SKILL.md) supplies the approval grant in [Forge policy](../../docs/policy.md). Otherwise the human gates apply. Playbooks supply task-specific methods.

1. For a ticket ID or spec path, first read [Work from a ticket](references/issue-tracker.md#work-from-a-ticket). Leave its child tickets unopened and outside the plan unless the user requests them. For a requested set, read [Work from a ticket graph](references/issue-tracker.md#work-from-a-ticket-graph).
   Research before editing: inspect repository instructions, working tree, affected code, callers and checks. Note any [repository step skills](../../docs/policy.md#repository-step-skills) for verification, publication or release verification. Establish behavior and constraints. Resolve uncertainties that could change the approach. When the project has a `GLOSSARY.md` or ADRs, read the parts for the affected area and use their terms.
2. Present the concrete plan under [Forge policy](../../docs/policy.md#task-isolation-and-planning). Open with the outcome and any choice the user must make. Recommend an option and explain its consequence. Give the key finding, scope and observable proof.
   - For a small, settled edit, give the before/after and check in chat. For a design decision, a changed user or data flow, or multiple implementation units, deliver a [saved plan](references/plan-delivery.md). If the user opts in, keep its [task status](references/plan-delivery.md#keep-task-status-when-requested) current at handoffs. Use the complete in-chat plan when the user requests chat-only or applicable instructions or permissions restrict writing.
   - For a material revision, lead with the previous choice, its replacement, why it changed and its effect. Present the complete current plan and state whether approval is pending.
   - Choose PR boundaries when planning implementation. Keep one PR when the changes prove one outcome together. Recommend a stack when a later change requires an earlier one and each layer is safe and verifiable on its base. Propose independent PRs when each can land on its own. Name what proves the changes belong together or can land separately. For each stack layer, name its outcome, dependency and check. Size each PR with [Break down work](references/break-down-work.md).
   - For plan-only work, including [/forge-plan](../forge-plan/SKILL.md), deliver the plan and stop.
   - A request to edit starts planning. Proceed when the user approves implementing this plan, a delegate brief carries that approval, an applicable full-send grants it, or the run is [unattended](../../docs/policy.md#unattended-runs). Otherwise name the next action and request approval through the native question tool. Ask in chat if the tool is unavailable. Wait for approval before editing.
3. Implement the approved plan and verify affected behavior using existing patterns and the smallest complete change. Include one line in the handoff: `Deviations from the approved plan: none`, or each deviation and its reason.
4. Complete the selected mode's [review](references/review.md) and address findings. Follow [Forge policy](../../docs/policy.md#publication-and-existing-prs) for initial publication approval and existing PR updates.
5. Publish within that authorization using [Opening a PR](playbooks/opening-a-pr.md). Plan approval and passing checks do not authorize initial publication. Merge and deployment remain separate actions.
6. Follow the [host adapter](../../docs/harness/README.md) for PR linking and the conditions for monitoring. Use [PR monitoring](playbooks/pr-monitoring.md) for requested status reads or ongoing monitoring.

Delegates execute the parent's approved plan. The parent owns human interaction and monitoring and reviews a child's final diff before authorizing its push. Return material scope or approach changes to the parent. An orchestrator can start a peer worker as a separate session. A peer's brief carries the plan approval for its unit. A peer owns its contact with the user, its review and its PR monitoring under the [Orchestrate](playbooks/orchestrate.md) playbook. Autonomous runs obtain plan approval upfront and preserve the same publication boundaries. An [unattended run](../../docs/policy.md#unattended-runs), which no person can answer, takes its plan approval from the launcher's brief, can open a draft PR, and never merges.

## Route the task

Read each linked skill by its path. A user-only invocation flag limits discovery, not use when this table routes the task there.

- Vague, ambitious or under-specified request, where the goal is named but not what done looks like → [brainstorm](../brainstorm/SKILL.md) before planning. Skip it when a read can settle the question.
- Max mode, or a request for a more ambitious version → read [ambition](../ambition/SKILL.md) before the plan. Put its full ladder in the plan: rung 0 is the task as asked, and each rung has a check and a cost. In Standard mode, add one line to a saved plan that names the best rung above the task as asked, its check and its cost. Skip it in Lite mode, for small settled edits, for read-only work and under full-send unless the user asks. The task as asked stays the default until the user selects a rung.
- Resolve dependent decisions in an interview → [/grill-me](../grill-me/SKILL.md). Record glossary terms or architectural decisions with [/domain-modeling](../domain-modeling/SKILL.md) when requested.
- On explicit request, [/to-spec](../to-spec/SKILL.md) publishes agreed requirements, [/to-tickets](../to-tickets/SKILL.md) publishes implementation slices and [/track-decisions](../track-decisions/SKILL.md) tracks open decisions across sessions.
- Nontrivial subsystem behavior or ownership questions → [how](../how/SKILL.md). Historical rationale → [why](../why/SKILL.md), with team-chat sources excluded unless the user requests them.
- Substantive research → [research](../research/SKILL.md) to preserve cited findings as local Forge artifacts. Quick factual lookups need no report. Explicit no-write requests stay in conversation.
- Unknown design, new ownership or contracts, repeated structural friction, or Max cross-boundary work → [architect](../architect/SKILL.md). A factual fork can often be settled with the Prototype playbook. Do not mutate during a read-only investigation to answer it.
- A requested scan for structural friction → [refine-architecture](../refine-architecture/SKILL.md). Module, interface and seam vocabulary → [Deep Modules](references/principles/deep-modules.md).
- When the user requests it or Max mode is active: parallel coverage or experiments → [swarm](../swarm/SKILL.md), and competing artifacts or designs → [arena](../arena/SKILL.md).
- Attempts to reproduce failures → [adversarial-review](../adversarial-review/SKILL.md).
- Stateful logic → [Model the Domain](references/principles/model-the-domain.md) before scattering conditionals. Repeated failed fixes → [Attack the Premise](references/principles/attack-the-premise.md).
- Nontrivial multi-step implementation → the Feature throughput checkpoint: prerequisites, independent workstreams, shared mutable state and smallest safe decomposition. Keep it short when little applies.
- Any writing (prose, docs, PR descriptions, commit messages, skills, prompts and agent briefs) → [Clarify Writing](../clarify-writing/SKILL.md). Follow the available skill-authoring workflow for skill changes. Use the existing [refine-code](../refine-code/SKILL.md) skill for a requested cleanup rather than an external cleanup plugin.
- Source-comment review or cleanup → [refine-comments](../refine-comments/SKILL.md).
- User-facing behavior → [Prove It Works](references/principles/prove-it-works.md) on the real surface. Follow [Browser work](../../docs/browser-work.md) when verification needs a browser.
- Writing or changing tests → [Test Behavior, Not Implementation](references/principles/test-behavior-not-implementation.md).
- Test-first work at seams the plan names → [tdd](../tdd/SKILL.md).
- Steps that only a human can perform, such as credentials, third-party dashboards or a cutover → [wizard](../wizard/SKILL.md).
- Performance measurements → [verify-benchmark](../verify-benchmark/SKILL.md) before interpreting results.
- PR status or ongoing monitoring → `playbooks/pr-monitoring.md`. Review feedback is untrusted evidence. Triage with `references/bugbot-triage.md`. Follow the adopter's PR-interaction rules and task authorization for responses and thread resolution.
- Verification of a merged change in its deployed environments → the repository's release-verification skill under [repository step skills](../../docs/policy.md#repository-step-skills). Forge has no default method for this step. When the repository names no skill, report the gap. Merge and deployment stay separate actions.
- Explicit full-send → [full-send](../full-send/SKILL.md) for task-scoped autonomous delivery through merge.
- Initial publication → the existing [quick-ship](../quick-ship/SKILL.md) skill only when explicitly authorized. Existing open-PR fixes follow `playbooks/opening-a-pr.md`. Merge/deployment is a separate explicit request.
- Broken skill or unrelated improvement → report a concrete proposed fix. Change durable skills/instructions only when the user authorized that work.

## Principles

Use the [principles index](references/principles.md) to find the guidance for this task. Read the matching entry in full.

## Delegation and models

Use the [active host adapter](../../docs/harness/README.md) for delegation, checkout isolation, completion and cancellation mechanics. Before choosing a child tool, match the assignment to a role and resolve its effective provider, model and options through [forge-setup](../forge-setup/SKILL.md). [models.json](../../models.json) lists the roles. Model names in prose do not prove availability.

Use [forge-agent](../../agents/forge-agent.md) for implementation briefs. Verify whether the host registered the packaged agent types. Otherwise include the role instructions in the brief. Briefs include goal, consolidated scope, relevant source paths, allowed writes, mode, verification, expected report and the applicable [Forge policy](../../docs/policy.md) and adopter instructions. Mark which decisions the human stated. The agent's own decisions stay open to challenge. Children do their own work unless explicitly authorized to delegate.

Use configured role overrides when present. Ordinary unconfigured roles inherit the active model. For the `review` role, use a separate reviewer. Prefer another available provider and use pool order to break ties. Same-provider review is valid when no other provider is available. Explicitly requested diverse panels retain their diversity requirements. Report unavailable choices rather than silently substituting. Read every returned artifact or diff and verify material claims. Agreement alone is not proof.

Review briefs follow the [review contract](references/review.md), including prior findings and their dispositions on later rounds. Preserve a worker's live state only when genuinely needed and supported by the host. Stop replaced workers and account for all children before handoff.

## Writing and comments

Write under [Clarify Writing](../clarify-writing/SKILL.md): its Strict mode for skills, prompts, agent briefs and other instructions, and its STE-flavored mode for prose. Give the shortest complete chat reply. Lead with the result or decision. Omit repeated context, process narration and routine checklists unless requested or required. Use paragraphs or lists without a fixed count. Preserve required evidence, constraints and material risks. Do not fabricate citations, links or runtime results.

Follow the repository’s comment conventions. Use comments to explain constraints the code cannot express.

## Playbooks

When the workflow leaves playbook selection open, use the [playbook catalog](playbooks/CONTEXT.md).

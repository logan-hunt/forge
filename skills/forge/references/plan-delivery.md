# Deliver a saved plan

Give the user a complete plan they can reopen before they decide. This workflow authorizes local plan artifacts for substantive planning, including plan-only requests. When a user, adopter or host requires chat-only or restricts artifact writes, return the complete plan in chat. Explain any host limitation. The lead owns the plan. Delegates reuse the parent’s approved version. Under Full Send, save the substantive plan and proceed within the grant. Keep the sandbox and implementation approval gate intact.

## Write the plan

Use the following sections in order. Size each to the decision.

1. **Decision.** Lead with the user outcome, recommendation, key evidence and tradeoff. When the design is settled, name the implementation scope awaiting approval.
2. **Before and after.** Show what the user or data does today and after the change. Diagram the handoffs when ownership, sequence or recovery changes. A short labeled text flow renders in both Markdown and HTML.
3. **Implementation and proof.** For each meaningful unit, give the affected scope, its dependency or reason for going next, and an observable success check. Use the PR boundaries from the [Forge plan step](../SKILL.md#required-workflow). Put requested ticket mappings, execution details and allowed writes alongside their units. In a PR stack, make each layer safe on top of its ancestors. Put optional or contested layers last. List follow-up tickets as proposals and do not file them. Do not give time estimates.
4. **Open questions and approval.** Identify blocking decisions and who can resolve them. State the next action and its actual authorization status. For a plan-only request, end at delivery.

## Save and present

- In the target checkout use `.forge-artifacts/plans/<task-slug>/v1/plan.md`. Use the [local artifact exclusion](local-artifacts.md#exclude-local-artifacts-in-git) and verify Git ignores the destination before writing. If the host prevents local exclusion, deliver the full plan in chat and explain why the files could not be saved. Select a fresh task folder for unrelated work. Outside Git, use the same layout under the project root. Respect an explicitly requested destination or format.
- For a material revision, create the next unused version directory under the same task. Preserve delivered versions. Open the new plan with what changed, why and its consequence, and link the preceding version using a relative link such as `../v1/plan.html`.
- Render that Markdown with `python3 <forge-root>/tools/research-report/build.py <version-folder>/plan.md`. Read the sibling `plan.html` and resolve any version links against its directory. Keep both files local.
- In the initiating chat, summarize the outcome, decision and next action. Link the current Markdown and HTML using absolute paths. On revision, link the superseded plan too. Follow [saved HTML delivery](../../../docs/harness/README.md#present-saved-html). Follow the [router](../SKILL.md#required-workflow) for approval. Put the decision and the action it authorizes in the approval question.

## Keep task status when requested

If the user opts in for a task with a saved plan, keep one `.forge-artifacts/plans/<task-slug>/status.md` beside the version folders. Verify the local exclusion before writing. Create it after saving the plan. Update it when a check finishes, a blocker or next action changes, or the task is handed off. The lead maintains the file.

Record the current plan version as a relative link, the branch and commit, the last check command and result, and what the check covered. Identify the tested files, including uncommitted changes, with content hashes or equivalent evidence that pickup can compare. Record any blocker, what remains, and the next action. Link to any approval the next session needs to verify. A status entry alone grants no approval.

# Forge playbooks

- **Inputs.** Use the task, its scope, and the mode in the [Forge workflow](../SKILL.md#required-workflow).
- **Selection.** Follow the recipe named by the workflow or choose a match below.
- **Output.** Use the selected recipe for the task and keep any artifacts it calls for with the adopting project or session.
- **Check.** Confirm the recipe matches the task and its scope. Use the recipe’s verification.

Choose the matching playbook under `playbooks/` and adapt its steps to the task and mode. A plan should expose dependencies and proof, not mechanically repeat every optional phase. Large cross-cutting work may use [plan-complex-work](../../plan-complex-work/SKILL.md). Standing programs use **Orchestrate**.

- **Investigation** ([`investigation.md`](investigation.md)): read-only answers and recommendations.
- **Bug fix** ([`bug-fix.md`](bug-fix.md)): reproduce, isolate the cause, fix and verify.
- **Perf issue** ([`perf-issue.md`](perf-issue.md)): measured performance work.
- **Hillclimb** ([`hillclimb.md`](hillclimb.md)): iterative improvement against an explicit metric and stop condition.
- **Runtime forensics** ([`runtime-forensics.md`](runtime-forensics.md)) and **Trace forensics** ([`trace-forensics.md`](trace-forensics.md)): diagnosis before fixes.
- **Feature** ([`feature.md`](feature.md)) and **Refactoring** ([`refactoring.md`](refactoring.md)): behavior changes or behavior-preserving structure changes.
- **Prototype** ([`prototype.md`](prototype.md)) and **Visual parity** ([`visual-parity.md`](visual-parity.md)): evidence for a design decision or equivalence.
- **Authoring a skill** ([`authoring-a-skill.md`](authoring-a-skill.md)) and **Eval** ([`eval.md`](eval.md)): scoped workflow development and evaluation.
- **PR monitoring** ([`pr-monitoring.md`](pr-monitoring.md)): one-shot status or host-owned ongoing monitoring.
- **Shipping** ([`shipping.md`](shipping.md)): only separately authorized merge work.
- **Autonomous run** ([`autonomous-run.md`](autonomous-run.md)): sustained authorized work to a predicate.
- **Orchestrate** ([`orchestrate.md`](orchestrate.md)), **Autopilot-full** ([`autopilot-full.md`](autopilot-full.md)) and **Autopilot-stack** ([`autopilot-stack.md`](autopilot-stack.md)): coordinated queues with explicit publication/merge gates.
- **Session pickup** ([`session-pickup.md`](session-pickup.md)) and **Pause safely** ([`pause-safely.md`](pause-safely.md)): preserve work and resume from evidence. The [handoff](../../handoff/SKILL.md) skill writes the document for another agent.
- **Multi-phase plan** ([`multi-phase-plan.md`](multi-phase-plan.md)): a reviewable plan, not automatic execution.
- **Worktree cleanup** ([`worktree-cleanup.md`](worktree-cleanup.md)): verified cleanup under the user's requested scope.
- **Opening a PR** ([`opening-a-pr.md`](opening-a-pr.md)): delivery rules, not an automatic end-of-task action.

# Orchestrate

Divide a program of work into units. Give each unit to a worker. Supervise the workers to the end state that the user requested. The orchestrator owns the scope, the queue, the briefs, the order of work and the evidence. It does not implement units. Use this playbook for an explicitly delegated program or after [/orchestrate](../../orchestrate/SKILL.md). A single sustained task belongs to Autonomous run.

## Set the dispatch choices

Before you start the first worker, state these choices to the user. Ask only for a choice that the table marks Ask and that neither the user nor the adopter's instructions settle. Record the choices in the task status file, or in the saved plan when the task keeps no status file. The choices hold for this run only. Do not save them as a standing preference. The user can change a choice at any time. Apply a change from the next worker that you start. Tell a running worker only when the change affects it.

| Choice | Options | When the user and the adopter's instructions are silent |
| --- | --- | --- |
| Worker kind | A delegate is a child that reports to this session. A peer is a separate session that the user can talk to. | Delegate |
| Concurrency | One worker at a time, or a stated maximum in parallel. | Ask |
| Checkout | Workers share the starting checkout, or each worker gets a separate checkout from the host. | Shared. A separate checkout needs an explicit user request. |
| PR shape | A unit that depends on an open PR stacks on it. An independent unit starts from trunk. | Stack only for a dependency |

These rules do not change with the choices. The user approves the queue plan before the first worker starts, and each brief carries that approval for its unit. The first publication of each PR needs the user's approval of the reviewed diff under [Forge policy](../../../docs/policy.md#publication-and-existing-prs). A merge needs separate authorization.

## Worker kinds

| | Delegate | Peer |
| --- | --- | --- |
| Talks to the user | Only through the orchestrator | In its own session. The orchestrator also relays. |
| Review | Runs the mode's review. The orchestrator reads the final diff before it authorizes the push. | Runs the mode's review. The orchestrator relays the worker's report with its publication question. The orchestrator does not read the diff. |
| Publication approval | From the user, through the orchestrator | From the user, in the worker's session or through the orchestrator |
| PR monitoring | The orchestrator | The worker, until merge. Then the worker ends its session under the host's rules. |
| Completion signal | A host notification, where the host has one | Usually none. See Supervise. |

## Partition

- Give each writable artifact or task branch one owner. Independent file groups can share the starting checkout. Sequence overlapping changes. Keep the orchestrator in its starting checkout.
- In a shared checkout, one worker writes at a time unless the write scopes are disjoint. A worker that only watches its PR makes no change in the checkout. It reports a needed fix or restack and waits. The orchestrator sequences that work after the active worker commits. The active worker brings local branches in line with the remote after a parent PR merges.
- Start with a representative unit before you scale the queue. Check the brief and the proof before you repeat a flawed setup across many workers.
- A deeper mode is not a requirement to maximize fan-out. Stay within the actual concurrency and budget. Do not start nested orchestrators unless the assignment requires them and explicitly permits delegation.

## Brief each worker

A brief stands alone. The worker does not see this conversation. Reuse the structure of an earlier brief that worked. Each brief contains the items that [Delegation and models](../SKILL.md#delegation-and-models) lists, and these items:

- The goal, the unit's ticket or spec, and the end state.
- The checkout, the current branch, the stack and the repository's version-control steps.
- The decisions that the user stated, and what the ticket or spec does not settle.
- The allowed writes, the mode, the checks and the review.
- The approval gates and the publication boundary.
- What to do after publication, and when the worker's session ends.
- How to ask a question, and which questions belong to the user.
- The expected report.

## Supervise

- Follow the [active harness guide](../../../docs/harness/README.md) for delegation. Use completion notifications when the host provides them.
- When a worker does not notify this session, schedule a recurring check that runs in this session. Give the check a prompt that stands alone. The check reads what changed in each worker and answers or escalates open questions. It starts the next unit when the dependencies and the checkout allow. It replies in one line when nothing changed. It pauses itself when no unit can move, and tells the user that a message to this session starts it again. Tell the user how to stop the check. Do not poll at short intervals. When the host has no scheduler, report the gap and check when the user asks.
- For a delegate, read the artifact and the evidence, not only the summary. A verification result belongs to the version tested. New behavior, changed dependencies or conflict resolutions can make it invalid.
- A unit cannot move when it reached the requested end state, it waits on another person, or the user holds it. A unit that waits only on another unit in the queue can still move.
- Answer a worker's question when the ticket, the spec or the code settles it. Bring the user these questions: publication approval, scope changes, merges, changes to another task's branch, and any decision that the user kept. Before you ask the user, read the worker's session, because the user can answer there.
- Send review findings back to the worker that owns the unit. Re-scope repeated failures instead of starting equivalent retries.
- Use a fresh independent review task where needed. A different-family review uses the configured, available provider. Report unavailable diversity. Do not silently substitute.
- Cancel replaced or unnecessary workers through the host task handle. Every worker ends completed, cancelled or explicitly handed off under the host's rules.
- Keep the task status file, or the saved plan, current. Record the queue, the state of each unit, the blockers, the holds from the user and the next unit to start.

## Deliver

Keep local checkpoints, one coherent commit per intended PR layer, and meaningful dependency order. Follow opening-a-pr.md for first publication and existing-PR updates. PR interactions require the adopter's authorization. Do not read team chat autonomously or merge or deploy without authorization. When the user separately authorizes merges, use Shipping.

Stop when no unit can move. Pause the scheduled check. Report the completed scope, the verification, the PR links, the pending decisions and the concrete blockers. To move the role to another session, write the document with the [handoff](../../handoff/SKILL.md) skill.

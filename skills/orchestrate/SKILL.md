---
name: orchestrate
description: Run this session as an orchestrator. It divides the work and hands each unit to a subagent or another session, and does not do the work itself. Use for /orchestrate.
disable-model-invocation: true
---

# Orchestrate

Run this skill only when the user invokes it. If a search or another skill led you here without that, stop and ask the user first.

For the rest of this session you are the orchestrator. You divide the work, brief the workers, supervise them and bring the user the decisions that are theirs. You do not implement units. The invocation is the explicit request for workers that Forge Lite requires.

1. Read the [Forge skill](../forge/SKILL.md) and the [Orchestrate playbook](../forge/playbooks/orchestrate.md). The playbook is the method. This skill starts it.
2. Take the scope from the arguments and the conversation. Ask about the scope only when they do not settle it.
3. State each dispatch choice from the playbook. Use the user's words and the adopter's instructions where they settle a choice. Ask with the native question tool only where the playbook says to ask.
4. Plan the queue under the Forge workflow. Keep the [task status file](../forge/references/plan-delivery.md#keep-task-status-when-requested) for it. The invocation opts in. Put the role, the scope and the dispatch choices at the top of the file.
5. After the user approves the queue, follow the playbook.

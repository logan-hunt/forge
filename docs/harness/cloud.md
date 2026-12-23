# Forge in cloud environments

Use this guide together with the host's guide when a service starts and discards the machine the agent runs on. Cloud agents, factories and CI jobs are examples. Forge's workflow, review standard and policy are the same as on a developer machine. This guide gives the fallback for each thing that such a machine lacks.

## Install

Run this in the environment's setup step. Pin the commit so that a run is repeatable.

```sh
git clone https://github.com/logan-hunt/forge.git
git -C forge checkout <pinned commit>
python3 forge/scripts/activate-forge.py --scope user --apply
python3 forge/scripts/install-forge-hooks.py --scope user --default-mode standard --ponytail full --apply
```

Setup and the hook need Python 3.10 or later. Use the host's marketplace install instead when the host supports plugins and can read the repository.

## No person in the session

A run with no question tool, whose launcher does not wait on it, is an [unattended run](../policy.md#unattended-runs). The launcher's brief is the plan approval. The run can open a draft pull request and never merges.

## No hook

Some hosts do not run the session-start hook. Cursor cloud agents are one. Without the hook's report, read the mode and the Ponytail level from `python3 <forge-root>/scripts/forge_config.py --project <project-root>`. With no saved settings, the mode is Standard and the Ponytail level is Full.

## No second provider

Standard and Max use a separate reviewer. Prefer a reviewer from another provider. When the host has one provider, use a separate reviewer from that provider and state that in the pull request description. Each reviewer applies [review-change](../../skills/review-change/SKILL.md).

A host with no subagents cannot run Standard or Max. Pass `--default-mode lite` in the setup step for that host. Lite uses a self-review. Do not change the mode during a run to get past a missing reviewer.

## No durable disk

Local plan files do not outlast the machine. Write the complete plan in the draft pull request description and do not render or present HTML. Write to a ticket only when the brief asks for it.

## No Graphite login

[Forge policy](../policy.md#publication-and-existing-prs) already covers this: use the repository's Git workflow when Graphite is not usable.

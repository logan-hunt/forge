![FORGE — a hammer striking glowing hot metal, with sparks in the background](docs/assets/forge-cover.png)

# Forge

Forge is a set of agent skills for coding work. One coordinating skill, `forge`, takes a task from investigation through design, implementation, verification and publication, routing each step to a focused skill, principle or playbook. Start with [Forge](skills/forge/SKILL.md), [the guide](docs/guide/README.md), or [setup](skills/forge-setup/SKILL.md).

Its skills cover investigation, design, review, research, writing and publishing.

Interpretable Context Methodology (ICM) uses folders and linked files to show agents what to read, what to do next, and how to check their work. Forge applies this through its [playbook catalog](skills/forge/playbooks/CONTEXT.md), approval and verification gates, and [saved plans and optional task status](skills/forge/references/plan-delivery.md) in the project checkout.

This repository is both the `forge` plugin and a plugin marketplace named `logan-hunt` that lists it.

## The workflow

![Forge workflow: investigate, agree on a plan, build, verify and review, then publish when authorized](docs/assets/forge-workflow.png)

Read-only and planning requests stop at the requested outcome. Publication needs authorization for the task.

## Choose a mode

Select a session mode with `/forge lite`, `/forge standard` or `/forge max`. The mode sets the depth of investigation and review. Use [Forge Help](skills/forge-help/SKILL.md) to choose a skill by the result you want.

![Forge modes: Lite uses solo work and self-review. Standard, the default, adds independent review. Max adds broader investigation and competing designs](docs/assets/forge-modes.png)

## Install

### Claude Code

[Install and refresh Forge](docs/harness/claude-code.md#install-and-refresh).

### Codex

[Install Forge and its optional hook](docs/harness/codex.md#install-and-hook).

### Cursor

[Install Forge and its optional hook](docs/harness/cursor.md#install-and-hook).

### Antigravity

[Install Forge and its optional hook](docs/harness/antigravity.md#install-and-hook).

### GitHub Copilot CLI

[Install Forge from the marketplace](docs/harness/copilot.md).

### Cloud environments

[Install Forge with no terminal and use its fallbacks](docs/harness/cloud.md).

### Local checkout

Clone the repository and link the skills from its root. Both commands preview the changes. Add `--apply` to create current links and clean up stale ones. A link is stale when it points directly to this checkout’s `skills/<same-name>` and that directory lacks a `SKILL.md` file.

```sh
git clone https://github.com/logan-hunt/forge.git
cd forge
python3 scripts/activate-forge.py --scope user
python3 scripts/activate-forge.py --scope project --project /path/to/project
```

Use repeated `--host agents|claude|cursor` flags to select discovery roots. Activation preserves existing skills and stops on collisions. Use `--remove --apply` to remove Forge links and stale links owned by this package. Keep the checkout available while skill links or hooks point to it.

Start a fresh session to refresh discovery. The [harness guides](docs/harness/README.md) document host-specific install and refresh details.

## Hook and settings

Installing the plugin does not install hooks or replace user instructions. Run `forge-setup` for the optional Forge hook, which reports the Forge mode and Ponytail level, for the selected hosts and scope. From the repository root:

```sh
python3 scripts/install-forge-hooks.py --scope user --default-mode standard --ponytail full
python3 scripts/install-forge-hooks.py --scope project --project /path/to/project
```

Both commands preview. Add `--apply` for authorized installation, or `--remove --apply` for removal. Backups preserve changed settings. See [Forge Setup](skills/forge-setup/SKILL.md#optional-hook) and the [active harness guide](docs/harness/README.md) for hook behavior. The installer writes POSIX-style commands. Windows hook loading remains unverified.

## Configure models

Choose a role by its task in the [role registry](models.json). In the [/arena workflow](skills/arena/SKILL.md), the `candidates` role supplies the producers. After they finish, Forge selects one judge from the `arena` pool. Ordinary unconfigured roles inherit the active model. Resolve effective settings with `python3 scripts/forge_config.py --project /path/to/project`. User settings, including `defaultMode` and the `ponytail` level, are in `~/.config/forge/config.json`. Project settings in `~/.config/forge/projects/<project>-<hash>.json` override them by role. Backups of changed settings go to `~/.config/forge/backups/`. Store a model selection object, a panel array, or null to restore the workflow default. See [forge-setup](skills/forge-setup/SKILL.md) for preview/apply commands and live capability validation. Customization does not edit installed package files.

Standard and Max use a separate reviewer agent, preferring another available provider. Same-provider review is supported.

### Upgrade saved roles from 1.0.0

Forge does not load settings that contain a role name from 1.0.0. Rename these roles in `~/.config/forge/config.json` and in any project settings:

| 1.0.0 role | Current role |
| --- | --- |
| `how explorer`, `retro tooling` | `research` |
| `why investigators` | `investigate` |
| `how explainer`, `why synthesizer` | `synthesis` |
| `refactoring` | `refactor` |
| `perf-issue` | `performance` |
| `hillclimb` | `optimization` |
| `independent review` | `review` |
| `arena runners`, `architect runners` | `candidates` |
| `arena cross-judge pool` | `arena` |
| `adversarial-review reviewers` | `adversarial-review` |
| `retro judgment` | `retro` |
| `swarm workers`, `judgment and prose`, `hardest tasks` | Removed |

When two old roles map to one current role, keep one selection.

## Workflow and host support

[Forge policy](docs/policy.md) defines required plan approval, review and publication boundaries. Full-send is an explicit task-scoped grant. Repository instructions and user authorization govern PR comments, reviews and thread resolution. Git helpers follow the repository's conventions. Ticket creation is conditional on its workflow. Graphite is used only when already configured and usable.

Use the [active harness guide](docs/harness/README.md) for Forge-specific integrations. Read-only requests remain nonmutating. Manifests and command names alone do not prove runtime discovery or delegation. Python 3.10+ is required for setup, configuration and the Forge hook. The [Statechart Diagram skill](skills/statechart-diagram/SKILL.md) has separate TypeScript, Java/TLC and first-run download requirements documented in its skill.

## Plugin layout

For maintenance tasks, start with the [Forge package map](AGENTS.md).

| What are you adding? | Where it belongs |
| --- | --- |
| A workflow users can choose | Put its `SKILL.md` in [`skills/<name>/`](skills/). Keep short worker briefs inline. Put longer prompts in the skill’s `references/`, and keep its scripts and fixtures with it. |
| A method or rule shared by workflows | The router chooses methods from [`forge/playbooks/`](skills/forge/playbooks/). Skills and playbooks consult [`forge/references/`](skills/forge/references/) for shared rules. |
| A named worker or a model assignment | [`agents/`](agents/) defines workers a host can expose by name. [`models.json`](models.json) defines the roles Forge uses to select models. |
| Guidance for users or hosts | [`docs/`](docs/) holds shared guidance, including [policy](docs/policy.md), [browser work](docs/browser-work.md) and [team setup](docs/sharing.md). Put walkthroughs in [`guide/`](docs/guide/) and host instructions in [`harness/`](docs/harness/). |
| Installation or runtime support | Hosts read their [Claude](.claude-plugin/), [Codex](.codex-plugin/) or [Cursor](.cursor-plugin/) manifest. A skill’s [`agents/openai.yaml`](skills/refine-comments/agents/openai.yaml) sets its Codex invocation policy. [`scripts/`](scripts/) handles setup and checks. Hosts run [`hooks/`](hooks/). Shared utilities and fallback documents go in [`tools/`](tools/) and [`templates/`](templates/). |
| Verification | [`tests/`](tests/) holds automated package checks. [`evals/`](evals/) holds prompts, fixtures and expected behavior for host sessions. |

For example, [`/refine-comments`](skills/refine-comments/SKILL.md) owns the comment-review criteria. When it needs a second reader, the `review` role selects a model. The skill gives the reader a findings-only brief, and the parent makes any approved edits.

## Check the package

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -B scripts/check-release.py
claude plugin validate .
```

Tests use temporary homes and repositories. They do not install hooks into the current user's environment. PyYAML is needed only for development validation. The Statechart Diagram suite is separate under `skills/statechart-diagram/scripts`. Report runtime host loading separately from static and isolated verification.

To release a change, bump `version` in all three plugin manifests: `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `.cursor-plugin/plugin.json`.

See [team preparation](docs/sharing.md) for core entry points, optional and advanced methods, host smoke checks and workflow behavior cases.

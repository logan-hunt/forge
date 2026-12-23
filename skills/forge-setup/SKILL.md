---
name: forge-setup
description: Show effective model assignments or configure role overrides, the default Forge mode, Ponytail level and optional hooks for the user or project.
disable-model-invocation: true
---

# Forge setup

Resolve this skill's canonical path. The package root is two directories above its folder. Use the bundled scripts by absolute path. Do not assume where the package was installed. Installation exposes skills. Hooks are an optional, separate action. Follow [Forge policy](../../docs/policy.md) and the [active host](../../docs/harness/README.md).

## Models, mode and Ponytail level

Read the effective configuration with `python3 <forge-root>/scripts/forge_config.py --project <project-root>`. It merges package role defaults, user settings at `~/.config/forge/config.json`, and project overrides at `~/.config/forge/projects/<project>-<hash>.json`, in that order. The file name is the project folder's name plus the first 12 hex characters of the SHA-256 of its resolved path. Moving or re-cloning a project to another path starts it without overrides. Project role entries replace the same user role. A null role uses the workflow default:

- Ordinary roles inherit the active model.
- Independent review prefers another available provider.
- Explicitly diverse panels discover the required model makers.

For Arena, `candidates` selects the candidate producers. The `arena` pool selects one separate judge after the candidates finish.

The reader returns task descriptions and selection shapes in `roleDefinitions`. A single role selects one target. A pool selects one eligible member, using saved order to break ties. A panel uses the configured members in order and follows its workflow's diversity rules.

If settings validation reports an unknown role, show the file and key from the error. Use the [registry](../../models.json) to identify a valid role. Confirm the correction before editing the settings file. Keep user customizations in settings files outside the plugin.

Discover providers, models and option schemas through the active host. Show current assignments and ask only for unresolved choices that affect cost, unavailable capabilities or an explicitly diverse panel. Do not launch test agents merely to list models. Ordinary roles inherit unless overridden. Independent review still uses a separate agent and prefers another available provider. A configured or requested mixed-provider panel must not silently collapse to one provider.

For authorized changes, preview with the config script and apply the same command with `--apply`:

```sh
python3 <forge-root>/scripts/forge_config.py --scope project --project <project-root> --default-mode lite
python3 <forge-root>/scripts/forge_config.py --scope user --ponytail ultra
python3 <forge-root>/scripts/forge_config.py --scope user --role 'bug-fix' --target '{"providerInstanceId":"PROVIDER","model":"MODEL","options":{}}'
```

Use `--target null` to reset a role to inheritance. Panels use a JSON array of model selection objects. Validate actual providers, models and options against the live host before saving. The script checks data shape, not availability. Existing settings are preserved and changed files are backed up under `~/.config/forge/backups/`. Report what changed and what remains unavailable. `defaultMode` is `lite`, `standard` or `max` (Standard when unset). `ponytail` is `off`, `lite`, `full` or `ultra` (full when unset). A mode or level selected in a session lasts through it, including resume and compaction. New sessions use the effective defaults.

## Optional hook

Use the [installer](../../scripts/install-forge-hooks.py) for the [Forge hook](../../hooks/forge-mode.py). Choose user or project scope. Check the [active harness guide](../../docs/harness/README.md) for host support and behavior. An explicit request to install the specified hooks authorizes that installation.

```sh
python3 <forge-root>/scripts/install-forge-hooks.py --scope project --project <project-root>
```

Preview first. The installer targets all supported hosts by default. Repeat `--host` to select specific hosts. Apply with `--apply` or remove this package's handlers with `--remove --apply` at the same scope. Options `--default-mode` and `--ponytail` save defaults at that scope. Backups go under `~/.config/forge/backups/`. Keep machine-specific hook paths local.

The hook reports the effective mode and Ponytail level when the host loads it. It tracks mode and level selectors and injects the [Ponytail rules](../ponytail/SKILL.md) when supported. `/ponytail default <level>` saves the user default. The first-edit reminder asks the agent to read Forge. The first test-file edit reminder asks the agent to read [Test Behavior, Not Implementation](../forge/references/principles/test-behavior-not-implementation.md). Follow [Forge policy](../../docs/policy.md#task-isolation-and-planning) for approval. Start a new session after changing hooks. When runtime verification is authorized, check the initial values and a selector change in that host.

## Local skill discovery

Use [activate-forge.py](../../scripts/activate-forge.py) to preview project or user skill links. Apply with `--apply` or remove this package's links with `--remove --apply`. Preserve existing skills and instructions. Marketplace installs usually expose skills directly.

Rerun activation after updating a linked checkout. See the [active harness guide](../../docs/harness/README.md) for Forge-specific install and refresh behavior.

Project discovery, hooks and configuration use the same root: the nearest ancestor with `.git`, otherwise the supplied directory. A nested repository is a separate project. Use `--project` when the working directory does not identify the intended project.

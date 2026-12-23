# Forge in native Claude Code

For Claude sessions running in T3, use the [T3 guide](t3.md).

## Install and refresh

```sh
claude plugin marketplace add logan-hunt/forge
claude plugin install forge@logan-hunt
```

The installed command is `/forge:forge`.

For a local checkout, activation creates a bundle link at `.claude/skills/forge-plugin` in the selected scope. Trust the project before using a project-scoped plugin. To load working-tree skills directly in a contributor session, use `--plugin-dir <forge-checkout>`.

## Forge worker and hook

Use the packaged [Forge worker](../../agents/forge-agent.md) when registered. Otherwise give the native subagent the same role and task brief.

The optional Forge hook uses `--host 'Claude Code'`. It writes `~/.claude/settings.json` at user scope or `<project>/.claude/settings.local.json` at project scope. It injects updated mode and Ponytail guidance when a selector changes them.

## Session history

For scoped native history, use records under `~/.claude/projects/`.

# Forge in Cursor

## Install and hook

In Agent chat, run `/add-plugin https://github.com/logan-hunt/forge`. Local Forge activation uses `.cursor/skills`. Invoke the main skill with `/forge`.

The optional hook uses `--host Cursor` and writes `.cursor/hooks.json` at the selected scope. Interactive Cursor saves mode and Ponytail selectors and passes them to subagents. Its prompt hook cannot inject the new guidance into the current turn. The parent follows the selector and reads the [Ponytail rules](../../skills/ponytail/SKILL.md) when the user selects an active level.

Cursor CLI print mode skips the prompt hook. Cursor cloud agents lack the session-start hook. The first-edit and first test-file edit reminders cover the `Write` tool.

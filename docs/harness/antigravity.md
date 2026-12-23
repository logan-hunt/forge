# Forge in Antigravity

For Antigravity sessions running in T3, use the [T3 guide](t3.md).

## Install and hook

Antigravity App and CLI read `~/.agents/skills`. Local Forge activation with `--host agents` links the skills there. Invoke the main skill with `/forge`. In a running CLI session, use `/skills reload` after an update.

The optional hook uses `--host Antigravity`. It writes `~/.gemini/config/hooks.json` at user scope or `<project>/.agents/hooks.json` at project scope. It reports the Forge mode and Ponytail level at session start, applies later selectors to the current turn, and passes both to subagents. Subagents inherit a selection in CLI 1.5.22 or App 2.38.0 and later. Earlier versions give them the configured defaults. The first-edit and first test-file edit reminders cover `write_file` and `edit_file`. Use `/hooks` to check that the `forge` hook is loaded.

Antigravity CLI 1.5.27 blocks a tool call when a `PreToolUse` hook returns `{}`. The Forge hook returns `{"decision": "allow"}` explicitly.

## Instructions, questions and subagents

Antigravity reads global instructions from `~/.gemini/AGENTS.md` and does not search the home folder. Link or copy personal instructions there.

Use `ask_question` for plan approval when it is available, and `invoke_subagent` for delegates. Give a delegate the [Forge worker](../../agents/forge-agent.md) role with its task brief.

## Session history

For scoped native history, use records under `~/.gemini/antigravity-cli/brain/` for the CLI or `~/.gemini/antigravity/brain/` for the App.

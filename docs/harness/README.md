# Choose the active host

Read the relevant section of the guide for the active harness. If no guide applies, use the host's instructions.

- [T3](t3.md) covers sessions running in T3, regardless of the selected model.
- Native guides cover [Claude Code](claude-code.md), [Codex](codex.md), [Cursor](cursor.md), [Antigravity](antigravity.md), and [GitHub Copilot CLI](copilot.md).
- [Cloud environments](cloud.md) adds the fallbacks for a run on a machine that a service starts and discards. Read it together with the host's guide.

Use [Forge Setup](../../skills/forge-setup/SKILL.md) to resolve saved roles against the tools and models the host exposes. If a requested role is unavailable, report the gap and ask before selecting another. Read sibling skills by file when their commands are unavailable. [Forge policy](../policy.md) governs authorization.

## Present saved HTML

When the host supports inline HTML, inspect the rendered file and fix material issues before presenting it. Use the same saved file for both steps. Link the saved files and give a concise summary in chat if inline presentation is unavailable or fails. Follow the [browser policy](../browser-work.md) for browser work.

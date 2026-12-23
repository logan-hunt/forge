# Forge in native Codex

For Codex sessions running in T3, use the [T3 guide](t3.md).

## Install and hook

```sh
codex plugin marketplace add logan-hunt/forge
codex plugin add forge@logan-hunt
```

Local Forge activation uses the `.agents/skills` discovery root. The optional hook uses `--host Codex` and writes `.codex/hooks.json` at the selected scope. Review changed entries in `/hooks` before expecting the hook to run. It injects updated guidance when the user changes the Forge mode or Ponytail level.

## Headless Codex planning

When a user must approve a plan, keep the headless planning run read-only. Expose only read-only external tools.

```sh
codex -a never exec -s read-only 'Use Forge. Plan only: <requested change>. Return the complete plan in your final message.'
```

A writable parent can save the returned plan when artifact writes are authorized. After approval, start implementation in the same checkout with `-s workspace-write` and the exact approved scope. An existing grant under [Forge policy](../policy.md#task-isolation-and-planning) can start in a permitted writable environment.

In the [greeter fixture](../sharing.md#exercise-the-workflow-instructions), test the sandbox separately from the planning prompt. Try to open `greet.py` for append without writing bytes. Expect a permission error. After approval, check the expected one-line edit and the test result.

## Session history

For scoped native history, use session and archive records under `~/.codex`.

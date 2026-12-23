# Local Forge artifacts

Save local Forge artifacts under `.forge-artifacts/` in the target checkout. Use `git rev-parse --show-toplevel` from the active checkout or worktree. Outside Git, use the project root. Honor an explicit destination or no-file request. When a task needs supporting evidence or a decision log, keep it with the plan or report it supports.

Use this root for new artifacts. Keep existing files and their links in place. When the user provides a path to an older plan, report, or handoff, read it there.

## Exclude local artifacts in Git

1. Inspect the destination and use `git ls-files -- <path>` to check for tracked files. Use an untracked path. Preserve existing files when choosing a path for a new artifact. Resolve symlinks in the destination and its parents. Write outside the project only when the user explicitly authorizes that destination.
2. For the default root, use `git rev-parse --path-format=absolute --git-path info/exclude` to locate the repository's local exclusion file, including from a linked worktree. Preserve existing entries and add the root-anchored `/.forge-artifacts/` line only if absent. Create the parent and file if needed. Keep tracked ignore files and global exclusions intact.
3. Verify each destination with `git check-ignore -q -- <path>` before writing. Use `git check-ignore -v -- <path>` to diagnose the rule. If exclusion cannot be verified, keep the artifact in chat or use the workflow's permitted fallback. Outside Git, state that no Git exclusion applies.

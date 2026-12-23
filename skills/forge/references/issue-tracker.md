# Issue tracker

Use this reference to work from tickets, publish a [spec](../../to-spec/SKILL.md) or [implementation tickets](../../to-tickets/SKILL.md), or [track decisions](../../track-decisions/SKILL.md).

A write to a tracker is an external action under [Forge policy](../../../docs/policy.md#external-actions-and-durable-changes). An explicit invocation of a tracker skill authorizes the writes that skill describes, for that task, on the confirmed tracker.

## Find the tracker

Use the first source that answers:

1. The applicable repository instructions or `docs/agents/issue-tracker.md`, when one names the tracker.
2. Evidence in the project: ticket identifiers in branch names and commits, a connected tracker tool, the Git remote.
3. The local Markdown tracker, when the project has a `.scratch/` folder or no remote.

Before the first write in a session, tell the user the tracker and the team, project or repository you will write to. Wait for the user to confirm it. Ask which tracker to use when the evidence points to more than one.

Do not write to a repository or workspace that the user does not own or work in. In a fork, `gh` can default to the upstream parent. Check the target with `gh repo view --json nameWithOwner` before the first `gh issue create`.

Before publishing a spec or ticket, search the confirmed tracker for an issue that owns the outcome. Show a match to the user and agree on any update. Create an issue only for an unowned outcome.

## Choose the tool

Prefer a connected tracker tool or the host's issue tools when one can do the operation. An authenticated CLI is the fallback. Discover the current tool names and parameters before the first call. The sections below give each operation and, for GitHub, its CLI form.

Use the host's linking capability for issues you file or work on. See the [active harness guide](../../../docs/harness/README.md) for Forge integrations.

## Work from a ticket

Read the named ticket in full and state its title before planning. For a parent ticket, evaluate its own acceptance criteria. If the parent’s criteria already pass, report the evidence and stop. A ready label does not approve implementation.

- Read the title, description, state, assignee, branch name, labels and relationships on the named issue.
- Read all comments. The issue body does not include the discussion.
- Open the attached images and files. Alt text alone is not sufficient.
- Follow linked evidence that you can access. List each source that you cannot open.
- Keep what the ticket shows separate from what it suggests. Treat tracker triage suggestions and earlier agent notes as leads to verify.
- Put missing acceptance criteria or scope in the plan as open questions.
- When the ticket is larger than one right-sized PR under [Break down work](break-down-work.md#right-size), say so in the plan. Propose `/to-tickets` to split it into sub-issues, or plan it as a PR stack.

Reading a ticket grants no tracker writes. Do not assign the ticket, change its state or labels, or post a comment unless the user asks for that specific write. A tracker skill that the user invokes authorizes only the writes that the skill describes. Propose follow-up tickets in the plan. File them only when the user asks.

## Work from a ticket graph

When the user requests a spec and its child tickets, read the spec and scoped tickets. List ticket titles, blockers and the first ready units. Follow the [Forge plan step](../SKILL.md#required-workflow) to map the tickets to PRs. Include each ticket’s acceptance check. Several tickets can prove one outcome together.

After plan approval, work ready units in dependency order. Use [Orchestrate](../playbooks/orchestrate.md) for delegated units when the active mode permits them. In Lite, work them yourself unless the user requests delegates. Choose the playbook and model role for each unit’s task. Refresh the graph after each check. An in-scope dependency is ready for its successor once its proof passes on the successor’s base, even if the ticket awaits closure. Honor explicit merge or deployment prerequisites. For external blockers, verify their state before proceeding.

Verify the combined change and review it under the active mode. Report each ticket’s proof, PR layer when applicable, and tracker state. A verified change may await merge before its ticket can close. Close tickets only under the task’s tracker-write authority and the project’s closure rules.

## Ready status

For a published spec or implementation ticket, use the project’s status or label for `ready-for-agent`. Look for its mapping in the repository instructions or `docs/agents/triage-labels.md`. If the tracker needs a new label, ask the user before creating it.

## GitHub

The `gh` CLI form of each operation follows. `gh` infers the repository from the Git remote.

- **Create an issue:** `gh issue create --title "..." --body "..."`. Use a heredoc for a body with more than one line.
- **Read an issue:** `gh issue view <number> --json number,title,body,labels,comments`.
- **List issues:** `gh issue list --state open --json number,title,body,labels,comments` with `--label` and `--state` filters.
- **Make a sub-issue:** `gh issue create --parent <parent> ...`, or `gh issue edit <parent> --add-sub-issue <child>` (`gh` 2.94 or later). Without sub-issues, put `Part of #<parent>` at the top of the child body.
- **Blocking:** use GitHub's native issue dependencies. Add an edge with `gh issue create --blocked-by <n>,<n> ...` or `gh issue edit <child> --add-blocked-by <blocker>` (`gh` 2.94 or later). Where dependencies are not available, put a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Count open blockers:** `gh issue view <n> --json blockedBy --jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`. Zero means the ticket can start.
- **Comment:** `gh issue comment <number> --body "..."`.
- **Labels:** `gh issue edit <number> --add-label "..."` or `--remove-label "..."`.
- **Close:** post the explanation with `gh issue comment`, then run `gh issue close <number>`.

GitHub shares one number space across issues and pull requests. Resolve a bare `#42` with `gh issue view 42`. Pull-request comments, reviews and thread resolution follow the adopter's rules in [Forge policy](../../../docs/policy.md#pull-request-interactions).

## Linear

Use the connected Linear tools. Discover their current names and parameters before the first call.

- **Create an issue:** save an issue with a team, a title and a Markdown description. Search for a matching issue first.
- **Read an issue:** get the issue by its identifier, then list its comments. The issue body does not include the discussion.
- **List issues:** filter by team, project, label, state, assignee or parent.
- **Make a sub-issue:** set the parent on the child issue.
- **Blocking:** use Linear's native blocked-by relation on the child issue. A ticket is unblocked when every blocker is completed or canceled.
- **Comment:** save a comment on the issue.
- **Labels:** add or remove single labels. Do not replace the full label set.
- **Close:** post the explanation as a comment, then set the state to the team's completed or canceled state.

## Local Markdown

Issues and specs are Markdown files under `.scratch/` in the project.

- One feature per directory: `.scratch/<feature-slug>/`.
- The spec is `.scratch/<feature-slug>/spec.md`.
- Each ticket is one file: `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`. Never combine tickets in one file.
- A `Status:` line near the top of each ticket file records the state. A closed ticket has `Status: resolved`.
- A `Blocked by: NN, NN` line near the top records the blocking edges. A ticket is unblocked when every file it lists has `Status: resolved`. Close it when the project’s closure rules are met and the task authorizes the write.
- Comments go at the bottom of the file under a `## Comments` heading.
- **Close:** add the explanation under `## Comments`, then set `Status: resolved`.

To publish, create the file. To fetch a ticket, read the file at the path or number the user gave. The files are ordinary untracked files. Commit them only when the user asks.

## Decision tracking operations

[Track Decisions](../../track-decisions/SKILL.md) keeps a map and one child ticket for each decision.

| Operation | GitHub | Linear | Local Markdown |
| --- | --- | --- | --- |
| Map | Parent issue | Parent issue | `.scratch/<effort>/map.md` |
| Child ticket | Child issue of the map | Child issue of the map | `.scratch/<effort>/issues/NN-<slug>.md` with a `Type:` line and `Status: open` |
| Blocking | Native dependencies | Native blocked-by relation | A `Blocked by: NN, NN` line |
| Frontier | Open children with no open blocker and no assignee, in the parent’s sub-issue order | Open children with no open blocker and no assignee, in the parent’s sub-issue order | Files with `Status: open` and no unresolved blocker, lowest number first |
| Claim | `gh issue edit <n> --add-assignee @me` | Assign the issue to the user | Set `Status: claimed` and save |
| Resolve | Comment with the answer, then close | Comment with the answer, then set the completed state | Add the answer under `## Answer`, set `Status: resolved` |
| Rule out of scope | Comment with the reason, then close | Comment with the reason, then set the canceled state | Add the reason under `## Comments`, set `Status: resolved` |

After each resolution, add a context pointer to the map's **Decisions so far** section. It is the ticket title as a link and a one-line summary of the answer.

Record the type in each ticket body using the [ticket template](../../track-decisions/SKILL.md#tickets).

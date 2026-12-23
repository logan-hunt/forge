# Break down work

Split work so that each ticket ships one finished behavior in one reviewable PR. Aim for part of the system completely done, not all of the system partly done.

## Right size

A ticket is the right size when all of these are true:

- It delivers one behavior that a user, an operator or an external system can observe.
- It fits in one PR and one fresh context window. Aim for about 500 changed lines or fewer, excluding tests, generated files and lockfiles. This is a guide, not a limit.
- A reviewer can reject it without rejecting its neighbors.
- Its proof can run without waiting for its siblings.

Split a ticket when it has more than one outcome, role, workflow branch or quality level, when its title needs "and", or when it builds a container and all of its parts together.

Do not split a ticket that already fits. Fold setup, configuration, scaffolding and documentation into the ticket whose behavior needs them. A ticket that only specifies a solution detail, and that a reviewer cannot judge alone, belongs inside a neighbor.

## Method

1. Restate the parent: who gets value, what they can do, and why the current ticket is too large.
2. List its variations: paths, roles, data shapes, business rules, interfaces and quality levels.
3. Choose the first slice: the thinnest version that runs end to end on the real path.
4. Give each remaining variation its own ticket, blocked only by the tickets that really gate it.
5. Check every ticket against [Right size](#right-size) and the [red flags](#red-flags).

## Splitting patterns

Try these in order. Use the first one that gives slices of similar size or exposes work you can drop.

1. **Walking skeleton.** For a new surface or path with several parallel parts, such as header actions, form fields, table columns, filters or menu items, the first ticket builds the container with zero parts on the real path. Each later ticket adds one part with the service layer it needs, blocked only by the skeleton. Example: a new page whose header has four actions becomes "page shell with an empty header", then four "add action X and its service call" tickets that can run in parallel. State how the skeleton ships safely: behind a flag, on an unlinked route or as internal-only, as the project's policy allows. Skip this pattern when the feature already exists end to end or the ticket has only one part.
2. **Workflow steps.** Build a thin path through the whole workflow first. Add the middle steps and branches later.
3. **Operations.** Separate create, read, update and delete. Read usually comes first.
4. **Business-rule variations.** Support one rule first. Each other rule becomes a ticket.
5. **Data variations.** Support one data type, format or subset first. Add the others later.
6. **Interface or input method.** Use the simplest interface first. Add richer controls, channels or devices later.
7. **Simple, then complex.** Build the core case. Each complication becomes a ticket.
8. **Defer quality.** Make it work, then make it fast, scale or polish it in later tickets.
9. **Spike.** When an unknown blocks every split, create a time-boxed investigation that ends in a decision. Then split again with what you learned.

A wide refactor uses expand and contract instead. See [to-tickets](../../to-tickets/SKILL.md#3-draft-vertical-slices).

## Choose between splits

- Prefer the split that lets the user drop or postpone at least one ticket.
- Prefer slices of similar size when their value is similar.
- Prefer the slice that proves the riskiest integration first.

## Horizontal tickets

A ticket for one layer, such as a migration, a dependency upgrade, test harness setup or a prefactor, is allowed only when all of these are true:

- It names the vertical ticket that it unblocks.
- It leaves the codebase deployable.
- It has an observable check.
- It is smaller as its own ticket than inside the vertical ticket.
- It adds no unused abstraction.

## Red flags

- Tickets split by layer: database, API, UI.
- Tickets split by activity: design, code, test, document.
- Every ticket must finish before any ticket can be tested.
- A spike for every ticket.
- Acceptance criteria such as "works" or "is fast" with no observable detail.
- Tickets so small that each one only specifies a solution detail.

Sources: Matt Pocock's `to-tickets`, obra/superpowers `writing-plans` (task right-sizing), citypaul `story-splitting` and `planning`, and Richard Lawrence's Humanizing Work splitting patterns.

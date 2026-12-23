# Review the change

Use the active Forge mode. Lite self-reviews. Standard and Max use a separate `review` worker, preferring another available provider. Every reviewer, including a Lite self-review, applies the [review-change](../../review-change/SKILL.md) skill. A CI reviewer applies that same file, so the author's review and the CI review use one standard. Follow [Forge policy](../../../docs/policy.md) for authorization and [the host adapter](../../../docs/harness/README.md) for mechanics.

## First pass

Give the reviewer the approved behavior, latest revision, expected proof and comparison base. Include the output of each check that repository instructions require before review for this kind of change, for example a design-system report for a UI change. For a stack, name the layer under review. Include committed, staged, unstaged and new files that belong to the task. Identify unrelated working-tree changes so they stay outside the review.

The reviewer follows [review-change](../../review-change/SKILL.md) for what to read, what to check and what evidence a finding needs. Name its inputs in the brief when they differ from its defaults. Scores do not establish correctness.

The parent verifies material claims and records each finding as fixed, rejected with a reason, or unresolved. Preserve human decisions and scope. Return material changes to the user under Forge policy. PR comments and submitted reviews follow the adopter's rules and authorization.

## Follow-up passes

Give a fresh reviewer the previous findings, fixed/rejected decisions, relevant verification and the fix diff. In Lite, self-review that same evidence. Check that fixes address the findings and introduce no regression. Expand beyond that scope only for a concrete new risk exposed by the fixes, and explain the expansion.

Stop when actionable findings are resolved or explicitly rejected and relevant checks pass. Report unresolved risks rather than repeatedly asking for another full audit. Ask before a fourth review round. An explicitly invoked Council uses its own panel and round rules.

---
name: refine-comments
description: Review source comments. Delete unproven claims and narration. Flag comments that defend shortcuts in our code. Return findings on review, or edit comments on an approved cleanup. Use for /refine-comments.
disable-model-invocation: true
---

# Refine Comments

Use the caller’s files or diff. Otherwise inspect the current task diff against its verified base, including relevant working-tree changes. Preserve unrelated files.

## Review

When a second reader would help and the active mode permits it, resolve the `review` role. Give the delegate the scoped files or diff and this skill’s absolute path. Ask it to apply the criteria below, read relevant callers, and return findings with file locations and evidence. The reader works read-only. The parent makes any approved edits.

A comment stays only when evidence shows it is true today and the code cannot say it. Read the nearby code first. For a claim the code does not make obvious, trace the named symbol or call, or run [why](../why/SKILL.md). When the evidence does not prove the comment, delete it. Investigate before you delete. Do not delete first and reconstruct the reason later.

A proven comment stays without a finding when it is one of these:

- Legal or license text.
- A doc comment that defines a public API contract.
- Behavior forced by an external dependency, platform, vendor or protocol that we cannot change.

A comment that explains a surprise or defends a shortcut in our own code is a finding against the code. Words such as `for now`, `workaround`, `hack`, `temporary`, `IMPORTANT` or `do not remove`, or a long justification, mark it. Report the code it defends and the root-cause fix: a rename, a type, a test or a structural change. Do not shorten the comment into a smaller excuse. Delete it when the evidence does not prove it. Keep a proven one until the code fix lands.

For a proven constraint on our own code, offer the cheapest type, test or lint that enforces it. When the user approves the offer, encode the constraint. Then delete the comment. Otherwise keep the comment and report the constraint as unenforced.

Delete narration, stale explanations, banners and commented-out code.

## Improve within scope

A clearer name or a small local simplification may make a comment unnecessary. Keep architectural changes and behavior changes outside the cleanup. Report broader improvements separately.

Inspect lint and TypeScript suppressions against the actual rule and code. Delete one only when the cause is fixed or the suppression is proven obsolete. An unresolved correctness suppression is a finding, not permission to break the build.

Follow the repository's source-comment conventions. Never invent a rationale for a comment.

## Check and report

For an authorized cleanup, run the relevant formatting and checks and inspect the final diff. A review-only request returns findings without changing files. Report substantive deletions, findings against code, unenforced constraints and any remaining correctness issues. Publication follows the task’s normal policy.

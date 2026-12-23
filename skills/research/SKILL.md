---
name: research
description: Conduct substantive project research, save cited Markdown and HTML reports in the project's local Forge artifacts, and present them through the active host. Use for research requests or substantial investigations; not routine factual lookups. Honor explicit no-file requests.
---

# Research

Use the [Forge investigation playbook](../forge/playbooks/investigation.md) for the investigation itself. Keep the researched code, instructions and external services unchanged. The standing research workflow authorizes only its local evidence artifacts and repository-local Git exclusion; an explicit analysis-only/no-write instruction overrides that permission and keeps findings in conversation.

## Keep findings with the project

- Follow [Local Forge artifacts](../forge/references/local-artifacts.md) to locate the target project and verify the local exclusion before writing.
- Save substantive findings as `findings.md` and a standalone `report.html` under `.forge-artifacts/research/YYYY-MM-DD-topic/`, using the user's local date and a descriptive slug. Markdown is the readable source copy; HTML presents the same findings and citations. Reuse the directory when continuing the same investigation; otherwise choose a distinct name. Preserve existing artifacts. Do not create a worktree solely to store research.
- Include the question and scope, concise findings, exact source locations or links, evidence versus hypotheses, relevant limitations and recommended next steps. Keep raw logs and sensitive data out unless needed and authorized. Add supporting files only when they materially help verify the conclusions.
- Link the saved findings in the response and summarize the answer. Research artifacts are not an implementation, checkpoint commit or publication request.

## Present the report

Use a concise report with evidence links. Add charts or expandable details when they help. Keep the Markdown and HTML findings consistent.

Build `report.html` from `findings.md` with the shared [builder](../../tools/research-report/build.py) using `python3 <forge-root>/tools/research-report/build.py <research-folder>`. The self-contained [template](../../tools/research-report/template.html) supports inline and standalone reading. Rebuild after every change to `findings.md` so both copies agree.

For a chart or other markup that Markdown cannot express, save it as an `.html` fragment in the research folder and put `<!-- include: name.html -->` on its own line in `findings.md`. The template styles `.hbar` bar rows and `.legend`. Do not write a one-off build script; when a report needs something the template lacks, extend the template. Fragments use inline styles and any needed scripts, with no required CDN assets or remote fetches, and escaped source excerpts. Evidence links may open their original sources.

Follow [saved HTML delivery](../../docs/harness/README.md#present-saved-html). Link both files and summarize the findings briefly.

For explicit analysis-only/no-file requests, skip filesystem writes and Git exclusions; render HTML from memory when permitted. Honor requests for plain text or for a report without visuals.

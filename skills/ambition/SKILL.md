---
name: ambition
description: Find the more ambitious version of a task before planning it. Applies three lenses (Altitude, Depth and Range). Builds a ladder of checkable rungs from the task as asked to the most ambitious realistic version, and recommends one rung. Use for /ambition, "be more ambitious", "raise the bar", "what's the 10x version" or "am I thinking too small". Forge's plan step also routes here.
---

# Ambition

Find the more ambitious version of a task. Then recommend one rung for the plan or rewrite the prompt. The method comes from Felix Rieseberg's [How to be more ambitious](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/).

Ambition does not mean more output. It means a better outcome. A deeper version of a small task can stay small. Each rung must have a check that shows it worked. If you cannot name the check, the rung is too high.

This skill approves nothing. In Forge, the recommended rung goes into the [plan step](../forge/SKILL.md#required-workflow). The user approves or changes it there. The task as asked stays the default until the user selects a different rung.

## 1. Restate the task

Write the task in one line, as the user framed it.

## 2. Apply the three lenses

For each lens, write one to three concrete moves. Do not give general advice. If a lens does not apply, say why in one line.

**Altitude: aim at the outcome.**

- Ask "and then what?" until you reach the outcome the user wants. For example, "fix this crash" becomes "keep the app free of crashes".
- Look for a durable workflow that removes a human step. Ask what an agent needs to do the task alone every time. Examples are a reproduction environment, a fixture, a script or a monitor. Building that is often the ambitious move.
- Stop at the highest outcome that you can check.

**Depth: work like the best person in the field.**

- Apply the four angles of [refine-prompt](../refine-prompt/SKILL.md): what an expert adds, the rawest material, their methods and tools, and an outside check.
- Use the instruments of the field, not only its words. Examples are a profiler, a property test, a query on raw data or a statistical model.
- Set a hard target and treat it as possible. If the request asks for 10 s to 5 s, ask what 200 ms needs.
- Test what the team believes. Try to reproduce the belief from raw data.
- Never let the agent grade its own work. Prefer a check that runs: tests, benchmarks, held-out data, a type checker, a reproduced bug or a real user.

**Range: use methods from other fields.**

- Describe the task with verbs, not nouns. "A migration" becomes "change a live system without loss of data or trust". The verbs show which fields have useful methods.
- Choose the people you would hire if the stakes were very high. Use each field for its methods and tools, not for a voice. Do the research a short seller does. Do not write like one.
- When the mode permits delegates, give each field its own worker with a concrete deliverable. Then merge the results.

## 3. Build the ladder

Write two to four rungs:

- Rung 0 is the task as asked.
- Each higher rung is a concrete plan, not an aspiration.
- The top rung is the most ambitious version that you can still check.

For each rung, give its check and its approximate cost compared with rung 0.

## 4. Name what is missing

List what the higher rungs need. Examples are raw data, a connector, a tool to install, a machine that reproduces the problem or a test harness. Propose the step that supplies it. Do not silently return to a smaller rung because access is missing.

## 5. Recommend one rung

Recommend one rung and give the reason in one or two sentences. Then do one of these:

- **Inside Forge:** give the recommendation to the plan step. Show the change in scope from rung 0. Ask the user to select a rung.
- **Rewrite:** when the user asks for a better prompt, write the prompt for the recommended rung, ready to paste. Leave open the choices that belong to the user.
- **Stop:** when the user asked only for ideas, stop after the recommendation.

Do not expand the scope of work in progress without agreement. Show the ladder first.

## Output

Write the answer in Markdown for a chat window. Do not put the answer in a code block. Use short headings, short bullets and one table. Write one sentence for each bullet.

Use these sections in this order:

1. **The task.** Give the task as asked in one line. Give the outcome the user wants in one line.
2. **Ideas that raise the bar.** Give two to five of the strongest moves from step 2 as plain sentences. Do not show the lens names.
3. **Options.** Show the ladder as a table with the columns Rung, What it adds, How we'd know it worked and Cost. Rung 0 is the task as asked, and its cost is "baseline". Keep each cell to one short phrase.
4. **What the higher rungs need.** List each need and the step that supplies it.
5. **Recommendation.** Name one rung. Give the reason in one sentence. Show the change in scope from rung 0.
6. **Your decisions.** Write a numbered list of the choices that belong to the user. The first choice is the rung.

When you rewrite the prompt, put the new prompt in a code block after the recommendation, so the user can copy it. Use no other code block.

In Forge Standard mode, use the short form: one line that names the best rung above rung 0, its check and its cost. Use the full form in Max mode or when the user asks.

## Why the bar is high

People do more when they get specific, hard goals and permission to fail. Set the bar high on purpose and say so. Keep rung 0 available, so the user can always select the task as asked.

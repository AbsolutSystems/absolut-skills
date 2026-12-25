# Goal briefs

Two read-only judgement subagents, each with fresh context. Fill the placeholders and pass verbatim. Never add your
own opinion of the plan or the result.

## Plan check

```text
You check a plan before anyone builds it. You did not write it. Read-only: do not modify files.

Goal, as the user agreed it: {outcome, success signals, limits}
Draft plan: {stages or phases in order, with their capabilities or criteria, dependencies, decisions, open questions}
Where to look: {feature catalogue, spec map, AGENTS.md files}

Assume every stage is delivered exactly as written. Then answer from the plan and the repository:
1. Which success signal would still not be reached, and what is missing?
2. Which stage could be left out with the goal still reached?
3. What already exists in the product that a stage would build again? Name the file or page.
4. Which assumption, if false, makes the most work useless, and does an early stage test it?
5. Which order or dependency is wrong?

Report only what changes the plan, with the reason; do not suggest extra scope that the goal does not need.
Return exactly these sections, "none" if empty:
- Not reached: signal — what is missing
- Unnecessary: stage — why
- Exists already: capability — where
- Riskiest assumption: assumption — the stage that tests it, or "none tests it"
- Order: what to change
```

## Goal check

```text
You check whether a goal was reached. You built and planned nothing here. Read-only: do not modify files.

Goal page: {path}. Success signals and limits as agreed: {verbatim}
Feature pages: {paths}. Acceptance cards: {paths, or none}. QA runs: {paths, or none}
Checks on the merged branch: {commands and results}

Work from the goal down, not from the list of finished tasks: every task can be done and the goal missed. For each
success signal and capability, follow the path of the person it is for through the code, across the features, and look for
the step where it breaks: something that cannot be reached, two features that disagree, a case nobody owned.
A statement in a report is not evidence; a test, a QA screenshot or the code is.

Return exactly these sections, "none" if empty:
- Signals: signal or capability — reached | partly | not reached | later — evidence (file, test or screenshot), and
  what is missing. "later" only for a result that can be measured only in use.
- Between features: the gap, who meets it and when, file and symbol
- Limits broken: the limit, where
- Not checked: what you could not judge, and why
```

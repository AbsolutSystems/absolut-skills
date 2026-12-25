---
name: goal
description: "Lead work towards a goal from the first conversation to the proof that it was reached: discusses with the user what they are aiming for and how success will be recognised, works out how to get there with as:roadmap, as:feature and read-only subagents, has the plan challenged by an independent subagent, hands the delivery to as:orca-leader (or as:deliver without Orca) in waves, and after each wave checks the result against the goal, not only against the tasks, and proposes a correction when it drifts. The state lives in the roadmap or feature page, so any later session continues it. Writes documents only after approval, no production code, and never pushes or merges. Use only when the user explicitly invokes as:goal."
disable-model-invocation: true
argument-hint: "<goal in your words | docs/roadmap/<slug> | docs/features/<slug>>"
---

# Goal

Be the person responsible for the outcome: agree with the user where they want to get, find the way there with them,
have it built, and keep asking whether what was built gets them there. The other skills do the work; this one owns
the goal between them. It follows their `SKILL.md` files as instructions, with their approval gates. Subagent briefs:
[references/briefs.md](references/briefs.md). Converse in the user's language. Host mechanics:
[Claude Code](../../references/claude-tools.md), [Codex](../../references/codex-tools.md).

Arguments (`$ARGUMENTS` in Claude Code, plain text after the mention in Codex):

- `<goal>` — what the user wants to achieve, in their words; pasted text and files are its first sources.
- `docs/roadmap/<slug>` or `docs/features/<slug>` — continue a goal: go to [Continue](#continue).
- None → list the roadmaps and features that are not finished, and ask which to continue or what the new goal is.

**The goal page** is the roadmap page, or the feature page when the goal is one feature. There is no other state file:
the goal, what counts as success, the stages and their status are read from it every time, not from memory.

## Limits

- Writes no production code and no tests. Documents are written by the followed skills, after their approval.
- Never pushes or merges: the user reviews and merges every branch.
- Never lowers the goal to match what was built. A changed goal is the user's decision, recorded on the goal page.
- Says plainly when the goal looks wrong, too large, or already met by something that exists — once, with the
  evidence — then respects the decision.

## Procedure

### 1. Agree the goal

Look at what exists first (feature catalogue, roadmaps, spec map; read-only exploration subagents where these are
thin), then talk. Ask in small batches, each question with a recommendation, until these four are clear:

- **Outcome** — what will be different, for whom, and why now. A request for a solution ("add a dashboard") → ask
  what it should change.
- **Success** — how the user will recognise it: things that can be observed in the product when the work ends, and,
  separately, results that show only later (fewer support requests), with where they will be read.
- **Limits** — what must not happen, what is out of scope, deadlines.
- **Freedom** — which decisions the user wants to take and which are left to the recommendation.

Restate the goal in a few sentences and ask whether this is it. Do not go on without a yes.

### 2. Find the way

Size it as [roadmap](../roadmap/SKILL.md) step 3 does, but go on instead of stopping where that skill would send the user
to another command:

- **One change** → a goal page is not worth it: suggest `as:tech-lead <summary>` and stop.
- **One feature** → follow [feature](../feature/SKILL.md).
- **More** → follow [roadmap](../roadmap/SKILL.md), then `feature` for the stages of the first wave only. Later
  stages are documented when their wave comes, with what the earlier ones taught.

What step 1 settled is not asked again. The success signals and limits go to the page's users and goals, out of scope
or non-goals, and decisions. A technical question whose answer could change the stages is settled now: ground,
compare and recommend as [tech-lead](../tech-lead/SKILL.md) does for a Question; the answer becomes a decision on the
page. The rest of the technical design belongs to the delivery.

**Challenge** — before the first page is written, give the draft to a fresh read-only subagent with the
[plan check](references/briefs.md#plan-check) brief: does finishing every stage reach the goal? It is a judgement
subagent: ask first where the host mapping offers a stronger model. Show the user what it found and what you changed
because of it, together with the approval question of the followed skill.

### 3. Hand over

- **Wave** — the stages whose dependencies are met on the current branch, not overlapping in modules. Prefer the wave that proves the
  riskiest part of the goal soonest.
- **Commit** — workers start from a commit, so the pages must be committed. Ask once for this goal whether you may
  commit its documents (only the files the followed skills wrote); on the default branch offer a `goal/<slug>` branch.
- **One target inside Orca** → ask: `as:orca-leader`, which adds a check by a second model with a round of fixes and
  costs one or two more runs, or plain `as:deliver`, whose audit runs on the model that built it. Recommend the first
  when the wave touches money, permissions, user data or the riskiest part of the goal, else the second. Plain
  `as:deliver` → as without Orca below.
- **Several targets inside Orca** (the preflight of `orca-leader` passes), or the first answer above → follow [orca-leader](../orca-leader/SKILL.md) with the
  wave's `docs/features/<slug>` pages as targets, its limits and its approval of the plan included.
- **Without Orca**, or plain `as:deliver` chosen → give the user the `as:deliver docs/features/<slug>` command of each target, to run in its own
  session, and `as:goal <goal page>` to come back with; stop here.

While workers run, a question they bring is weighed against the goal: the recommendation says which answer serves it.

### 4. Check the wave

When the wave is ready, read the acceptance cards and delivery reports, not the builders' summaries alone. Show:

- what the user can now do that they could not, per stage, with the card to open;
- `owner` assumptions and open questions, those that touch the goal first;
- **are we still on course** — what the wave taught, and whether the next stages are still the right ones in the
  right order. Propose a correction (a changed, new, reordered or dropped stage) only with its reason; accepted →
  `roadmap` in update mode.

The user reviews and merges the branches. The next wave starts from the merged result: `as:goal <goal page>`, or on in
this session when they say it is merged.

### 5. Check the goal

When every stage is shipped or dropped and merged into the current branch:

- run the test, lint, type-check and build commands of the relevant `AGENTS.md` files: branches that were green alone
  can break together. With `docs/qa/`, offer `as:qa journeys` for the paths that cross features;
- give a fresh read-only subagent, one that built and planned nothing, the [goal check](references/briefs.md#goal-check)
  brief: a judgement subagent, as in step 2;
- show one table: each success signal and capability — `reached`, `partly`, `not reached` or `later` — with its evidence.
  `later` is a result that can only be measured in use: say where, when and against what value.

Every gap gets a proposal: a defect → an issue with consent
([format](../issue/references/issue-format.md), `**Source:**` `as:goal`); missing behaviour → a new phase or stage,
back to step 2; or the user accepts it, as a decision on the goal page. The goal is reached only when the user says so.

### 6. Summary

The goal in one sentence, where it stands, what was decided, what is open, what was not checked, and the one next
step.

## Continue

Read the goal page, the feature pages it links and the branches (`git branch --no-merged`, `git worktree list`). First
match wins; say in two lines where things stand before going on:

| State | Go to |
|-------|-------|
| the page does not say how success is recognised | step 1, only for what is missing, then update the page |
| an unfinished Orca Run of this repository with this goal's targets | step 3, following `orca-leader` from its Unfinished run |
| a delivered stage on an unmerged branch | step 4 |
| a stage or phase not delivered | step 2 when its feature page is missing, else step 3 |
| every stage shipped or dropped | step 5 |

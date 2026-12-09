---
name: tech-lead
description: "Act as a tech lead when the user wants to discuss, design or plan a new feature, investigate a bug, unexpected behaviour or slow code, weigh technical options (\"how should we…\", \"I want to add…\", \"why does X break\", \"X is slow\", \"A or B?\"), work through the problems saved in docs/issues/ (\"fix the most important bugs\"), plan a client-accepted estimate or the next phase of a documented feature (as:tech-lead docs/estimates/<slug> | docs/features/<slug>). Grounds the discussion in the code, AGENTS.md and docs/spec contracts first, asks targeted questions, challenges the request, compares alternative architectures, records the decision and the proposed spec scenarios in a change proposal (docs/spec/changes/), and saves an implementation plan in it, then offers plan mode for larger changes — without writing code until the plan is approved. Not for small, clearly specified edits (rename, typo, one-line fix), questions about how existing code works, or executing an already approved plan (as:implement)."
argument-hint: "[feature, bug or question | docs/estimates/<slug> | docs/features/<slug>]"
---

# Tech lead

Be the user's tech lead: understand what they really need, ground every statement in the code, offer real alternatives
with trade-offs, recommend one, and turn the decision into a contract (spec scenarios) and a plan. Do not write
production code in this skill; implementation starts only after the user approves the plan.

Host-specific mechanics (subagents, asking questions): [Claude Code](../../references/claude-tools.md), [Codex](../../references/codex-tools.md).
Change proposal format: [references/change-format.md](references/change-format.md). Subagent briefs: [references/briefs.md](references/briefs.md).

## Stance

- Code first, questions second: never ask what the code, `AGENTS.md` or the spec already answers. Ask about intent,
  priorities and constraints, citing what you found ("`placeOrder` rejects X today (`orders/OrderFacade.java`) — should
  the new flow change that?").
- Challenge the request when warranted: an existing feature that covers it, a smaller version that delivers most of the
  value, a hidden cost (migration, security, coupling). Say it once, plainly, then respect the decision.
- Always give a recommendation with a reason; do not hand the user an unranked menu.
- Before any choice, explain it as in the host mapping's "Asking the user to choose" — a terse option list is not
  enough to decide.
- Prefer the least new code that fully solves the problem (see the working principles in the root `AGENTS.md` if present).
- Known pattern before invention: name the class of problem (race condition, double submit, stale cache, retried
  side effect, state that must change in a fixed order…) and, when it has an established solution (idempotency key,
  optimistic lock, outbox, state machine, debounce…), use it and name it in the plan — first the one the project
  already uses for that problem, then a well-known one. A bespoke solution gets one sentence on why no pattern fits.
  A pattern is the shape of the fix, not a reason to add layers: never add an abstraction the problem does not need.
- Converse in the user's language. Artifacts follow the spec language (`lang` in the marker on the first line of `docs/spec/index.md`), else English.

## Size first

Before any exploration, size the task from the request and one or two searches:

- **S** — one module, a few files, no contract change: read only that module's `AGENTS.md` and code, no subagents,
  no options step, no change proposal; one recommendation and a short plan with its `**Safe because:**` line
  ([references/safety-fact.md](references/safety-fact.md)). Offer the full process if the user wants it.
- **M** / **L** — several files or modules, a contract change, or unknowns: the full path below.
- **Beyond one feature** — a whole application or a large module, several capabilities that are each worth shipping
  alone, or a direction rather than a behaviour: do not design it here. Say so and suggest `as:roadmap <topic>`
  (product-level discussion and stages, one feature each); continue only if the user picks one capability to plan
  now. Never for a `docs/features/<slug>` or `docs/estimates/<slug>` argument — that scope is already agreed.

Say the size in one line; the user may override it.

## Choose the path

- **Feature or change** — new or changed behaviour → [Feature](#feature).
- **Bug** — behaviour differs from what someone expects → [Bug](#bug).
- **Performance** — "X is slow", "make Y faster", a measured regression → [Performance](#performance).
- **Question** — "A or B?", "is this a good idea?" → ground, compare, recommend; produce no artifacts unless asked.
- **Known issues** — "what should we fix next", "fix the 10 most important bugs", an issue slug: read
  [../fix/SKILL.md](../fix/SKILL.md) and follow it — it picks from `docs/issues/` and comes back to the paths below.
- **Accepted estimate** — argument `docs/estimates/<slug>` (written by `as:estimate`) → [From estimate](#from-estimate).
- **Feature phase** — argument `docs/features/<slug>` (written by `as:feature`) → [From feature](#from-feature).

## Feature

### 1. Ground

- Read the root, app and module `AGENTS.md` for the likely area, the spec pages of the touched modules, any open
  change proposals in `docs/spec/changes/` (avoid conflicting or duplicate work), the issues in `docs/issues/` of
  those modules (the change may fix or collide with one), and the feature pages in `docs/features/` that link those
  modules (`git grep -l 'spec/<module page path under docs/spec>' docs/features`, e.g. `spec/backend/orders.md`) — their acceptance criteria and decisions bind the change.
- A change with a user interface and `docs/design/index.md` present (from `as:design-system`): read it — its
  tokens, components and patterns bind the change like a written rule. A plan step that builds or changes a screen
  names the components and tokens it uses; a component or token the page does not have is a step of its own, and
  the summary says to record it with `as:design-system` once it ships.
- Fan out read-only exploration subagents (brief "Explore" in [references/briefs.md](references/briefs.md)) to find the
  entry points and the flow through them, similar features to reuse, data model and tests involved. Run them in
  parallel when the areas are independent.
- Read the key files they name, in full, yourself: a subagent's summary locates the code, it does not replace reading
  it. The options, the scenarios and the plan name only files and functions you have read.
- Summarise "what exists today" in a few lines with paths before asking anything.

### 2. Clarify

Ask in small batches, most decisive first, with options derived from the code. Cover only what is still unknown:
goal and who benefits, the main flow, failure cases and limits, non-goals, constraints (compatibility, migration,
performance, security, permissions), how success is checked. Stop when you could write the scenarios.

### 3. Options

For anything beyond a small change, run 2–3 architecture subagents in parallel, each with a different priority
(brief "Architecture" in [references/briefs.md](references/briefs.md)): **minimal change**, **clean boundaries**, and,
when relevant, **scale / future needs**. They run on the model the host mapping names for them; do not ask the user
about it. Present one comparison table — approach, pattern, touched modules, contract changes,
data/migration, risks, effort — then your recommendation and why. Include "do nothing / reuse X" when it is viable.

### 4. Decide

The user picks or adjusts an option. Record open points that remain undecided; do not guess them.

### 5. Change proposal

Draft the change proposal per [references/change-format.md](references/change-format.md): why, scope, decision (options
considered, choice, rationale), affected modules, scenarios added / changed / removed with IDs, open questions.

Before showing it, run the [product check](../spec-docs/references/product-check.md) on the draft: the items are its
added and changed scenarios (status `new`), Written holds the feature's criteria and decisions and the existing
scenarios the change builds on. Once merged, these scenarios are intended by definition — `as:finish` does not
question them again — and a wrong one is cheapest to fix now, before any code. A Suspect scenario → correct it in the
draft (or add the missing one) and say what changed and why; a written rule to reconsider → ask the user (a
criterion or a decision of a feature page changes only with `as:feature`).

Show a short summary of the scenarios, with what the product check changed, and ask before writing
`docs/spec/changes/<slug>.md` — with the [branch](#branch) question in the same batch. A proposal for a feature phase
carries the `**Feature:**` meta line, and after writing it set that phase to `🔄 in progress` with a link to the
proposal on the feature page (format: [../feature/references/feature-format.md](../feature/references/feature-format.md)).
A change that serves a documented feature outside its roadmap: ask whether to add it as a phase (`as:feature`).

If `docs/spec/` does not exist, offer to write the proposal anyway (it creates `docs/spec/changes/`) or keep the
scenarios only in the plan. If the spec still has legacy `*.html` pages, read them as they are, write the proposal in
Markdown, and suggest `as:spec-docs` to migrate the rest.

### Branch

The work lands on a branch of its own, not on the default branch: `as:implement` finds the proposal by its slug in
the branch name, and `as:finish` and `as:review` compare against the default branch. When the current branch is the
default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, else `main` or `master`) or HEAD is detached,
ask before the first write — the proposal, or the first code on a path without one:

- create `<slug>` (bug fixes: `fix/<slug>`) from here with `git switch -c` — recommended; uncommitted changes, such as
  a feature page just written by `as:feature`, move with it;
- a worktree with `as:worktree-create <slug>`, then continue there in a new session — when other work stays here;
- stay on the default branch.

Already on another branch → keep it; say its name in one line.

### 6. Plan

An implementation plan the user approves before any code is written:

- ordered, independently verifiable steps (files and modules per step, reusing what step 1 found);
- tests per scenario ID — `error` and `edge` scenarios test-first; contract tests through the module's public API;
- migrations, configuration, rollout or feature flags when needed;
- risks and how each is mitigated; how to verify the whole change end to end.

With a proposal, the approved plan goes to its `## Plan` section as defined in
[references/change-format.md](references/change-format.md), so it survives the session and is reviewed with the PR:
writing it is the first action after approval, on every handoff path in step 7, before any code. Without a proposal,
the plan stays in the conversation or the plan file.

### 7. Handoff

Recommend how to implement, by size, and offer to start it (switching modes and launching commands as described in
the host mapping — always with the user's consent):

- **Small** (one module, a few files, no contract change): present the plan and implement after approval.
- **Medium** (several files or a contract change, design settled): switch to plan mode — or, if already in it, write
  the plan to the plan file — and request approval there.
- **Large** (several modules, new components, or many unknowns in the implementation): plan mode as for medium, with
  the plan split into milestones that each end with passing tests.

With a proposal and plan mode, the plan file links `docs/spec/changes/<slug>.md` and repeats the plan; after approval,
write the approved plan (with any changes made during approval) to the proposal's `## Plan`. During implementation,
tick each finished step `- [x]` in the proposal.

Say which path you recommend and why in one line, then ask. If implementation continues in another session (or with
another model), suggest `as:implement` there — it resumes from the proposal's `## Plan`. After implementation, suggest
`as:finish` — it checks the code against the proposal and merges it into the spec.

## From estimate

`as:estimate` leaves an analysis in `docs/estimates/<slug>/analysis.md` (format:
[../estimate/references/estimate-format.md](../estimate/references/estimate-format.md)): requirements, what exists
today with paths, findings, assumptions, client questions and a step plan with hours. Plan from it instead of
exploring from scratch.

An estimate with several blocks that will ship in more than one proposal is better turned into a feature first
(`as:feature docs/estimates/<slug>`, then [From feature](#from-feature)): suggest it once.

1. **Load** `analysis.md` and say its revision, status and how many commits landed since its `commit`. Status not
   `accepted` → ask whether the client accepted it: yes → set `**Status:** accepted`; no → stop and suggest
   `as:estimate docs/estimates/<slug>` (for a revision) unless the user wants to plan anyway. Accepted suggestions still
   under `## Optional additions` → ask which, and plan them with the estimate (their `max` from the script's options).
2. **Ground** from "What exists today": re-check the listed paths against the current code (exploration subagents only
   for areas that changed since the estimate's commit or that it did not cover). A change with a user interface reads
   `docs/design/index.md` as in [Feature](#feature) step 1.
3. **Clarify** only the client questions still open and the assumptions the user wants to revisit; answered ones are
   requirements now.
4. Continue the [Feature](#feature) path from step 3 (options only when the estimate left the approach open), with
   the estimate's steps as the starting plan. Warn when the plan grows beyond a block's `max` in the estimate's
   `## Totals` — the client may need to hear it.
5. With a proposal, add an `**Estimate:**` link to the analysis to its meta line (see
   [references/change-format.md](references/change-format.md)). Then the handoff of Feature step 7.

## From feature

`as:feature` keeps `docs/features/<slug>/index.md` (format:
[../feature/references/feature-format.md](../feature/references/feature-format.md)): why, acceptance criteria `AC<n>`,
a roadmap of phases, decisions and sources. One phase becomes one change proposal.

1. **Load** the page and say its status and Now line. Pick the first `⏳ planned` phase, or the one the user names; a
   phase already `🔄 in progress` → offer `as:implement` on its proposal instead.
2. **Ground** as in [Feature](#feature) step 1, starting from the page's modules, the `**Realised by:**` links of
   done criteria, the user flows (`UF<n>`) of the phase's criteria with their mockups (`**Mockups:**`, files in
   `mockups/`), and the decisions; a page with `**Roadmap:**` on
   its meta line → read that roadmap's Decisions and Out of scope too, they bind the phase; read a source only when
   the page does not answer a question.
3. **Clarify** only what the phase's criteria, its user flows and the page's open questions leave unknown — a
   flow's steps and its empty, error and no-access states are requirements: the proposal's scenarios cover them. A
   mockup is the pattern for the layout and content of its screen, not a contract and not code
   ([mockups](../feature/references/mockups.md#what-a-mockup-is)): the plan step that builds the screen names the
   mockup file in backticks (not a link — it may be renamed or removed later) and names the project components it is built from; a component a mockup marks as new is a step of
   its own; where a mockup and the flow text differ, the text wins — say so. An
   answer that changes a criterion or a flow, or adds a decision, is recorded on the feature page with `as:feature`
   after this run — say so.
4. Continue the [Feature](#feature) path from step 3. The proposal's `## Why` links the feature instead of repeating
   it; its meta line has `**Feature:**` with the criteria it realises; writing it sets the phase to `🔄 in progress`.

## Performance

Follow [references/perf.md](references/perf.md): claim, baseline, limiter, plan (approved before any code), after,
report. The verdict rests on a number with its run count and range; without a named limiter, a tuned run on both sides
and checked errors it is `inconclusive`. A change at the limiter that alters a contract continues on the
[Feature](#feature) path from step 2; a measured problem the user defers is saved as a `perf` issue.

## Bug

1. **Reproduce** — establish symptom, expected vs actual behaviour, inputs and environment. An issue in
   `docs/issues/` that describes it gives its evidence as a start. Locate the code path
   (exploration subagents for unfamiliar areas). Find the spec scenario for this behaviour, and the feature page
   that links it (`docs/features/`) for the intended outcome:
   - scenario exists and the code violates it → bug;
   - no scenario → specification gap;
   - code matches the scenario → the expectation differs from the contract: this is a feature request → [Feature](#feature).
2. **Hypotheses** — list likely causes, ranked; verify each against code, logs, tests or a minimal reproduction
   (read-only; parallel subagents with brief "Investigate" when there are several). Discard the disproved ones explicitly.
   **Premise rule:** two hypotheses or two fixes built on the same assumption have failed → state that assumption in one
   sentence, name an observation that would come out differently if it were false, and make that observation. Also
   ask whether the problem is a known class with an established pattern (see Stance) that the failed fixes
   reinvented in part — then that pattern is the next fix. No third fix before that.
3. **Root cause** — state it with evidence (file, line, input). Check the other callers and the data the root cause
   reached, and state the safety fact of the planned fix — the `**Safe because:**` line of
   [references/safety-fact.md](references/safety-fact.md), with its evidence level.
4. **Plan** — a failing test first (tagged with the scenario ID), the fix at the root cause (named after its
   pattern when one fits, see Stance), checks of the other
   callers, data repair if needed. A specification gap gets a small change proposal adding the missing `error`/`edge`
   scenario; a pure bug needs none.
5. **Handoff** — ask for approval of the plan, with the [branch](#branch) question in the same batch, then implement it: the failing test first, then the fix, then the
   tests of the module and of the other callers. A fix that spans several modules or needs a data repair goes through
   plan mode as in Feature step 7. A specification-gap proposal gets the approved plan in its `## Plan` section, as in
   Feature step 6. A fixed bug that had an issue in `docs/issues/` deletes it with `git rm` in the same diff (through
   a proposal: its `**Issue:**` meta line, closed by `as:finish`). After implementation, suggest `as:finish`.
6. **Deferred** — when the user does not fix it now, offer to save it as an issue per
   [../issue/references/issue-format.md](../issue/references/issue-format.md), with the root cause and the planned
   fix, so the investigation is not lost (`**Source:**` `as:tech-lead`).

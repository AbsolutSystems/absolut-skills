---
name: qa-docs
description: "Create and maintain docs/qa/, what as:qa checks in a browser for a web application: environments and how to start them, test accounts (environment variable names, never secrets) and data, roles, app-wide UI rules (viewports, empty, error and loading states), and journeys — cross-feature user paths with readable slug IDs (checkout-guest) written as intent with observable checkpoints. Drafts it from the code's routes, roles and UI conventions, the feature pages' criteria and AGENTS.md; on later runs finds drift (criteria and screens no journey covers, journeys naming removed screens or roles), the last result of every criterion and journey from the run reports, outdated journeys and criteria too vague to check, the open issues in docs/issues/ whose fix lies in docs/qa/, and applies its suggestions without asking (deleting each issue one resolves); asks only before adding scenario scripts, deleting a script or saving an issue. Web applications only. Use only when the user explicitly invokes as:qa-docs."
disable-model-invocation: true
argument-hint: "[area | path]"
---

# QA docs

Keep `docs/qa/` true to the application, so `as:qa` knows where the app runs, who logs in, which rules hold on every
screen and which paths across features must work. Acceptance criteria stay on the feature pages; this skill never
copies or edits them. Writes only `docs/qa/index.md` and `docs/qa/journeys.md`, the set-up of the scripts directory
when the user wants scenario scripts, and issues: it deletes the ones its applied suggestions resolve and saves new
ones with consent. It applies its own suggestions without asking and never commits: the diff is the review. Converse in the user's
language. Format: [references/qa-format.md](references/qa-format.md). Host mechanics (subagents, asking questions,
the browser tool): [Claude Code](../../references/claude-tools.md), [Codex](../../references/codex-tools.md).

Arguments (`$ARGUMENTS` in Claude Code, plain text after the mention in Codex):

- `[area | path]` — limit the analysis and the suggestions to one area of the app (a feature slug, a route prefix
  such as `/admin`, a source directory). Default: the whole app.

## Procedure

### 1. Driver

Find the web front end: a framework entry (`package.json` with a web framework, server-rendered templates, an
`index.html`), its routes and its start command. None → say that `as:qa` has a driver only for web applications and
stop. Several front ends (a shop and an admin panel) → one `docs/qa/` covering all, with an environment row each.

### 2. Analysis

Read `docs/qa/` if it exists, `docs/features/index.md` and the feature pages (acceptance criteria, `**Realised by:**`, user flows),
the latest run reports in `docs/qa/runs/` (the newest per target), and the root and app `AGENTS.md` (start, seed,
test commands), and the open issues in `docs/issues/` that concern `docs/qa/`: their evidence or suggested fix is in
`docs/qa/`, or they name a journey, checkpoint, rule (`R<n>`), environment or account of it — whatever their kind
or source. Then fan out one read-only subagent per front end with the brief in
[references/analysis.md](references/analysis.md); without subagents, run it in the main thread.

Optional, when the app answers on a local URL and the host has a browser tool: open the main screens once to confirm
the routes found in the code, without logging in or submitting anything, in one tab, then close the browser (`browser_close`). Say in one line if
it was skipped.

### 3. Draft or drift

**No `docs/qa/`** — draft `index.md` and `journeys.md` from the analysis per the format:

- environments from the start commands and configuration (`local` always; `staging` only when the repository names
  one); accounts as environment variable names; roles and app-wide rules from what the code enforces;
- journeys for the paths that cross features or screens: sign-up and first use, the main business flow end to end, a
  role boundary (a user who must not reach a screen), and the flows the analysis marks critical. Keep the list short —
  the feature criteria are executed on their own.

Ask in one batch only what the code cannot tell: which accounts and data exist and how to reset them, which flows are
critical for the business, whether a staging URL may be used, and whether `as:qa` should keep
[scenario scripts](references/qa-format.md#scenario-scripts) — recommended when the front end already has
`@playwright/test`, or the team accepts it as a development dependency (say that it is one; never install it
without a yes) and the test data can be reset by a command. Yes → the draft gets a `## Scripts` section: a directory
next to the project's other end-to-end tests (else `e2e/qa`) and the `Run` command with its own configuration file.

**`docs/qa/` exists** — compare it with the analysis and list suggestions, each with its reason and evidence:

- **Missing** — screens, roles or feature criteria that no journey and no feature page covers; a new front end or
  environment; a new app-wide rule the code now enforces (a new breakpoint, an error boundary).
- **Drift** — journeys, checkpoints or rules that name screens, controls, roles or routes the code no longer has; a
  start command or seed that changed.
- **Outdated** — checkpoints a run marked `OUTDATED`: propose the corrected step or checkpoint. When the correction
  would contradict a feature's acceptance criterion, the app is wrong, not the journey: offer a `bug` issue instead.
- **Vague** — a criterion with no outcome visible in the browser, or a checkpoint a screenshot cannot decide ("works
  correctly"): propose a sharper checkpoint, or a journey for the criterion. A criterion itself is changed only with
  `as:feature` — say so; never edit the feature page.
- **Removed** — journeys whose path no longer exists: mark them removed per the format, never delete or renumber.
- **Scripts** — no `## Scripts` section yet → suggest one, as in the draft. With one, run
  `python3 <qa skill's directory>/scripts/qa_scripts.py status --scripts <Directory>` (the script lives in
  [../qa/scripts/qa_scripts.py](../qa/scripts/qa_scripts.py)): each `orphan` script → suggest deleting it (its
  scenario is no longer active); a configuration whose projects are not the viewports of R1, or a
  `qa-fixture.ts` whose first line names an older version than `../qa/assets/qa-fixture.ts` → suggest the update.
  Never edit a scenario script here: `as:qa` records and repairs them.
- **Legacy IDs** — journeys still identified by `J<n>`: propose a slug for each by the format's ID rules (one
  suggestion per journey). Each is migrated per the format: the slug becomes the anchor and the ID, the old `J<n>`
  stays as a second anchor and in a `**Was:**` line, checkpoints become `<slug>-<m>`; run reports and issues are not
  edited. A journey the user reverts keeps `J<n>`, which stays valid.
- **Issues** — each open issue found in step 2: re-check its evidence against `docs/qa/` and the code as
  [fix](../fix/SKILL.md) step 3 does, then propose the change to `docs/qa/` that resolves it (or, when it is already
  resolved, only closing it), naming the issue file. A suggestion of another group that resolves an issue names it
  too, so one change is not proposed twice. An issue whose fix is in the app or in a feature criterion is not this
  skill's: leave it and say so (`as:fix`, `as:feature`).

### 4. Coverage

From the run reports: a table of every active criterion (`<slug>/AC<n>`) and journey with its last result (`PASS`,
`FAIL`, `OUTDATED`, `BLOCKED`, or `never run`), the report it comes from and its date, and — with scripts — the state
of its script (`certified`, `stale`, `uncertified`, `missing`). Criteria and journeys never run,
or whose last run is older than the latest change to the code they cross, are listed first.

### 5. Write

Apply the draft (new) or every suggestion of step 3 (existing) without asking — the user reviews the uncommitted
diff. Ask first, in one batch, only for what is the user's decision: adding a `## Scripts` section (a new development
dependency), deleting an orphan script, and saving an issue (an `Outdated` correction that would contradict a
criterion, problems in the app). A declined one is left out and listed in the summary. A new journey takes a slug by the format's ID rules (a natural slug that breaks them → pick
another); a new rule the next free `R<n>`; existing IDs never change.
Update `**Updated:**` in `index.md`. An accepted `## Scripts` section is set up in the same step: copy
`../qa/assets/qa-fixture.ts` to `<Directory>/qa-fixture.ts` with a shell copy (never retyped, never edited), copy
`../qa/assets/playwright.config.ts` next to it and set only its `baseURL` default (the `local` URL), its projects
(the viewports of R1, in that order, each with `grep` for its own `@<viewport>` tag) and `outputDir` (the path from the directory to `.qa/playwright`); an accepted
orphan is deleted with `git rm`. Every applied suggestion that names an issue deletes that issue file with `git rm`
(`rm` if untracked) in the same write, so the change to `docs/qa/` and the closed issue land in one diff. Problems in the app found on the way (a route that crashes, a role check missing)
→ offer to save them as issues per [../issue/references/issue-format.md](../issue/references/issue-format.md),
`**Source:**` `as:qa-docs`.

### 6. Verify and summary

Check that every relative link in `index.md` and `journeys.md` resolves (including `#AC<n>` anchors on feature pages)
and that no journey ID (`**Was:**` and removed journeys included), checkpoint ID or `R<n>` is used twice, and that
every new journey ID follows the format's ID rules. Summary: files written, journeys and rules added, changed and
removed (each with its reason, so the diff can be reviewed and reverted with `git restore`), suggestions declined, the coverage gaps that remain, issues saved, closed and left for another skill. Next: `as:qa journeys` (or `as:qa docs/features/<slug>`), with
the app running.

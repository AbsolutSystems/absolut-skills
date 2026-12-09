---
name: qa
description: "Check a running web application in a real browser the way a user does: executes the acceptance criteria of a feature page and the journeys in docs/qa/ (or the ones the branch's changes touch), one executor subagent per scenario in sequence collecting screenshots, console errors and failed requests at every checkpoint, then a separate judge subagent with fresh context decides PASS, FAIL, OUTDATED or BLOCKED from the evidence and the app-wide UI rules alone. With a scripts directory in docs/qa/, a passed scenario is kept as a Playwright script that later runs replay. An exploratory mode tries to break one area. Writes a run report to docs/qa/runs/ with the screenshots of failures, a self-contained HTML evidence page (every scenario, step and screenshot, failures marked FAILED) to .qa/, and offers failures as issues. Opens only local or listed test environments, never production. Requires docs/qa/ from as:qa-docs. Web applications only. Use only when the user explicitly invokes as:qa."
disable-model-invocation: true
argument-hint: "docs/features/<slug> | journeys | <journey ID>… | branch [base] | explore <area>"
---

# QA

Confirm that the application works for a user: click through the scenarios in a browser, keep the evidence, and let
someone who did not click judge it. The executor never judges its own run. Reads `docs/qa/` and the feature pages;
writes only the run report, its screenshots, the evidence page, the scenario scripts in the directory `docs/qa/index.md`
names, and — with consent — `.gitignore` and issues. Does not fix code.
Converse in the user's language. Format of `docs/qa/` and the report:
[../qa-docs/references/qa-format.md](../qa-docs/references/qa-format.md). Briefs:
[references/briefs.md](references/briefs.md). Host mechanics (subagents, asking questions, the browser tool):
[Claude Code](../../references/claude-tools.md), [Codex](../../references/codex-tools.md).

Arguments (`$ARGUMENTS` in Claude Code, plain text after the mention in Codex):

- `docs/features/<slug>` — the feature's active acceptance criteria.
- `journeys` — every active journey; `<journey ID>` (several allowed, e.g. `checkout-guest refund-partial`) — those
  journeys. A legacy `J<n>` selects its journey too, also one migrated to a slug (its `**Was:**` line).
- `branch [base]` — the criteria and journeys the branch's changes touch (base as in
  [finish](../finish/SKILL.md) step 1).
- `explore <area>` — an exploratory session of one area (screens or a flow, in the user's words).
- `--env <name>` — the environment from `docs/qa/index.md` (default: `local`).
- No target → ask which, suggesting `branch` on a feature branch and `journeys` otherwise.

## Procedure

### 1. Preflight

Stop at the first failure, with what to do:

- **QA docs** — `docs/qa/index.md` missing → stop, suggest `as:qa-docs`.
- **Driver** — one driver per kind of application:

  | Application | Driver |
  |-------------|--------|
  | Web (browser) | The browser tool from the host mapping |

  The app is not a web application → no driver, stop. The host has no browser tool → stop with the install step from
  the host mapping.
- **URL** — the environment's URL. `localhost`, `127.0.0.1` or a `local`/`staging` row of `index.md` → go on. Any
  other URL → ask before opening it, saying it is not a listed test environment. Never a production URL, even when
  asked: say so and stop.
- **Running** — open the URL. No answer → stop with the environment's `Start` from `index.md` (offer to run a local
  start command in the background, with consent).
- **Accounts** — the environment variables named for the roles the selected scenarios need are set; missing → ask
  for them or skip those scenarios as `BLOCKED`.
- **Scripts** — `index.md` has a `## Scripts` section
  ([scenario scripts](../qa-docs/references/qa-format.md#scenario-scripts)) → run
  `python3 <this skill's directory>/scripts/qa_scripts.py status --scripts <Directory>` and keep the state of every
  scenario. No section → every scenario is executed in the browser, as before. A section but no `python3`, or the
  `Run` command's tool does not start (`npx playwright --version`) → the same, and say so in one line. Then check
  now, not at the first replay or recording, that Playwright's browser starts: in the scripts directory run
  `node -e "require('@playwright/test').chromium.launch().then(b => b.close())"` (the browser the configuration's
  projects use, when it is not Chromium). It fails ("Executable doesn't exist") → stop and ask before anything is
  executed: install the browsers first (recommended — the user runs `npx playwright install`, or says you may; then
  check again), or go on without scripts — every scenario is executed in the browser, nothing is replayed or
  recorded, and the report's Scripts section says why. Never install without that yes, and never find this out after
  the scenarios ran. Explore runs never use scripts.
- **Working directory** — `.qa/` (and the browser tool's own output directory, if the host mapping names one) not in
  `.gitignore` → ask once to add them (no → delete them after the run, once the report has its screenshots; say
  that the evidence page goes with them unless the user moves it out first).

### 2. Select

- **Feature** — read the page; every active `AC<n>` is a scenario, with the scenarios of its `**Realised by:**`
  links and the user flows (`UF<n>`) that cover it as details. Planned criteria (`planned — phase <n>`) are skipped and listed.
- **Journeys** — the active journeys of `journeys.md`, or the named ones: each name matches a journey's ID or its
  `**Was:**` ID. A name that matches none → run nothing, list the active journey IDs with their titles, and ask which
  were meant.
- **Branch** — the changed files since base (as in [finish](../finish/SKILL.md) step 1); map them to modules (spec
  `Source` entries, `AGENTS.md`) and screens; select the criteria of features whose `**Modules:**` include a touched
  module or whose proposals are on the branch (`**Feature:**` meta line), and the journeys that cross those criteria
  or whose steps pass a touched screen. Nothing on the web front end changed and nothing selected → write a report that says so (result: nothing to
  check) and stop.
- **Explore** — the area; no selection.

Show the list (scenario, checkpoints, role, viewports, and the script state when the project has scripts) with the
URL, and ask once to start — with the stronger-model question of the product check (step 4) and of the script check
(step 5) in the same batch, where the host mapping offers one. When a selected scenario is `certified`, the same batch asks how to run those: replay
their scripts (recommended), or execute everything in the browser — the full pass, which also judges the app-wide
rules and runs the product check for them. Then run without asking.

### 3. Execute

**Replay** — first, for the `certified` scenarios when replay was chosen. Prepare the data as `index.md` says, then
run the `Run` command once with their script files after it and `--reporter=json`, with `AS_QA_URL` (the URL),
`AS_QA_RUN_DIR=.qa/<run>` and `PLAYWRIGHT_JSON_OUTPUT_FILE=.qa/<run>/playwright.json` in its environment (`_FILE`,
not `_NAME`: Playwright resolves `_NAME` against the configuration's directory). Read the
outcome with `python3 <this skill's directory>/scripts/qa_scripts.py results .qa/<run>/playwright.json`, not from
the console:

- `green` → every checkpoint of the scenario is `PASS` for every viewport it names, with `script <path>` as its evidence and
  the screenshot the script took. It is not executed in the browser and not judged. A scenario under `flaky` passed
  only on the retry: still `PASS`, noted for the report.
- `red` → it proves nothing either way. The scenario goes to the executor below like any other; keep the failed step
  and message for step 5 — they never go to the executor or the judge.

Everything else — `red`, `stale`, `uncertified`, `missing`, and every scenario when the project has no scripts or the
full pass was chosen — is executed in the browser.

Run the scenarios **one after another** — one browser is shared state. For each, a fresh executor subagent with the
Executor brief from [references/briefs.md](references/briefs.md): the scenario, its checkpoints, the URL, role,
account variable names, data, viewports, the screenshot directory `.qa/<run>/` (`<run>` as the report's file name
without `.md`). Keep only its returned sections: Checkpoints and Not executed go to the judge, Steps (with the step screenshots)
only to the evidence page. Data the scenario needs and the seed cannot give (an order to
cancel) is prepared through the app itself by the executor, as a user would; when it cannot be, the scenario is
`BLOCKED`.

**Explore** — one explorer subagent with the Explorer brief instead; then open each finding's screenshots yourself
and drop findings the evidence does not show. Go to step 6.

Without subagents, execute each scenario yourself by the same brief, and keep only the sections it asks to return.

When the last executor or the explorer has returned, close the browser (`browser_close` in the host mapping) — also
when the run stops after Preflight opened the URL. Nothing later uses it: judges read screenshots, scripts run their
own Playwright.

### 4. Judge

For each executed scenario, a fresh judge subagent with the Judge brief: expected outcomes, the feature criteria it
covers, the app-wide rules (`R<n>`), the intended changes on this path (open and recently archived proposals, feature
decisions, commit messages since the commit of the previous run report of this target, else since the branch's
base), and the executor's evidence — never its Steps
section. Judges may run in parallel: they do not use the browser.

Without subagents: after all scenarios ran, judge each from its evidence and screenshots in a separate pass, and mark
the report's judge `same agent`.

Before the report, open the screenshots of every `FAIL` yourself and confirm the judge's reason is visible; a reason
you cannot confirm becomes `BLOCKED` with a note.

**Product check** — a judge decides only by what is written, so behaviour no criterion or rule names passes
unnoticed (a ticket saved without its author). After the judges, run the
[product check](../spec-docs/references/product-check.md) once over the run: the items are what the executors saw —
their Steps and Checkpoints sections with the screenshots, status `new` — and Written holds the criteria, expected
outcomes and app-wide rules of the selected scenarios. Leave out what a `FAIL` already reports. It changes no result:
its Suspect items and written rules to reconsider become the report's Product notes, after you opened their
screenshots and dropped the ones the evidence does not show. Explore runs skip it — the explorer already reports
expected against actual.

### 5. Scripts

Only when the project has a `## Scripts` section, and only for scenarios executed in the browser whose every
checkpoint is `PASS` on every viewport. A scenario with a `FAIL`, `OUTDATED` or `BLOCKED` keeps its script untouched,
and so does one whose script was `certified` and not replayed `red` (the full pass): nothing in it changed.

1. **Record or repair** — first copy the existing script, when there is one, to `.qa/<run>/recorder/<file>.before`
   with a shell copy: `as:qa` does not commit, so git is not the previous version. Then a recorder subagent with the Recorder brief: the scenario, its checkpoints with their
   expected outcomes, the executor's Steps (controls by role and name), the existing script when there is one, the
   checkpoints `status` named as changed (`steps`: the journey's steps changed, not its outcomes), and for a `red` replay the failed step and message. It writes
   `<Directory>/<scenario ID>.spec.ts` per the [format](../qa-docs/references/qa-format.md#scenario-scripts) and runs
   it with the `Run` command until it passes twice in a row — three attempts at most.
2. **Script check** — a fresh subagent with the Script check brief, never the recorder: the script, the expected
   outcomes, and the previous version of the file (the `.before` copy of step 1, when there is one). A judgement
   subagent in the host mapping — ask the user first (step 2). `reject` → one more recorder attempt with the reason, then a second check.
3. **Certify** — accepted → `python3 <this skill's directory>/scripts/qa_scripts.py certify <script> --scenario <ID>
   --report docs/qa/runs/<run>.md --commit <short sha>`. Never write the header by hand.
4. **Not certified** (never green twice, or rejected twice) → do not leave a script that passes for the wrong
   reason: remove a file this run created, restore an existing one from its `.before` copy. The scenario stays
   without a certified script and the next run executes it in the browser. Note the reason for the report.

A script that was `uncertified` and unchanged by the recorder still goes through steps 2–3. Without subagents, do
steps 1 and 2 yourself in separate passes and say `script check: same agent` in the report's Scripts section.

### 6. Report

Write `docs/qa/runs/<YYYY-MM-DD>-<target>.md` per the format: header (target, URL, commit, host, judge, and how many
scenarios ran by script and in the browser), result
counts, one row per checkpoint and viewport, broken app-wide rules, product notes, visual notes from the judges (as
a short list), explorer findings, and the Scripts section (recorded, repaired, not certified with the reason, flaky). Copy the screenshots of `FAIL` and `OUTDATED` checkpoints, of product notes and of findings from `.qa/<run>/` to
`docs/qa/runs/<run>/` and link them; leave the rest in `.qa/`.

**Evidence page** — the proof a person reads: every scenario with its steps, what the executor saw, and the
screenshot of every step and checkpoint, also the ones that passed. Write `.qa/<run>/run.json` per the
[format](../qa-docs/references/qa-format.md#evidence-page) — steps from the executors, results and reasons from the
judges (after your own check of the `FAIL`s), nothing reworded into a better outcome; a replayed scenario has no
steps, and its results carry `"by": "script"` — and run
`python3 <this skill's directory>/scripts/qa_report.py .qa/<run>/run.json`. It writes `.qa/<run>/report.html` with
the images embedded and prints the result counts: the Markdown report's counts must equal them. `ERROR` lines → fix
`run.json` and rerun. A path under `missing_screenshots` → a `PASS` or `FAIL` without its screenshot becomes
`BLOCKED` in both reports. No `python3` → skip the page and say so in the summary.

### 7. Issues and summary

- **FAIL** and explorer findings — offer to save each as a `bug` issue per
  [../issue/references/issue-format.md](../issue/references/issue-format.md) (multi-select, all `p1`–`p3`
  preselected): steps, expected, actual, the run report and the screenshot as evidence, `**Source:**` `as:qa`. One issue
  per cause — several checkpoints failing on the same request are one issue. Add the saved issue names to the report.
- **Product notes** — offer each in the same question, with the harm and what the product should do instead: a
  Suspect item as a `bug` issue (priority as the check suggested), a written rule to reconsider as a `spec-gap`
  issue naming the criterion or journey. Never "fix" one by editing a criterion, a journey or the spec to match the app.
- **OUTDATED** — list them; suggest `as:qa-docs` to correct the journeys.
- **Flaky scripts** — offer each as a `bug` issue (`p3`) naming the script, the viewport and the step: either the
  app answers differently from run to run there, or the script does not wait for what the user waits for.
- **BLOCKED** — list them with the reason (missing data, account, unreachable step).

Summary: the result counts, how many scenarios ran by script and in the browser, failures and product notes with their issues, outdated and blocked checkpoints, scripts recorded, repaired and not certified, the report path and the
evidence page path (to open in a browser). Do not commit. Next: `as:fix` for the saved issues, `as:qa-docs` for outdated journeys, and the same `as:qa` command after a
fix to confirm it.

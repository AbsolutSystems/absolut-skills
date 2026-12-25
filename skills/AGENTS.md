# Skills

Each directory is one skill of the `as` plugin: `SKILL.md` (frontmatter + host-agnostic procedure),
`agents/openai.yaml` (Codex interface and invocation policy), optional `references/` (loaded on demand), `assets/`
(copied verbatim, never generated — except `qa/assets/playwright.config.ts`, a template whose
`baseURL`, projects and `outputDir` `qa-docs` fills in) and `scripts/` (stdlib-only Python, tested in `tests/test_scripts.py`).

## Contents

- `help` — installation check, workflow guide.
- `init` — orchestrates `agent-docs` → `spec-docs` → links → working principles → Tauri build cache → recommended plugins.
- `agent-docs` — `AGENTS.md`/`CLAUDE.md` hierarchy and `.guidelines/`.
- `spec-docs` — Markdown module contracts in `docs/spec/` (migrates legacy HTML); owns `references/markdown-format.md`,
  `scripts/spec_lint.py` and `references/product-check.md` (the product-owner brief, also run by `tech-lead`, `finish`, `qa`
  and `health`).
- `tech-lead` — design, bug and performance investigation; writes change proposals to `docs/spec/changes/`; owns
  `references/safety-fact.md` (also used by `fix`) and `references/perf.md`.
- `estimate` — client feature request analysis and hour estimate; writes `docs/estimates/<slug>/`; owns
  `scripts/estimate_totals.py`.
- `goal` — owns a goal across `roadmap`, `feature`, `orca-leader` / `deliver` and the final check; owns
  `references/briefs.md` (plan check, goal check). Has no state file: the roadmap or feature page is the state.
- `roadmap` — product-level direction of an application or a large module in `docs/roadmap/<slug>/`, in stages (one
  feature each); owns `references/roadmap-format.md`.
- `feature` — living feature docs in `docs/features/<slug>/` (page + `sources/`); owns
  `references/feature-format.md`, `scripts/xlsx_text.py`, and the mockups of screens: `references/mockups.md` and
  `assets/mockups.html` (the viewer with one tab per version; also used by `roadmap`).
- `design-system` — the application's design system in `docs/design/` (page, key screen and specimen mockups,
  sources); owns `references/design-format.md`, `references/directions.md`, `references/briefs.md` (Extract) and
  `scripts/contrast.py`.
- `implement` — executes a proposal's approved `## Plan` step by step in any session.
- `deliver` — unattended loop over a feature's roadmap, or over the issues in `docs/issues/`, through `tech-lead`,
  `implement`, `finish` and `fix`; owns `references/autopilot.md` (the policy that replaces their questions, the stage brief and the report format).
- `orca-leader` — coordinates several `deliver` runs as Orca workers; owns `references/briefs.md` (builder, reviewer,
  follow-ups). Orca commands come from Orca's own guide at run time, not from this repository.
- `finish` — wraps up a branch; merges and archives change proposals; owns `references/review.md` and
  `references/analysis.md`.
- `review` — reviewers and verifier for a branch or a PR; owns `references/briefs.md`; criteria in
  `finish/references/review.md`.
- `explain` — HTML pages for people in `docs/explain/`; owns `assets/explain.css` (base copied from `health.css`),
  `references/page-format.md` and `references/briefs.md`.
- `health` — periodic whole-project check; writes HTML to `docs/health/`; owns `assets/health.css`,
  `references/html-format.md` and `scripts/git_signals.py`.
- `issue` — saves known problems to `docs/issues/`; owns `references/issue-format.md` (file name, priority rubric,
  lifecycle), which every skill that saves or closes issues links.
- `fix` — works through `docs/issues/`; reuses the `tech-lead` Bug and Feature paths.
- `docs-check` — read-only audit: `agent-docs` and `spec-docs` steps 1–4.
- `doctor` — quick read-only check of the repository against `as` (principles version, agent docs pairs, guidelines
  index, stylesheet versions, spec lint, stale proposals, issues, tools, plugins); owns `scripts/doctor.py`.
- `guidelines` — `.guidelines/<topic>-guideline.md` for an app, from the conventions its code follows; owns
  `references/topics.md` and `references/briefs.md`.
- `spec-tests` — scenario test coverage report; the brief lives in `spec-docs/references/analysis.md`.
- `qa-docs` — what browser QA checks, in `docs/qa/`; owns `references/qa-format.md` (also the run report format).
- `qa` — runs criteria and journeys in a browser with executor and judge subagents; owns `references/briefs.md` and
  `scripts/qa_report.py` (the HTML evidence page; its input format is in `qa-format.md` — change them together).
- `ux` — walks an area of the running web app as personas and reports what costs the user, in `docs/ux/`; owns
  `references/briefs.md` (walker, reviewer) and `references/report-format.md`.
- `worktree-create`, `worktree-close` — branch + git worktree in `../<repo>-worktrees/`; close keeps the branch.

## Dependencies between skills

- `init` and `finish` read `agent-docs/SKILL.md` and `spec-docs/SKILL.md` and follow them; `health` reuses
  `agent-docs/references/analysis.md` and `finish/references/review.md`; `tech-lead` proposals use
  `spec-docs/references/markdown-format.md`; `finish` runs `spec-docs/scripts/spec_lint.py`; `implement` finds proposals
  like `finish`; `tech-lead` reads `estimate`'s `analysis.md` (format in `estimate/references/estimate-format.md`) —
  renaming its sections means updating the From estimate path; `feature` seeds from it too. `tech-lead` (From feature),
  `finish` (step 6) and `docs-check` follow `feature/references/feature-format.md`; `spec_lint.py` checks feature pages
  (phase status words, `AC<n>` anchors, `sources/`) — change the format and the script together.
- `roadmap` follows `feature` step 5 for sources and `feature-format.md#sources`, uses `tech-lead`'s Explore brief and
  runs `spec_lint.py --features docs/roadmap` (stage statuses sit under the heading, not in it, so the phase check
  does not fire); `feature` seeds from a stage by `roadmap/references/roadmap-format.md` and writes the stage's
  `**Feature:**` link, status, Now line and catalogue row; `tech-lead` (Size first) suggests `roadmap` — never for a
  phase or an estimate, and `autopilot.md` says so — and From feature reads the roadmap's decisions; `doctor`,
  `docs-check` and `feature` step 6 run the same lint on `docs/roadmap/`.
- `ux` follows `qa` step 1 (Preflight) by number, shares its `.qa/` working directory and the browser tools of the
  host mappings, and reads `## Users and goals` and `## User flow` of feature pages; its reviewers are judgement
  subagents (`claude-tools.md`). The `ux` issue kind is defined in `issue-format.md`.
- User flows (`UF<n>`, `feature-format.md`) are read by `tech-lead` (From feature steps 2–3), `qa` (step 2), `qa-docs`
  and `ux` — rename the section or the ID together.
- Mockups (`feature/references/mockups.md`): `feature` (step 3) and `roadmap` (step 4, after sizing) write them after a yes to
  their mockups question, before their approval gate; `design-system` (steps 3–4) writes the key screen versions and
  `specimen.html` the same way into `docs/design/mockups/`; the viewer `feature/assets/mockups.html` reads `tabs.js`
  (`window.MOCKUPS`) — change the two together (`tests/test_mockups.py` checks the example in `mockups.md` against
  the viewer). `tech-lead` (From feature steps 2–3) names mockup files in plan steps, in backticks, and `implement` (step 4) reads them; neither asks anything new, so `autopilot.md` has no line for them.
  `spec_lint.py` reads only `*.md`, so it checks the links to mockups, not the files in `mockups/`.
- Renaming or restructuring a step or reference in one skill means updating every skill that links to it — the
  validator checks link targets and `#anchors`, but not step numbers or section names quoted in prose.
- `finish` (step 4) and `deliver` follow `review` in branch mode (`finish` passes its step 3 new clones as the
  review's `[context]`, and names `review` steps 2–8 by number); `explain`
  takes a change's target and context from `review` steps 1–2, and runs `feature`'s `xlsx_text.py` (step 1).
- `deliver` follows `tech-lead` (From feature, Feature), `implement`, `finish`, `fix` (steps 2–3 by number) and
  `review`; `references/autopilot.md` names their questions and gates (review and its Prove step,
  spec drift, contract tests and the mutation check, implement deviations, an `unproven` safety fact) — a new question or gate in those skills needs a policy line there, or the unattended run stalls on it.
- The product check (`spec-docs/references/product-check.md`) runs in `spec-docs` step 3 (so also in `docs-check`
  and, over the whole spec, in `health`), `tech-lead` Feature step 5, `finish` step 6 and `qa` step 4; its sections (Suspect, Written rules to
  reconsider) are quoted by those skills and by `autopilot.md` — rename them together. `qa` writes its notes to the
  report's Product notes and `run.json`'s `product` (`qa-format.md`, `qa_report.py`).
- `references/recommended-plugins.md` (repo root) is shared by `init` (installs) and `doctor` (reports).
- The design system page (`design-system/references/design-format.md`, `docs/design/index.md`) is read by
  `mockups.md` (Fidelity), `tech-lead` (Feature step 1), `implement` (step 4), `review` (UI lens and the reviewer
  brief's Rules), `finish` (step 9) and `guidelines` (`frontend` topic); `agent-docs` links it from the root
  `AGENTS.md`. `design-system` follows `feature` step 5 for sources and runs `spec_lint.py --features docs/design`
  (it checks links; the design page has no `AC` anchors or phases, and its `sources/` is checked by hand).
- `qa` and `qa-docs` follow `qa-docs/references/qa-format.md` and read feature pages by
  `feature/references/feature-format.md` (`AC<n>` anchors, `**Realised by:**`, `**Modules:**`); `qa` selects `branch`
  scenarios like `finish` step 1. `deliver` runs `qa` as its QA stage in the main thread (a stage subagent cannot start
  the executor and judge) — `autopilot.md` holds its policy, so a new question in `qa` needs a line there. The browser
  tool names live only in the host mappings.
- Scenario scripts: `qa` (steps 1, 3 and 5) and `qa-docs` (steps 3–5) follow `qa-format.md#scenario-scripts`;
  `qa/scripts/qa_scripts.py` parses journeys and criteria the way that format and `feature-format.md` write them, and
  the `// as:qa` header it writes — change the three together (`tests/test_scripts.py`). `qa/assets/qa-fixture.ts`
  names its attachments `as-qa:<checkpoint>` and `qa_scripts.py results` reads them; bump the version on its first
  line when it changes (`doctor.py` compares a project's copy with it and reads the `## Scripts` table of `qa-format.md`). The recorder reads the executor's Steps (controls by role and name) — both briefs are in
  `qa/references/briefs.md`. `autopilot.md` answers the replay question.
- `audit` reads the delivery report (`autopilot.md#report`: base, assumptions, stages with mutation results, the QA
  row), the QA run report and checkpoint IDs of `qa-format.md`, and the feature page; `deliver` runs it as its Audit
  stage in the main thread and reads the card's verdict words (`audit/references/card-format.md`) for its done
  criteria — rename them together. `spec_lint.py` checks the card as a feature page.
- `goal` follows `roadmap` (step 3 by number, update mode), `feature`, `tech-lead` (Question) and `orca-leader` (preflight, Unfinished
  run), and reads acceptance cards and delivery reports — a renumbered step or renamed section there means updating it.
- `orca-leader` briefs rely on `deliver`: its start-up questions, resume from the report, QA skipped at start-up, run
  issues (`p1`–`p3` added on the branch) and the report's Skipped issues; on `audit` and `review` branch mode; and on `autopilot.md` (human-only
  decisions, review policy); on the `**Rejected:**` and `**Upheld:**` lines of `issue-format.md`; and on
  `spec_lint.py --between` — change them together.
- `fix` follows `tech-lead`'s `#bug`, `#feature` and `#performance` paths and `tech-lead` routes known-issue requests to `fix/SKILL.md`;
  `docs-check` follows `agent-docs` and `spec-docs` steps 1–4 by number — renumbering them means updating it.
  `doctor` reads the marker of `init/references/working-principles.md` and the first line of `health.css` and
  `explain.css`, and runs `spec_lint.py` — change the marker or the version line format together with `doctor.py`. `health` closes issues by their `**Key:**`, so the snapshot `key` format and `issue-format.md` change together.

## Pitfalls

- Skills with `disable-model-invocation: true` cannot be invoked by another skill; orchestrators read the other
  `SKILL.md` as instructions instead. Model-invocable skills are `tech-lead`, `implement`, `finish`, `review`, `issue` and `fix` — keep
  their `description` narrow; `deliver` still reads their `SKILL.md` rather than invoking them.
- `finish` step 5 uses its own diff-anchored brief (`finish/references/analysis.md`), not the full `spec-docs` and
  `agent-docs` briefs: one stance per prompt, sized for a smaller model. Steps 6–8 quote its section names
  (Proposal, Spec drift, New behaviour, Tests, Docs) — rename them together.
- Which subagents are judgement subagents (session model, or the stronger one the user opted into) is listed only in
  `references/claude-tools.md`: a new one is added there, and its skill says "ask the user first" without naming a model.
- `health.css` and `explain.css` share their base (variables, typography, tables): change it in both. `explain.css`
  changes: add classes to `explain/references/page-format.md` and bump the version in its first line.
- `health.css` changes: add classes to `health/references/html-format.md` and bump the version in the file's first
  line (`health` asks before overwriting a project's copy).
- Spec format changes: update the skeletons in `markdown-format.md` and `change-format.md` together, and the "Legacy
  HTML pages" mapping when a construct changes.
- Ownership of generated files: `docs/spec/changes/` — `tech-lead` writes, `implement` ticks `## Plan` steps (and edits
  the plan or scenarios only after approval), `finish` merges and archives, `spec-docs` only reads (and converts legacy HTML
  proposals); `docs/estimates/` — `estimate` writes, `tech-lead` only sets `**Status:** accepted`; the working
  principles block in a project's root `AGENTS.md` — `init` writes, `agent-docs` preserves, `doctor` reports its version;
  `.guidelines/` — `guidelines` writes, `agent-docs` fixes drift and keeps the app `AGENTS.md` index; `docs/features/` —
  `feature` writes, `tech-lead` sets a phase `in progress`, `finish` sets it `done` and updates the page, `deliver`
  writes `<slug>/delivery.md` (and `docs/deliveries/` for issues runs); `sources/` are never edited after saving;
  `mockups/` (feature and roadmap) are written only by the skill that owns the page, `index.html` is a verbatim copy;
  `docs/roadmap/` — `roadmap` writes (and adds `**Roadmap:**` to a feature page it links), `feature` sets a stage's
  `**Feature:**` link and `in progress` with the Now line and catalogue row;
  `docs/qa/` — `qa-docs` writes `index.md` and `journeys.md`, `qa` writes `runs/` (also inside `deliver`);
  `docs/ux/` — `ux` writes, nothing else reads it; `docs/design/` — `design-system` writes, `tech-lead`,
  `implement`, `review`, `feature`, `roadmap`, `finish` and `guidelines` only read it, `agent-docs` links it.
- `docs/issues/` — any skill that finds a problem writes, only with the user's consent (`deliver` without asking, by
  its policy); deleted (with the fix, in the same diff) by `fix` (also inside `deliver`), `tech-lead` (Bug), `finish` (archiving a proposal with `**Issue:**`), `health` (finding
  gone) and `qa-docs` (an issue whose fix is in `docs/qa/`; `fix` and `deliver` hand those over to it). Never numbered: the priority prefix and slug avoid cross-branch collisions.
- Files generated in user projects are in English, except spec pages (`spec-docs --lang`) and pages that follow
  their language (`lang` in the marker on the first line of `docs/spec/index.md`): change proposals, health reports,
  issues, estimate analyses, feature, roadmap and design system pages, `docs/explain/` pages, `docs/ux/` reports and `docs/qa/` (sources keep their own); an estimate's `client.md` follows the client's request (`estimate --lang`).

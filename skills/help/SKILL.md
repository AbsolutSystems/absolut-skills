---
name: help
description: "Show how to work with Claude Code (or Codex) using the as: commands, the recommended Anthropic plugins and plan mode: confirms the plugin is installed, lists as: skills, and walks through the task workflow from onboarding to planning, building (implementing an approved plan), review, finishing a feature, commit, docs upkeep, periodic health checks and known issues, and how the commands chain into flows (client request estimate, feature, feature roadmap, unattended feature delivery, bug, known issues, health). Use only when the user explicitly invokes as:help."
disable-model-invocation: true
argument-hint: "[which|flows|onboarding|plan|build|review|finish|commit|worktree|docs|health|issues]"
---

# Help

Read-only: do not modify files or install anything. Answer in the user's language. Use the invocation syntax of the
current host: `/as:<skill>` in Claude Code, `$as:<skill>` in Codex.

With a topic argument, show only that section of the guide. Without one, show:

1. **Installed** — one line confirming that `as` is installed (skills from `skills/*/SKILL.md` next to this file that
   are missing from the table below are listed with a one-line summary of their `description`).
2. **Which command** — the [which](#which--which-command-for-what) table.
3. **Guide** — the sections below, concise, as a numbered workflow. For which recommended plugins are installed and
   how this repository stands against `as`, point to `as:doctor`.

## Guide

### which — which command for what

Show this table as it is, in the user's language:

| I want to… | Command |
|------------|---------|
| start with a repository (agent docs, spec, plugins) | `as:init` |
| design a feature, investigate a bug or slow code, choose between options | `as:tech-lead` (also starts on its own) |
| analyse and price a client's feature request | `as:estimate` |
| reach a goal: agree it, plan the way, have it built and checked against the goal | `as:goal` |
| talk through the direction of a whole application or a large module and split it into stages (one feature each) | `as:roadmap` |
| keep a feature's why, acceptance criteria, user flow (with mockups to choose from), roadmap and sources (PDF, e-mails) in one place | `as:feature` |
| settle how the application looks once (directions to choose from, tokens, components, patterns), so every screen follows it | `as:design-system` |
| continue an approved plan, also in a new session | `as:implement` (also starts on its own) |
| deliver a whole documented feature, or fix all saved problems, unattended (e.g. overnight) | `as:deliver` |
| deliver several features or groups of issues at once, each checked by a second model (inside the Orca app) | `as:orca-leader` |
| wrap up a feature before the PR (simplify, review, spec, tests, docs) | `as:finish` (also starts on its own) |
| review my branch, or a teammate's PR (verified findings, comments on GitHub) | `as:review` / `as:review <PR>` (also starts on its own) |
| explain a change, a module or a feature's logic to a person (HTML with diagrams, worked examples) | `as:explain` |
| save a problem to fix later (also findings of `/code-review`) | `as:issue` (also starts on its own) |
| fix the saved problems, most important first | `as:fix` (also starts on its own) |
| check whether agent docs and spec still match the code (no writes) | `as:docs-check` |
| quick check that this repository is set up and up to date for `as`, and the recommended plugins | `as:doctor` |
| write an app's guidelines (testing, architecture, api…) from the conventions its code follows | `as:guidelines` |
| update agent docs / the spec | `as:agent-docs` / `as:spec-docs` |
| see which spec scenarios have no tests | `as:spec-tests` |
| check a delivered feature before merging: evidence per criterion, assumptions that need me, unrequested changes | `as:audit` |
| check the running web app in a browser (criteria, journeys, screenshots judged) | `as:qa` (after `as:qa-docs`) |
| say what QA checks: environments, accounts, UI rules, cross-feature journeys | `as:qa-docs` |
| see how an area of the running web app is to use (walked as its users, findings with screenshots) | `as:ux` |
| review the health of the whole project | `as:health` |
| work on several branches at once | `as:worktree-create` / `as:worktree-close` |
| learn how it all fits together | `as:help flows` |

### flows — how the commands chain

Show these as short chains, then point to the sections below for details:

- **Feature**: `as:tech-lead <feature>` (proposal + plan in `docs/spec/changes/<slug>.md`) → implement now or
  `as:implement` in a new session → `as:finish` → `/commit-commands:commit-push-pr`.
- **Client request**: `as:estimate <request>` (analysis, PRD and hour estimate in `docs/estimates/<slug>/`;
  send `client.md`) → `as:estimate docs/estimates/<slug>` with the client's answers → after acceptance
  `as:tech-lead docs/estimates/<slug>` → the Feature flow.
- **Goal** (you know what should change, not yet which features): `as:goal <goal>` → agree the outcome and how success
  is recognised → roadmap or feature pages → a wave delivered by `as:orca-leader` (or `as:deliver`) → read the cards,
  merge → `as:goal docs/roadmap/<slug>` for the next wave, and at the end the check of the goal itself.
- **Product roadmap** (a whole application or a large module, before the features are known): `as:roadmap
  <direction>` (product-level discussion, no technical design; one feature → it sends you to `as:feature`) → direction,
  agreed capabilities and stages in `docs/roadmap/<slug>/` → `as:design-system` for a new application's look →
  `as:feature docs/roadmap/<slug>` per stage → the Feature roadmap flow; direction changed or a stage shipped →
  `as:roadmap docs/roadmap/<slug>`.
- **Design system** (once per application, again on a rebrand or a new component): `as:design-system` → directions
  of the key screen to choose from (new app) or the tokens and components the code already uses (existing app) →
  `docs/design/index.md` and a specimen → `as:agent-docs` links it from `AGENTS.md` → tokens into code with
  `as:tech-lead`; later mockups, plans, implementation and reviews follow it.
- **Feature roadmap** (a feature that ships in several changes, or comes with client material): `as:feature
  <description, files, pasted e-mail>` (or `docs/estimates/<slug>`, or a legacy docs folder) → page and sources in
  `docs/features/<slug>/` → `as:tech-lead docs/features/<slug>` per phase → the Feature flow (`as:finish` marks the
  phase done); new material → `as:feature docs/features/<slug>`. To brief a new session: "read
  `docs/features/<slug>/index.md`".
- **Unattended feature**: `as:feature …` → `as:deliver docs/features/<slug>` (questions at the start, then the
  Feature flow per phase without asking, then a browser check with `as:qa` when `docs/qa/` exists and an Audit
  stage, local commits, report in `docs/features/<slug>/delivery.md`) → read the acceptance card
  `docs/features/<slug>/acceptance.md` first (verdict, `owner` assumptions, unrequested changes) → optionally
  `as:audit docs/features/<slug>` on the other host for a second model → review the commits →
  `/commit-commands:commit-push-pr`.
- **Several deliveries at once** (inside the Orca app): `as:orca-leader <targets>` → approve the plan, answer the
  questions it brings → per branch read the card or report, then the PR → `as:worktree-close <branch>`.
- **Bug**: `as:tech-lead <symptom>` (root cause, failing test, fix after approval; or saved to `docs/issues/` if you
  defer it) → `as:finish` → commit.
- **Performance**: `as:tech-lead <what is slow>` (claim, baseline of 5+ runs, the limiter from a profile, plan after
  approval, the same measurement after; verdict with median, range and run count, or `inconclusive` and why; deferred →
  a `perf` issue) → `as:finish` → commit.
- **Known issues**: problems found by any skill, or by `/code-review` and `/claude-security` saved with `as:issue`,
  wait in `docs/issues/p1…p4-<slug>.md` → `as:fix` (list by priority, fixes the one you choose and deletes its file;
  larger ones get a proposal → `as:implement`) → `as:finish` → commit. Unattended: `as:deliver docs/issues [request]`
  (confirm the selection, then each issue fixed or skipped without asking, local commits, report in
  `docs/deliveries/`).
- **Health**: `as:health` (report and snapshot in `docs/health/`, fixes small items you pick, saves larger ones as
  issues) → the Known issues flow; the next `as:health` closes issues it no longer finds.
- **QA**: `as:qa-docs` (once, then after features change: environments, accounts, UI rules and journeys in
  `docs/qa/`) → with the app running, `as:qa branch` before the PR, `as:qa docs/features/<slug>`, `as:qa journeys` or
  named journeys (`as:qa checkout-guest`) (screenshots judged by a separate agent, then a product check of what no criterion names; report in `docs/qa/runs/`, failures and product notes saved as issues) → the Known issues
  flow; `as:qa explore <area>` tries to break one area. Needs the `playwright` plugin (Claude Code) or the Playwright
  MCP server (Codex). Scenario scripts: say yes to the scripts question of `as:qa-docs` (needs `@playwright/test`
  in the project) and `as:qa` keeps every scenario that passed as a Playwright script, replays it on later runs and
  sends only what fails back to the browser; pick the full pass in the browser at its start question from time to
  time.
- **UX review**: with the app running, `as:ux <area>` (walks the area in a browser as 2–4 personas with a goal each,
  a separate reviewer turns the walks into findings on flow and behaviour — not visual design; report in `docs/ux/`)
  → findings saved as `ux` issues → the Known issues flow; larger themes → `as:roadmap`. Same browser setup as QA.
- **Parallel work**: `as:worktree-create <name>`, run any flow there in a new session, `as:worktree-close`.
- **Upkeep**: `as:doctor` (setup and versions, seconds), `as:docs-check` (docs and spec against the code, no writes),
  `as:spec-tests` (scenarios without tests), `as:guidelines <app> <topic>` (rules and reference files per topic).

Every step writes its state to files (proposal `## Plan` checklist, `docs/issues/`, `docs/health/*.json`), so each can
start in a new session.

### onboarding — once per repository

- `/as:init` — builds the `AGENTS.md` hierarchy, the Markdown spec for chosen modules, links between them, and checks the
  recommended plugins. Rerun parts later with `/as:agent-docs` and `/as:spec-docs`.
- Then `/as:guidelines <app> testing` — the app's testing guideline from how its tests are written; other topics
  (architecture, api, data, frontend…) when needed.
- After each plugin update: `/as:doctor` — what in the repository is out of date, with the command that fixes it.

### plan — before non-trivial changes

- **`/as:roadmap <direction>`** — one level above a feature: a whole application or a large module discussed at
  product level and split into stages, one feature each (`docs/roadmap/<slug>/`). It tells you when the topic is
  just one feature.
- **`as:tech-lead`** starts on its own when you describe a feature, a bug or a design question (or call
  `/as:tech-lead <topic>`): it reads the code and spec first, asks targeted questions, compares 2–3 architectures,
  records the decision and proposed scenarios in `docs/spec/changes/<slug>.md`, saves the approved plan there as a checklist, and offers the
  next step — plan mode (large changes get milestones), or `/as:implement` in a new session. Small changes get a short
  plan without subagents or a proposal.
- **Plan mode** (Claude Code): press Shift+Tab until the mode indicator shows plan mode. Claude reads code, asks
  questions and proposes a plan without editing; you approve it or ask for changes, then it implements.
  Use it for multi-file changes, unclear requirements, and anything that changes a module's contract — ask Claude to
  read the module's spec page (linked from its `AGENTS.md`) while planning.
- On Codex: ask for a plan first and say not to edit until you approve it.

### build — implementing

- `/as:implement` — continues the approved plan of the branch's change proposal, in this or a new session: tests
  first, ticks each step in `## Plan`, stops to ask when the plan does not fit the code.
- `/as:deliver docs/features/<slug>` — the whole roadmap unattended: plan, implement, finish and fix per phase,
  taking the recommended option where those skills would ask; local commits; stops at done criteria, human-only
  decisions or limits. `/as:deliver docs/issues [request]` does the same for the saved issues.
- Claude follows `AGENTS.md` and reads `.guidelines/` when the task touches their area — keep them current with
  `/as:guidelines <app> <topic>`.
- UI work: settle the look once with `/as:design-system` (`docs/design/`); `tech-lead`, `implement` and `review`
  follow it. `frontend-design` (triggers on its own) is for one-off pages outside that system.
- Changing a module's observable behaviour: update its spec with `/as:spec-docs <module path>` and tag contract tests
  with scenario IDs.

### review — before committing and on the PR

- Default path: `/as:finish` (next section) — it runs simplify and review for you. The items below are for ad-hoc use.
- Ask Claude to run the `code-simplifier` agent on the recent changes.
- `/as:spec-tests` — which contract scenarios lack tests (unhappy paths first).
- `/as:qa branch` — click through the criteria and journeys the branch touches in a browser (needs `docs/qa/` from
  `/as:qa-docs` and the app running).
- Findings you do not fix now (from `/as:review`, `/claude-security` or your own review): `/as:issue` saves them to
  `docs/issues/`.
- Explaining a change, a module or a feature's logic to someone else (reviewer, newcomer, client): `/as:explain`
  writes an HTML page with diagrams and worked examples to `docs/explain/`.
- Security-sensitive changes or a release: run `/claude-security` (or ask for a security scan).
- Your branch on its own: `/as:review` (`/as:finish` runs it for you). A teammate's PR: `/as:review <number or URL>` —
  reviews it in a separate worktree against the PR's base and posts the findings you approve as GitHub review comments.
  When reading cannot settle a finding, it offers to prove it: a test per finding, run, reported with its output.

### finish — after delivering a feature

- `/as:finish` — on the branch's changes only: baseline tests, lint and build → simplify → review (you pick fixes) →
  one analysis per touched module → merge of the change proposal and spec check (intended change vs regression, after a product check of the new behaviour) → writes missing contract tests tagged with scenario
  IDs → refreshes `AGENTS.md`. Checks rerun after every code change; nothing is committed. Suggests `/claude-security`
  when the diff touches auth, input handling or data access.
- `/as:audit docs/features/<slug>` — before merging a delivered feature (after `as:deliver`, or built by hand): an
  auditor who did not build it checks the evidence per acceptance criterion, classes the assumptions made on the
  way, lists changes nobody asked for, and writes the acceptance card `docs/features/<slug>/acceptance.md`. Best on
  another model than the one that built the feature.
- `/as:finish <base>` to compare against another ref; `--no-simplify`, `--no-review`, `--no-tests`, `--no-docs` skip steps.

### commit — git workflow

- `/commit-commands:commit` — commit with a generated message.
- `/commit-commands:commit-push-pr` — commit, push and open a PR.
- `/commit-commands:clean_gone` — remove local branches deleted on the remote.

### worktree — parallel branches

- `/as:worktree-create <name> [from <branch>]` — new branch and worktree in `../<repo>-worktrees/<name>`; start a new
  session in that folder to work on it.
- `/as:worktree-close [<name>]` — offers to commit leftovers, then removes the folder; the branch stays.

### docs — keeping documentation true

- Periodically, or after larger refactors: `/as:docs-check` audits `AGENTS.md` and the spec against the code without
  writing; `/as:agent-docs` and `/as:spec-docs` apply the fixes (they ask before writing).
- After updating the plugin, or when unsure: `/as:doctor` — seconds, no writes: working principles version, agent docs
  pairs, guidelines index, stylesheet versions, spec lint, stale proposals, issues, what QA scenario scripts need, tools and recommended plugins, each
  with the command that fixes it.
- `/as:guidelines <app> [topic]` — measures how the app's code does one thing (tests, endpoints, migrations, state),
  asks which variant is the target, and writes `.guidelines/<topic>-guideline.md` with rules and reference files.
- Feature pages (`docs/features/`): `/as:feature docs/features/<slug>` with a new e-mail or document records it and
  what it changes; `as:finish` updates the roadmap when a phase's proposal is merged.

### health — once a sprint or month

- `/as:health` — whole-project check: hotspots (often changed and complex code), coupling and cycles, coverage and
  test quality (missing, excessive or weak tests), dead code, duplication, dependencies, docs drift. Writes
  `docs/health/<date>.html` and a `<date>.json` snapshot with trends against the previous run, then fixes the small
  items you pick.
- Larger findings you choose are saved to `docs/issues/` (with the finding's key, so the next run closes them when
  they are gone); `/as:fix` works through them.
- `/as:health --quick` for a fast pass (git and configured tools only).

### issues — known problems

- `docs/issues/p<1-4>-<slug>.md` — one file per known problem, priority in the name (`p1` data loss or security …
  `p4` clean-up), so `ls docs/issues` is the list. Written with your consent by `as:finish`, `as:health`,
  `as:spec-docs`, `as:tech-lead`, `as:implement`, `as:docs-check` and `as:spec-tests`.
- `/as:issue [description]` — saves a problem; without a description it collects the findings from the conversation
  (for example after `/code-review` or `/claude-security`) and asks which to save.
- `/as:fix` — lists open issues by priority and effort and recommends one; `/as:fix <slug>` or
  `/as:fix 10 most important bugs`. Small ones are fixed test-first and their file is deleted in the same diff;
  larger ones get a change proposal. It also starts on its own when you ask to fix the saved problems ("fix the most
  important bugs").

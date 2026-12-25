# Absolut Skills

A workflow for **Claude Code** and **Codex**: commands that take a change from idea to merged PR — design with a
tech lead, a plan saved in the repository, step-by-step implementation, a finishing pass that keeps the spec and docs
true — plus periodic health checks that feed the next round of fixes. Shipped as one plugin, `as`, from the
`absolut-skills` marketplace.

| Host | Invocation |
|------|------------|
| Claude Code | `/as:<skill>` |
| Codex | `$as:<skill>` |

Examples below use the Claude Code syntax; in Codex replace `/as:` with `$as:`. Not sure where to start? Run
`/as:help` (or `/as:help flows`).

## Installation

Repository: <https://github.com/AbsolutSystems/absolut-skills>

### Claude Code

Inside Claude Code:

```text
/plugin marketplace add AbsolutSystems/absolut-skills
/plugin install as@absolut-skills
```

or from the shell:

```bash
claude plugin marketplace add AbsolutSystems/absolut-skills
claude plugin install as@absolut-skills
```

Restart the session, then check: `/as:help`. Update later with `/plugin marketplace update absolut-skills`.

### Codex

```bash
codex plugin marketplace add AbsolutSystems/absolut-skills
codex plugin add as@absolut-skills
```

Then check: `$as:help`. Update later with `codex plugin marketplace upgrade`.

### Local development

Point either host at a local clone instead of `AbsolutSystems/absolut-skills`, e.g.
`claude plugin marketplace add ./absolut-skills` or `codex plugin marketplace add ./absolut-skills`.

## Which command when

| I want to… | Command |
|------------|---------|
| start with a repository (agent docs, spec, plugins) | `/as:init` |
| design a feature, investigate a bug, choose between options | `/as:tech-lead` (also starts on its own) |
| analyse and price a client's feature request | `/as:estimate` |
| reach a goal: agree it, plan the way, have it built and checked against the goal | `/as:goal` |
| talk through the direction of a whole application or a large module and split it into stages (one feature each) | `/as:roadmap` |
| keep a feature's why, acceptance criteria, user flow (with mockups to choose from), roadmap and sources (PDF, e-mails) in one place | `/as:feature` |
| settle how the application looks once (directions to choose from, tokens, components, patterns), so every screen follows it | `/as:design-system` |
| continue an approved plan, also in a new session | `/as:implement` (also starts on its own) |
| deliver a whole documented feature, or fix all saved problems, unattended (e.g. overnight) | `/as:deliver` |
| deliver several features or groups of issues at once, each checked by a second model (inside the Orca app) | `/as:orca-leader` |
| wrap up a feature before the PR (simplify, review, spec, tests, docs) | `/as:finish` (also starts on its own) |
| review my branch, or a teammate's PR (verified findings, comments on GitHub) | `/as:review` / `/as:review <PR>` (also starts on its own) |
| explain a change, a module or a feature's logic to a person (HTML with diagrams, worked examples) | `/as:explain` |
| save a problem to fix later (also findings of `/code-review`) | `/as:issue` (also starts on its own) |
| fix the saved problems, most important first | `/as:fix` (also starts on its own) |
| check whether agent docs and spec still match the code (no writes) | `/as:docs-check` |
| quick check that this repository is set up and up to date for `as`, and the recommended plugins | `/as:doctor` |
| write an app's guidelines (testing, architecture, api…) from the conventions its code follows | `/as:guidelines` |
| update agent docs / the spec | `/as:agent-docs` / `/as:spec-docs` |
| see which spec scenarios have no tests | `/as:spec-tests` |
| check a delivered feature before merging: evidence per criterion, assumptions that need me, unrequested changes | `/as:audit` |
| check the running web app in a browser (criteria, journeys, screenshots judged) | `/as:qa` |
| say what QA checks: environments, accounts, UI rules, cross-feature journeys | `/as:qa-docs` |
| see how an area of the running web app is to use (walked as its users, findings with screenshots) | `/as:ux` |
| review the health of the whole project | `/as:health` |
| work on several branches at once | `/as:worktree-create` / `/as:worktree-close` |
| learn how it all fits together | `/as:help flows` |

## How to work with `as`

Three ideas run through every command:

- **State lives in files, not in the conversation.** A plan is a checklist in `docs/spec/changes/<slug>.md`, a known
  problem is a file in `docs/issues/`, a health check is a snapshot in `docs/health/<date>.json`. Any step can continue in a new session or with a cheaper model.
  In Claude Code, when the session is not on Fable, `review` (also inside `finish`), `estimate`, `explain`,
  `deliver` and the skills that run the product check (`spec-docs`, `tech-lead`, `qa`, `health`) ask once whether their judgement
  subagents — reviewers and verifiers, the consistency review, the fact check, the product check, the Plan and Final
  review stages — should run on Fable; the rest stays on the session model. The
  architecture options of `tech-lead` always run on Opus, without a question.
- **Nothing is written to code before you approve a plan**, and nothing is committed by `as` — you commit at the end.
  The one exception is `as:deliver`: you hand it a whole feature or the saved issues, it decides as you would by the recommended options,
  commits each green stage locally and leaves the review (and the push) to you.
- **Docs follow the code.** `AGENTS.md` tells agents what the code cannot; `docs/spec/` describes module contracts as
  scenarios with stable IDs (`ORD-003`) that tests refer to; `docs/features/` keeps each feature's why, acceptance
  criteria and roadmap across many changes; `docs/roadmap/` keeps the direction of the whole application or a large
  module as stages, one feature each. `as:finish` keeps the spec and the feature pages current.

### 1. Onboard a repository (once)

```text
/as:init                            # AGENTS.md tree, spec for chosen modules, links, recommended plugins
```

On a large project specify 2–3 central modules first and add more later with `/as:spec-docs <path>`.

### 2. Feature or change

```text
/as:tech-lead I want customers to cancel single items of an order
    → grounds in code and spec, asks, compares options; on main offers the branch cancel-items first
    → writes docs/spec/changes/cancel-items.md with ## Plan
    → implements a small change after approval, or hands off to plan mode
/as:implement                       # (new session) continues the first unticked step of the plan
/as:finish                          # simplify, review, merge the proposal into the spec, missing tests, docs
/commit-commands:commit-push-pr     # commit, push, open the PR
/as:review 571                      # a teammate reviews the PR: verified findings as GitHub review comments
```

`as:tech-lead` also starts on its own when you describe a feature or ask "how should we…". A small change in one
module gets a short plan without a proposal.

### 3. Client feature request to estimate

```text
/as:estimate docs/requests/cancel-items.md     # or paste the client's e-mail after the command
    → reads the request, grounds it in code and spec, flags gaps, conflicts and better alternatives
    → step plan priced min / likely / max h (developer who knows the code + AI agent)
    → docs/estimates/cancel-items/analysis.md (internal) and client.md (PRD, estimate, questions, suggestions)
/as:estimate docs/estimates/cancel-items       # revision with the client's answers
/as:tech-lead docs/estimates/cancel-items      # accepted: plan from the analysis, then the feature flow
```

### 4. Feature documentation and roadmap

```text
/as:feature cancel single items — order in the attached PDF, e-mail below   # or docs/estimates/<slug>, or a legacy folder
    → saves the sources verbatim in docs/features/cancel-items/sources/ (PDF, .xlsx + its text, pasted e-mails)
    → docs/features/cancel-items/index.md: why, acceptance criteria linked to module scenarios, the user flow
      (screens, steps, empty and error states), phases, decisions
    → on request, HTML mockups of the screens in the application's own look, 2–3 versions behind tabs — you pick one
/as:tech-lead docs/features/cancel-items       # plans the next phase as a change proposal → the feature flow
/as:feature docs/features/cancel-items         # a new e-mail or document: records it and what it changes
```

`as:finish` marks the phase done on the feature page and corrects what the branch made false on any feature page
(a non-goal it delivers, a user flow step it changed), with your approval; "read `docs/features/<slug>/index.md`" is the briefing for any
later session.

Or let `/as:deliver docs/features/cancel-items` run the whole roadmap unattended (see [`deliver`](#deliver--a-whole-feature-or-all-issues-unattended)).

Bigger than one feature — a whole application, a large module, a direction? Start one level up:

```text
/as:roadmap customers should manage their own orders without writing to support
    → what exists today, then a product-level discussion: users, capabilities, rules, order — no technical design
    → sizes it: one feature → sends you to /as:feature; several → a roadmap
    → docs/roadmap/customer-self-service/index.md: direction, agreed capabilities, decisions, stages (one feature each),
      the map of screens; on request, mockups of the application's frame
/as:design-system                                # a new application: settle its look before the first feature's mockups
/as:feature docs/roadmap/customer-self-service   # documents the next planned stage as a feature, linked both ways
/as:roadmap docs/roadmap/customer-self-service   # later: refresh stage statuses, record what changed in the direction
```

### 5. Bug

```text
/as:tech-lead why are refunds sometimes doubled?
    → reproduces, finds the violated or missing scenario, verifies hypotheses, root cause
    → failing test first, then the fix after you approve the plan (or saved to docs/issues/ if you defer it)
/as:finish
```

### 6. Known issues

```text
/as:issue                           # after /code-review, /claude-security or a review: save the findings you defer
/as:fix                             # open issues by priority, recommends one, fixes it and deletes its file
/as:fix 10 most important bugs      # ... or a selection, one by one; larger ones get a proposal → /as:implement
```

Every skill that finds a problem it does not fix now (`review`, `health`, `spec-docs` "rule or bug?",
`tech-lead` bug, `implement`) offers to save it as `docs/issues/p<1-4>-<slug>.md` — priority in the file name, so
`ls docs/issues` is the list. Fixed means deleted, in the same diff as the fix.

**Product check.** That the code does something is no proof it was wanted. Before behaviour is written into the
spec (`spec-docs`, a `tech-lead` proposal, `finish`), after a QA run (`qa`) and over the whole spec (`health`), a separate product-owner
subagent asks one thing: does this harm the people who use the product — a ticket saved without its author, input
dropped silently, a dead end. What it flags is offered as a `bug` issue, never specified; a written rule it
doubts is a question to you, never a silent edit.

### 7. Health check (once a sprint or month)

```text
/as:health                          # report + snapshot in docs/health/, fixes the small (S) items you pick,
                                    # saves the larger ones you choose to docs/issues/
/as:fix                             # later: the Known issues flow
```

An issue from health keeps the finding's key, so the next `/as:health` shows it as tracked and closes it once the
finding is gone.

### 8. Parallel work

```text
/as:worktree-create feature-x       # new branch + folder ../<repo>-worktrees/feature-x; open a new session there
/as:worktree-close feature-x        # offers to commit leftovers, removes the folder, keeps the branch
```

### 9. Keeping docs true

```text
/as:doctor                          # seconds: principles version, agent docs pairs, guideline index, spec lint, plugins
/as:docs-check                      # audit AGENTS.md, .guidelines and the spec against the code, no writes
/as:guidelines backend testing      # the testing guideline from how the backend's tests are written
/as:agent-docs                      # apply: refresh AGENTS.md / .guidelines (asks before writing)
/as:spec-docs                       # apply: refresh the spec (asks before writing)
/as:spec-tests                      # which scenarios have no tests
```

### 10. Checking the app in a browser (web apps)

```text
/as:qa-docs                         # once: docs/qa/ — environments, test accounts, app-wide UI rules, journeys
/as:qa branch                       # app running: click through what the branch touches, report in docs/qa/runs/
/as:qa docs/features/cart           # a feature's acceptance criteria; /as:qa journeys for the cross-feature paths
/as:qa explore checkout             # try to break one area
/as:qa-docs                         # later: drift, outdated journeys, issues about docs/qa/, last result of every criterion and journey
```

An executor subagent clicks each scenario and keeps screenshots, console errors and failed requests; a separate judge
decides from that evidence alone. Failures are offered as issues (the Known issues flow). Needs the `playwright`
plugin (Claude Code) or the Playwright MCP server (Codex); only local or listed test environments, never production.

`as:qa` asks whether what is written works. To see what an area is like to use — also where nothing is written:

```text
/as:ux checkout                     # app running: walks the area as 2–4 personas, each with a goal in their own words
    → a walker per persona records what it looked for, where it hesitated or got lost, a screenshot per step
    → a separate reviewer reports what costs the user: orientation, consistency, feedback, dead ends, wording, effort
    → docs/ux/<date>-checkout.md; findings offered as ux issues, larger themes as material for /as:roadmap
```

It reviews flow and behaviour, not visual design, and changes no code.

### Plan mode and other plugins

In Claude Code, `as:tech-lead` hands medium and large changes to **plan mode** (Shift+Tab): Claude plans without
editing and implements after you approve. In Codex, ask for a plan and say not to edit until you approve it.
`as` works with the recommended Anthropic plugins (`/as:help` shows which are installed): `commit-commands` for commits
and PRs, `claude-security` for security-sensitive changes, `frontend-design` for one-off pages outside an application's
design system (`as:design-system` settles the application's own), `playwright` for `as:qa` and `as:ux`.

### What gets written where

| Path | Written by | Contents |
|------|------------|----------|
| `AGENTS.md`, `CLAUDE.md` | `init`, `agent-docs`, `finish` | What agents must know that the code does not say |
| `<app>/.guidelines/` | `guidelines`; drift fixes and the index by `agent-docs` | Per-topic rules for new code and reference files to copy |
| `docs/spec/**/*.md` | `init`, `spec-docs`, `finish` | Module contracts: requirements and scenarios with IDs |
| `docs/spec/changes/<slug>.md` | `tech-lead`, `implement` (ticks) | Open change proposal: decision, scenarios, `## Plan` |
| `docs/spec/changes/archive/` | `finish` | Merged proposals — the decision log |
| `docs/features/<slug>/` | `feature`; phase status by `tech-lead`, `finish`; `delivery.md` by `deliver`; `acceptance.md` and `acceptance/` by `audit` | Feature page (why, acceptance criteria, user flow, roadmap, decisions), `sources/` kept verbatim and optional `mockups/` |
| `docs/roadmap/<slug>/` | `roadmap`; a stage's feature link by `feature` | Product direction of an application or a large module: agreed capabilities, decisions, stages (one feature each) and `sources/` |
| `docs/design/` | `design-system` | Design system: `index.md` (context of use, tokens with contrast, components and where they live, patterns, decisions), `mockups/` (key screen, specimen) and `sources/` |
| `docs/estimates/<slug>/` | `estimate` | Client request analysis and hour estimate: `analysis.md` (internal), `client.md` (to send) |
| `docs/deliveries/<branch>.md` | `deliver` | Report of an unattended issues run |
| `docs/issues/p<1-4>-<slug>.md` | `issue`, `review`, `explain`, `finish`, `health`, `spec-docs`, `tech-lead`, `implement`, `docs-check`, `spec-tests`, `qa`, `qa-docs`, `guidelines`, `ux`, `design-system`; deleted by `fix`, `finish`, `health`, `deliver`, `qa-docs` (issues whose fix is in `docs/qa/`) | Known problems not fixed yet, one file each, priority in the name |
| `docs/explain/` | `explain` | HTML pages explaining a change, a module or a feature's logic, with `explain.css` |
| `docs/health/` | `health` | Dated HTML reports, JSON snapshots, index with trends |
| `docs/qa/index.md`, `docs/qa/journeys.md` | `qa-docs` | Environments, test accounts (variable names), roles, app-wide UI rules, journeys |
| `docs/ux/` | `ux` | Dated UX review reports with the screenshots of findings; other screenshots in gitignored `.qa/` |
| `<scripts directory>` named in `docs/qa/index.md` (e.g. `e2e/qa/`) | `qa` (scripts); `qa-docs` (configuration, fixture) | One Playwright script per scenario that passed, replayed by later runs and in CI |
| `docs/qa/runs/` | `qa` (also inside `deliver`) | Browser run reports with the screenshots of failures; other screenshots and the HTML evidence page in gitignored `.qa/` |

## Commands

| Command | Arguments | When |
|---------|-----------|------|
| `/as:help` | `[which\|flows\|onboarding\|plan\|build\|review\|finish\|commit\|worktree\|docs\|health\|issues]` | How to work with `as` |
| `/as:init` | `[path] [--spec <path>… \| all] [--no-spec] [--lang en\|pl]` | Once per repository |
| `/as:tech-lead` | `<feature, bug or question>` \| `docs/estimates/<slug>` \| `docs/features/<slug>` | Before any non-trivial change |
| `/as:estimate` | `<request text or file> [--lang en\|pl]` \| `docs/estimates/<slug>` | Client asks for a feature quote; revision after answers |
| `/as:goal` | `<goal>` \| `docs/roadmap/<slug>` \| `docs/features/<slug>` | A goal to reach, not yet a list of features; again after each merged wave |
| `/as:roadmap` | `<direction>` \| `docs/roadmap/<slug>` `[--lang en\|pl]` | A whole application or a large module: direction and stages before the features are known |
| `/as:feature` | `<description, files>` \| `docs/features/<slug>` \| `docs/estimates/<slug>` \| `docs/roadmap/<slug> [stage]` \| `<legacy folder>` `[--lang en\|pl]` | A feature spanning several changes, a roadmap stage, or new client material |
| `/as:design-system` | `[files \| notes] [--lang en\|pl]` | Once per application, then on a rebrand or a new component |
| `/as:implement` | `[slug] [--step <n>]` | Execute an approved plan, in any session |
| `/as:deliver` | `docs/features/<slug>` \| `docs/issues [request]` `[--max-stages <n>]` | A documented feature or the saved issues, delivered unattended |
| `/as:orca-leader` | `<docs/features/<slug> \| docs/issues [request]>…` | Several deliveries at once in Orca worktrees |
| `/as:audit` | `docs/features/<slug> [base]` | Feature delivered, before you review and merge it |
| `/as:finish` | `[base] [--no-simplify] [--no-review] [--no-tests] [--no-docs]` | Feature done, before the PR |
| `/as:review` | `[<PR number or URL> \| <base>] [context]` | Review your branch, or a teammate's PR |
| `/as:explain` | `[branch [base] \| <PR> \| <path> \| docs/features/<slug> \| "<question>"] [--for dev\|business] [--lang en\|pl]` | Explain code to someone who did not write it |
| `/as:issue` | `[problem description]` | Save a problem you will not fix now |
| `/as:fix` | `[slug or request]` | Work through `docs/issues/`, most important first |
| `/as:health` | `[path] [--quick] [--since <period>]` | Once a sprint or month |
| `/as:worktree-create` | `<name> [from <branch>]` | Start parallel work |
| `/as:worktree-close` | `[<name>]` | Parallel work done |
| `/as:doctor` | — | After updating `as`, or when unsure the repository is up to date |
| `/as:docs-check` | `[path]` | Audit agent docs and spec, no writes |
| `/as:agent-docs` | `[path] [--depth <n>]` | Agent docs refresh |
| `/as:guidelines` | `[app path] [topic …]` | An app without guidelines, or ones that no longer match the code |
| `/as:spec-docs` | `[path] [--lang en\|pl]` | Spec refresh |
| `/as:spec-tests` | `[path]` | Scenario test coverage |
| `/as:ux` | `<area \| URL> [--env <name>]` | App running: how an area is to use, through its users' eyes |
| `/as:qa-docs` | `[area \| path]` | Once, then after features change: what browser QA checks |
| `/as:qa` | `docs/features/<slug>` \| `journeys` \| `<journey ID>…` \| `branch [base]` \| `explore <area>` `[--env <name>]` | App running: check it in a browser |

## Skills in detail

### `help` — how to work with `as`

Confirms the plugin is installed, lists `as` skills, and walks through the workflow: onboarding, planning in plan
mode, building, review, commit, keeping docs true, and how the commands chain into flows. Which recommended plugins
are installed is reported by [`doctor`](#doctor--is-this-repository-up-to-date-with-as).

```text
/as:help                            # everything
/as:help flows                      # one topic: which | flows | onboarding | plan | build | review | finish | commit | worktree | docs | health | issues
```

### `doctor` — is this repository up to date with `as`?

A read-only check that takes seconds: no subagents, no analysis of the code. It reports, each with the command that
fixes it: the working principles block (missing, older version → `as:init`, customised, declined), `AGENTS.md`
without `CLAUDE.md` or with a symlink, `.guidelines/` files missing from the app index or listed but absent,
outdated copies of `health.css` / `explain.css`, spec and feature page lint errors, change proposals untouched for 30+
days, open issues per priority, when `as:health` last ran, with `as:qa` scenario scripts what they need (the fixture copy, `@playwright/test`, the
Playwright browsers on this machine), for a Tauri app `cargo-sweep` and the
`clean:target` script (→ `as:init`), the CLI tools the skills use (`gh`, `uvx`, `npx`), and on
Claude Code the recommended Anthropic plugins
([`references/recommended-plugins.md`](references/recommended-plugins.md)) with the install command.

```text
/as:doctor
```

Whether the docs tell the truth about the code is `docs-check`; the state of the code itself is `health`.

### `tech-lead` — design partner (starts on its own)

The only `as` skill Claude may start by itself: when you want to discuss a feature, investigate a bug, or choose
between technical options. It behaves like a tech lead:

1. **Grounds** the topic in code, `AGENTS.md` and the spec before asking anything: parallel exploration subagents
   trace the flow and name the key files, which it then reads itself.
2. **Clarifies** with targeted questions, and challenges the request when a smaller or existing solution fits.
3. **Compares** 2–3 architectures from parallel subagents (minimal change / clean boundaries / scale), each naming
   the design pattern it applies (the project's own first; a bespoke one says why no pattern fits), and recommends one.
4. Records the **decision and proposed scenarios** in `docs/spec/changes/<slug>.md` — module pages keep describing
   current behaviour until `as:finish` merges the proposal and archives it in `docs/spec/changes/archive/` (decision log).
5. Writes the **plan** (steps, tests per scenario ID, risks), saves it as a checklist in the proposal's `## Plan`
   section (ticked as steps are done; `as:finish` checks it), and offers the **handoff**: implement directly (small),
   or switch to plan mode (medium; large gets milestones).

It sizes the task first: a small change in one module gets one recommendation and a short plan, without subagents or
a change proposal. That plan names the one fact the change is safe because of — not a list of callers — with its
evidence: a `file:line`, a walked failure path, or, for facts no type checker sees (a JSON response, a database column,
an event, a library's behaviour), a script that runs the real code; a fact it cannot prove is marked `unproven` with
the cheapest check ([levels](skills/tech-lead/references/safety-fact.md)).

Bugs follow their own path: reproduce, find the violated or missing scenario, verify hypotheses (two that failed on
one assumption → that assumption is tested, and a known pattern for the problem considered, before a third), root cause and the safety fact of the fix, then a
failing test first; after you approve the plan it implements the fix and suggests `/as:finish`. A bug you defer is
saved to `docs/issues/` with its root cause. No production code is written before you approve the plan.

With `docs/estimates/<slug>` it plans a client-accepted `as:estimate` from its analysis: re-checks the listed code,
asks only the open client questions, and starts from the estimate's steps, warning when the plan exceeds its `max`.

Asked to make something faster ("export is slow"), it follows the Performance path
([steps](skills/tech-lead/references/perf.md)): the sentence it expects to report, a baseline of at least 5 runs
(median and range, errors counted, the work confirmed to run), the limiter taken from a profile — not guessed — then
the smallest change there after your approval, the same measurement after, and a verdict first: faster, slower, no
measurable difference (the change is reverted) or inconclusive, with the reason. A deferred problem becomes a `perf`
issue.

Asked to fix known problems ("fix the most important bugs"), the agent starts `as:fix` on its own; `/as:tech-lead`
called with such a request follows `as:fix` over `docs/issues/` too.

```text
/as:tech-lead I want customers to cancel single items of an order
/as:tech-lead why are refunds sometimes doubled?
```

### `issue` and `fix` — known problems

`docs/issues/` is a small file-based tracker: one Markdown file per problem not fixed yet, named
`p<1-4>-<slug>.md` — `p1` data loss, security or a blocker, `p2` a broken main flow, `p3` an edge case or a
workaround exists, `p4` clean-up — with kind, effort, evidence (file, `Class.method` and a code excerpt — no line numbers) and a suggested fix
([format](skills/issue/references/issue-format.md)). Every skill that finds a problem it does not fix now offers to
save it there; `issue` saves the ones found elsewhere.

```text
/as:issue                           # collect the findings of /code-review, /claude-security or a review, pick what to save
/as:issue cooldown starts on a failed refresh   # one problem in your words
/as:fix                             # open issues by priority and effort, recommends one
/as:fix exhaustion-divides-by-zero  # one issue by slug or title words
/as:fix 10 most important bugs      # a selection, fixed one by one
```

`fix` re-checks each issue's evidence against the current code (gone → offers to delete the file), fixes small ones
test-first after you approve the plan (with its safety fact) and deletes the issue file in the same diff, and turns larger ones into a change
proposal (`**Issue:** <slug>` in its meta line) for `/as:implement`; `/as:finish` deletes the issue when it archives
that proposal. Refactors keep behaviour (tests pin it first); removing tests needs per-test consent.

### `estimate` — client feature request analysis and hour estimate

Your analyst partner for a client's feature request. It reads the request (text, e-mail or file), grounds each
requirement in the code and spec, and reviews the request for gaps (error cases, permissions, existing data,
notifications…), conflicts with current behaviour, smaller or better alternatives and worthwhile additions. Then it
breaks the work into steps — a plan, not code — priced `min / likely / max` hours for a developer who knows the code
and works with an AI coding agent, including tests and communication. Totals and expected values (PERT, rounded up to
0.5 h) come from a script, not the model's arithmetic.

It writes two files after your approval: `docs/estimates/<slug>/analysis.md` (requirements, impact with paths,
findings, assumptions, step estimate, risks) and `client.md` in the client's language (PRD, estimate per block,
assumptions, questions, suggestions priced separately, what is not included). Run it again on the folder with the
client's answers for a new revision; after acceptance, `as:tech-lead docs/estimates/<slug>` plans the implementation
from the analysis instead of exploring again.

```text
/as:estimate <pasted request or path>
/as:estimate docs/estimates/cancel-items       # revision after the client's answers
```

### `feature` — living feature documentation

One folder per feature, `docs/features/<slug>/`: `index.md` is the page you (or an agent) read first — why, users and
goals, non-goals, acceptance criteria (`AC1…`) linked to the module scenarios that realise them, a roadmap of phases
(each one change proposal), decisions and a list of sources; `sources/` keeps the material verbatim — the client's
PDF, spreadsheets (with their text extracted by a script), pasted e-mails and meeting notes. The page is a
distillate: every criterion and decision links its source, so a later e-mail that changes something is recorded as a
decision, not lost.

It starts from a description with files or pasted text, from an accepted estimate, from an existing feature (rebuilt
from the code and archived proposals), or from a legacy documentation folder (each file mapped to a feature and a
role, moved with `git mv` after your approval). `as:tech-lead docs/features/<slug>` plans the next phase, `as:finish`
marks it done; `spec_lint.py` checks links, sources and that phase statuses match their proposals.

For a feature with a user interface the page also holds the user flow, and — when you say yes to its question —
mockups in `mockups/`: static HTML, in the application's own look when it already has screens (built from its styles
and nearest screen), plain wireframes when it does not. Where there is a real choice you get 2–3 versions: open
`mockups/index.html`, switch with the bar at the top (each version fills the whole page), and answer "C" or "C with
the button from A". The chosen version stays and becomes a decision, the others are deleted. A mockup illustrates
the flow; the text is the contract, and `as:implement` builds the screen from the project's components.

```text
/as:feature <description, files, pasted e-mail>
/as:feature docs/features/cancel-items         # new material or roadmap change
/as:feature docs/old-specs                     # map a legacy folder
```

### `design-system` — how the application looks, settled once

Applications get one design system, not a new look per screen. `docs/design/index.md` holds the context of use
(who, where, in what light), the tokens (colour with contrast checked by a script, type, spacing, shape, elevation,
motion), the components with the file each lives in, the patterns for loading, empty, error and destructive states,
writing rules and the decisions behind them; `docs/design/mockups/specimen.html` shows every token and component.

For a new application you get 2–3 versions of its key screen in different visual directions (density, typography,
colour strategy, shape), with real content, in the same viewer as feature mockups: pick one or a mix. For an existing
application it writes down what the code already uses (read-only subagents count tokens, raw values and components),
asks which of the duplicates stays and offers the rest as `refactor` issues. It writes documentation only; tokens
reach the code through `as:tech-lead`.

Once it exists, the root `AGENTS.md` links it (`as:agent-docs`), feature mockups are drawn in it, `as:tech-lead`
names its components and tokens in plan steps, `as:implement` treats a missing one as a deviation, and the UI lens of
`as:review` reports departures from it.

```text
/as:design-system                              # new application, or write down the existing one
/as:design-system brand-book.pdf               # with brand material
```

### `implement` — execute the approved plan

Continues the `## Plan` of the branch's change proposal in any session — also a new one, or with a cheaper model,
because the plan and scenarios live in the file, not in the conversation. For each unticked step: tests first for
`error` and `edge` scenarios (tagged with scenario IDs), code, checks, tick `- [x]`. When the plan turns out wrong, it
stops and proposes an edit to `## Plan` instead of improvising. Nothing is committed; then `/as:finish`.

```text
/as:implement                       # the proposal of this branch, first unticked step
/as:implement cancel-items --step 3
```

### `deliver` — a whole feature or all issues, unattended

Hand it a feature page and leave (overnight): it asks its questions at the start — open questions with a recommended
answer each, branch, green checks, permissions that will not prompt — then loops without asking. Each stage runs in a
fresh subagent and follows an existing skill: `tech-lead` plans the next phase, `implement` builds a milestone,
`finish` reviews, merges the proposal and adds contract tests, `fix` closes the issues the run saved, and a final review
covers the whole branch; when the project has `docs/qa/`, a QA stage then checks the app in a browser with `qa` and
the failures it finds go back into the loop as issues. Where those skills would ask, it takes the recommended option and records it as an
assumption (`Assumed by as:deliver` in the proposal), judging as the product's owner would. A reviewer's question
for the author is answered the same way: a gap it reveals is fixed or saved as an issue, a choice is made and
recorded; only a human-only decision reaches the report's open items. Every green stage is a local commit; nothing is pushed.

It stops when all phases are done, checks are green, `spec_lint.py` is OK, the new scenarios have tests, the review has
no Must finding, no p1–p3 issue from the run is open, the last QA run has no failure and the acceptance card of the closing audit
(see [`audit`](#audit--the-acceptance-card-by-someone-who-did-not-build-it)) has no unshown criterion or conflicting assumption — or earlier, at a decision only a human may take (acceptance
criteria, data deletion, a new external service, a breaking public contract), at checks it cannot repair (the stage's
changes go to a stash), when it stops making progress, or at `--max-stages`. A problem fixed in the run that comes
back gets one more Fix stage, which first names the assumption the earlier fix rested on and checks it; back a second
time, it is saved as an issue (a feature run stops, an issues run skips it). Every new test of an error or edge
scenario is checked against a deliberately broken copy of the code it covers (restored and hash-checked afterwards,
also after a crash): a test that still passes is strengthened once, then saved as an `add-tests` issue. `docs/features/<slug>/delivery.md` is the
morning report: criteria, assumptions to review first, stages and commits. Rerunning the command resumes.

Point it at `docs/issues` instead (optionally with a request as in `fix`: `all p1`, `bugs in orders`) and it works
through the saved problems the same way: you confirm the selection at the start, then each issue gets a Fix stage
(small ones fixed test-first, larger ones planned, implemented and finished), most important first. Issues are
independent, so one that needs a human decision or cannot be made green is skipped (its changes go to a stash) and the
run goes on. `remove-tests`, `docs` and `perf` issues are left for a human. Done when every selected issue is closed or skipped; the
report is `docs/deliveries/<branch>.md`, skipped issues with their questions first.

```text
/as:deliver docs/features/cancel-items
/as:deliver docs/features/cancel-items --max-stages 40
/as:deliver docs/issues
/as:deliver docs/issues all p1 and p2
```

### `goal` — from what you want to the proof that you got it

You talk about the outcome, not the tasks: what should change, for whom, how you will recognise it. `goal` then works
out the way with `roadmap` and `feature`, has an independent subagent look for what the plan would still miss, and
hands the first wave of features to `orca-leader` (for a single feature it asks whether plain `deliver` is enough;
outside Orca it gives you the `deliver` commands). After each wave
it reads the acceptance cards and says whether the next stages are still the right ones; you review and merge. At the
end a subagent that built nothing checks the goal itself, across the features. Gaps become issues or new stages.
Nothing is pushed or merged for you, and the state is the roadmap or feature page, so any session can continue.

```text
/as:goal customers should change their orders without writing to support
/as:goal docs/roadmap/customer-self-service   # later: continue from where it stands
```

### `orca-leader` — several deliveries at once, in Orca

Run it in a session inside the [Orca](https://orca.dev) app (orchestration enabled in Settings → Experimental). You
approve one plan; then each target gets a builder in its own worktree running `deliver`, and a reviewer on another
model that checks the result (`audit` for a feature, `review` for issues). Findings go back to the builder once; what
is still open after the second check, and every decision only you may take, comes to you in the leader's conversation.
Targets that touch the same module run one after another, at most 3 builders at once. With `docs/qa/`, the browser
check runs for one builder at a time, because worktrees share the local address. The leader reads no code and never
pushes or merges; it ends with a table of branches, their cards and the conflicts between them. For one target
without a second model, `deliver` alone is cheaper.

```text
/as:orca-leader docs/features/cancel-items docs/issues all p1
```

### `audit` — the acceptance card, by someone who did not build it

After `deliver` (or a feature built by hand) the summary you read was written by the agent that did the work.
`audit` collects the evidence per acceptance criterion — tests by scenario ID, mutation results, the QA checkpoint
and its screenshot — and hands it, with the feature page and the diff, to an auditor with fresh context that never
sees the delivery report or the commit messages. It answers three questions: is each criterion `shown`, `partly` or
`not shown`; is each assumption the delivery made `sourced` (a written line settles it the same way), a `conflict`
(a written line says otherwise) or the `owner`'s to decide (with what it changes for the user and whether it is cheap
to reverse); and what in the diff nothing written asked for. The result is `docs/features/<slug>/acceptance.md` with
one screenshot per shown criterion and a verdict: `ready`, `owner decides` or `not ready`. It changes no code;
conflicts and unshown criteria are offered as issues.

A `deliver` feature run ends with an Audit stage (issues from it go back into the loop), marked `same run` on the
card: independent context, same model. For a second model, run it on the other host in the same worktree — the card
is replaced.

```text
/as:audit docs/features/cancel-items
$as:audit docs/features/cancel-items        # Codex, for a feature built in Claude Code
```

### `qa-docs` and `qa` — the app checked in a browser

Tests check modules; nobody looks at the assembled app. `qa-docs` writes `docs/qa/`: where the app runs and how to
start it, test accounts (environment variable names, never secrets) and data, roles, app-wide UI rules (viewports,
empty, error and loading states) and journeys — cross-feature paths with readable IDs (`checkout-guest`) written
as intent ("add the cheapest product to the cart") with checkpoints a screenshot can decide. Acceptance criteria stay
on the feature pages. On later runs it reports drift, journeys a run marked outdated, criteria too vague to check,
journeys still on legacy `J<n>` IDs, and the last result of every criterion and journey. It applies its own
suggestions without asking — the uncommitted diff is the review — and asks only before adding scenario scripts,
deleting a script or saving an issue.

`qa` runs them against a local or listed test environment (never production): one executor subagent per scenario,
in sequence, clicking through the steps and saving screenshots, console errors and failed requests at every
checkpoint; then a judge subagent that never saw the run decides `PASS`, `FAIL`, `OUTDATED` (the journey lags behind
an intended change) or `BLOCKED` from that evidence and the app-wide rules. A mismatch with a feature criterion is
always a failure. The report goes to `docs/qa/runs/` with the screenshots of failures; failures are offered as issues.
For the person who wants to see what was checked, every run also writes `.qa/<run>/report.html`: one self-contained
file with a summary, every scenario, its steps and the screenshot of each step and checkpoint — failures under a red
`FAILED` banner, linked from the top, with a filter that hides the scenarios without problems.
`explore <area>` tries to break one area instead (empty and odd input, double submit, back and refresh, narrow
screens). Web applications only.

An agent walking every scenario on every run is slow and costs tokens for paths that have not changed. With a
`## Scripts` section in `docs/qa/index.md` (set up by `qa-docs`: a directory, a Playwright configuration and a small
fixture), `qa` keeps each scenario that passed as a Playwright script — one `checkpoint('<ID>', …)` per checkpoint,
controls found by role and label. A recorder writes it from what the executor did; a separate script check accepts
it only if every checkpoint asserts its expected outcome; then it is certified with fingerprints of the file and of
the expected outcomes as written. Later runs replay certified scripts and send to the browser only what is red
(a failure, a console error, a 5xx), edited since, or whose criterion or journey was rewritten — there the judge
decides, as always, and a script is repaired only when the scenario still passes: steps and locators may change,
the assertions of an unchanged checkpoint may not. The scripts are ordinary end-to-end tests and run in CI with the
same command. A replay does not see layout rules or what the product check looks for: choose the full pass in the
browser from time to time.

To turn scripts on, run `/as:qa-docs` and answer yes to its scripts question — the project needs `@playwright/test`
(it asks before adding it) and test data that a command can reset; run `npx playwright install` once per machine
(`as:qa` checks that the browser starts before it executes anything, and asks whether to install or go on without
scripts).
Then run `/as:qa` as before: when certified scripts exist, its start question offers the replay (recommended) or the
full pass. On Codex the sandbox needs network access for the replay (see `references/codex-tools.md`).

```text
/as:qa-docs
/as:qa branch
/as:qa docs/features/cart --env staging
/as:qa checkout-guest refund-partial
/as:qa explore checkout
```

### `init` — onboard a repository

Runs `agent-docs`, then `spec-docs`, then links the spec from `AGENTS.md`, sharing one inventory and one round of
questions. Asks for approval before writing each part. On a brownfield project start with a spec for 2–3 central
modules and extend it later with `spec-docs`.

```text
/as:init                            # inventory, then asks which modules to specify
/as:init --spec backend/orders      # spec only for the given modules (or --spec all / --no-spec)
/as:docs-check                      # audit both, write nothing
```

With your consent it adds a fixed **Working principles** block to the repo root `AGENTS.md` — rules that keep agents
from over-engineering (reuse before writing, no speculative abstractions, root-cause fixes, tests for non-trivial
logic, never cutting validation or security), from fix loops (after two failed fixes, test the assumption they
shared), from tests that pass whatever the code does (assert what callers observe, the expected value from the
requirement) and from the structural mistakes behind data bugs (validate once at the
boundary, new business decisions free of I/O, no illegal states in new models, idempotent re-runs, one owner per
piece of state). The text lives in
[`skills/init/references/working-principles.md`](skills/init/references/working-principles.md) and is updated when its
version changes; declining leaves an `off` marker so you are not asked again; `agent-docs` keeps the block untouched.
Inspired by [ponytail](https://github.com/DietrichGebert/ponytail); the architecture rules and the clone check in
`finish` by [ub-mode](https://github.com/unclebob/ub-mode); the premise and test rules, the safety fact, the Prove
step of `review`, the mutation check of `deliver` and the Performance path of `tech-lead` by
[pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT).

In a Tauri project it offers to install [`cargo-sweep`](https://github.com/holmgr/cargo-sweep) and to add
`"clean:target": "cargo sweep --time 1 src-tauri"` to `package.json`, so `src-tauri/target/` does not grow by
gigabytes with every build, and the command with its purpose to `## Commands` in `AGENTS.md`, so an agent
suggests it when `target/` grows again. At the end it checks the recommended Anthropic plugins (see `help` below)
and installs missing ones after you agree.

Order matters: `agent-docs` settles apps, modules and boundaries cheaply; `spec-docs` reuses that and asks only about
behaviour; links are added once the spec pages exist.

### `finish` — wrap up a feature

The counterpart of `init`, run after delivering a feature and before the PR. Works only on what the branch changed.

```text
/as:finish                          # changes since the merge-base with the default branch
/as:finish develop                  # compare against another ref
/as:finish --no-tests               # skip steps: --no-simplify, --no-review, --no-tests, --no-docs
```

1. **Scope** — changed files → touched modules. 2. **Baseline checks** — tests, lint, type-check, build; stops if red.
3. **Simplify**, then tests, then clones new since the base (`jscpd`, diffs of 30+ lines). 4. **Review** — also of
those clones; findings Must / Should / Nice, you pick fixes, then tests; unfixed ones can be saved to `docs/issues/`.
5. **Analysis** — one read-only subagent per touched module reports only what the diff changed: proposal status, spec
drift, new behaviour, its tests, stale docs.
6. **Spec** — merges the branch's change proposal (plan, scenarios, `Verify`, IDs still free on the default branch),
then drift in touched modules: intended (spec updated) or regression (fixed as a bug).
7. **Contract tests** — writes tests for uncovered scenarios, tagged with scenario IDs.
8. **Agent docs** — refreshes `AGENTS.md` for touched directories. 9. **Summary** — nothing is committed; next steps
in order: remaining changes (open items, `as:design-system`, `as:feature`), `as:qa branch` on the working tree, then —
when the diff touches security-sensitive code — a commit and `/claude-security` on the branch's commits, and
`/commit-commands:commit-push-pr` last.

Simplify runs before review so the review sees the code that ships. In Claude Code simplify uses the built-in `/simplify`
when the version has it; elsewhere the criteria in `skills/finish/references/review.md`. The review is
[`as:review`](#review--verified-findings-for-your-branch-or-a-pr) in branch mode.

### `review` — verified findings for your branch or a PR

```text
/as:review                          # your branch, from the merge-base with the default branch (finish runs this)
/as:review develop                  # your branch, from another ref
/as:review 571                      # a teammate's PR (or its URL), optionally followed by context for the reviewers
```

1. **Target** — branch mode: the working tree from base. PR mode: base is the PR's real base branch (`gh pr view`), the
PR head is checked out in a separate worktree `../<repo>-worktrees/review-pr-<N>`; your working copy stays untouched.
2. **Context** — the goal from the PR description, linked issues, the proposal and commits; `AGENTS.md` and spec rules;
CI. A description that does not match the diff becomes a question for the author, not a finding.
3. **Merge check and packages** — `git merge-tree` against the base; large diffs are split into packages of under 1500
changed lines each. More than 5 packages → you choose: review all, review a selection (new code, trust boundaries and
called-into packages first), or stop because the change should be split.
4. **Reviewers** — read-only subagents with disjoint scopes: correctness and security, goal and contract, UI (only
when the diff touches it). Each reports only problems the diff introduces, with a concrete failure scenario — no
style, naming or "could be cleaner"; zero findings is a valid answer. The one exception: a rule written in
`AGENTS.md` or `.guidelines/` that the diff breaks is a Should finding, quoted with its file and line.
5. **Verify** — a separate subagent checks every statement of each Must and Should finding against the code (and of a
Nice finding two lenses raised or disagreed on): `confirmed`, `plausible` (kept, marked unverified) or `refuted`
(dropped, only counted), with a correction when a detail was false and the final severity.
6. **Prove** — asked once, when there is something to prove: for every `plausible` Must and Should and every
`confirmed` Must, a prover subagent writes the smallest test that shows the failure scenario and runs it (new files
only, one after another). A failing test makes the finding `proven`, reported with the command, its output and the
output the goal requires; a passing test refutes it only with proof that the scenario reached the code (otherwise it
stays `plausible`); a race or an external system is `unprovable`, with the reason.
7. **Report** — coverage (packages reviewed of all), verdict (`ship` only with every package reviewed; `fix first` on
a `proven` or `confirmed` Must), findings with their lens, status, severity moves and attached questions, Nice
findings, questions, merge readiness.
8. **Act** — branch: you pick fixes, then tests (a `proven` finding's fix starts from its test; the test of one you
do not fix moves into the issue's evidence); unfixed ones can be saved to `docs/issues/`. PR: drafts of inline
review comments and a summary, posted to GitHub only after you approve them (`COMMENT` by default; a `proven` finding is
stated with its test and output, and no file the provers wrote stays in the PR's tree; the summary ends with a line
saying an AI wrote the review, e.g. `🤖 Review wygenerowane przez Claude (as:review)`); then it offers to remove the
worktree.

### `explain` — code explained to a person

```text
/as:explain                         # the current branch's change, for a reviewer
/as:explain 571                     # a pull request: code read in a separate worktree, page written here
/as:explain src/billing             # how a module works, for a newcomer
/as:explain "how is the invoice total calculated?"
/as:explain docs/features/fees --for business   # the feature's logic on worked examples, to check with the client
```

Writes one HTML page to `docs/explain/<kind>-<slug>.html` (styled by `explain.css`, Mermaid diagrams rendered in the
browser; print to PDF to send it). Read-only subagents research in parallel — one structure inventory per touched
module (cheap model, every item with a quoted line as evidence) and one tracer per flow; diagrams are drawn only from
evidenced items. A separate fact-check subagent then checks every claim on the written page against the code and the
sources: refuted claims are removed or corrected, unclear ones reworded or moved to open questions. The page follows
fixed sections per kind:

- **change** — what and why, scope and what is not covered, before/after, an architecture delta when the structure
  changes (one diagram of both states: added, removed, moved and changed components marked), how it works, worked
  examples when the change calculates or decides by thresholds, data and migrations, tests, risks. It explains, never
  judges: findings belong to `as:review`. For a PR it offers to remove the worktree at the end, after you confirm.
- **module** — context, main flow, rules with scenario IDs, examples, errors, a code map.
- **feature** — cards with concrete numbers (basic cases, changes after entry, edge cases), a matrix of all of them,
  validation messages, a diagram of how the number is made, open questions.

Every number names its source: a test's expected value, a value from `sources/`, or a calculation written as a
spreadsheet cell formula; the fact check also recomputes the formulas and checks each status. A hand calculation is
`to-confirm`; a code result that disagrees with a source or a
criterion is `differs` and is offered as an issue. Labels are in the language of the problem ("Reserves the contract's
pool"), never method names; developer detail on a business page is folded away.

### `health` — periodic project health check

Looks at the whole project, not one branch: where the code is complex *and* often changed (hotspots — the best
review and refactoring candidates), how modules are coupled (cycles, hidden change coupling from git history), where
tests are missing and where there are too many or weak ones, dead code, duplication, vulnerable or outdated
dependencies, and docs drift.

```text
/as:health                          # full check, report, then fix the small items you pick
/as:health --quick                  # git + already configured tools only
/as:health backend --since "6 months"
```

Tools: first what the project already has (JaCoCo, ArchUnit, dependency-cruiser, knip, …); missing ones run once
without being added to the project (`uvx lizard`, `npx madge`, `npx jscpd`, osv-scanner, …) only with your consent;
git history and code reading always (churn, change coupling and frequently fixed tests are computed by
`skills/health/scripts/git_signals.py`). The report goes to `docs/health/<date>.html` with a `<date>.json` snapshot, so
the next run shows what improved or got worse. Small findings are fixed with tests before and after; tests are
removed only with per-test consent; larger findings you choose are saved to `docs/issues/` (with the finding's key)
for `/as:fix`, and the next run deletes the issues whose findings are gone.

### `worktree-create` / `worktree-close` — parallel branches in git worktrees

Work on several branches at once, each in its own folder next to the repository (`../<repo>-worktrees/<name>`).

```text
/as:worktree-create feature-x               # new branch feature-x from the current branch
/as:worktree-create feature-x from develop  # ... from develop (local, or origin/develop)
/as:worktree-close feature-x                # close by branch or folder name
/as:worktree-close                          # close the worktree you are in
```

`worktree-create` stops if the branch is already checked out elsewhere, asks before reusing an existing branch, and
offers to copy ignored `.env*` files (also from app directories) from the main worktree and to install dependencies.
`worktree-close` offers to commit uncommitted changes,
shows unpushed commits and ignored files that will be deleted, and after your confirmation runs `git worktree remove`
(never `--force`). The branch is never deleted.

### `agent-docs` — documentation tree for coding agents

Builds and keeps up to date the smallest set of docs that changes what an agent does: commands, rules the code does not
enforce, target vs legacy conventions, internal libraries and pitfalls. It does not describe the code (stack, public API,
dependencies): agents read that themselves, and context files that repeat the repository make agents explore more and
cost more without solving more tasks ([Gloaguen et al., 2026](https://arxiv.org/abs/2602.11988)). Each line must pass
the **line test**: without it, an agent would do something wrong or have to guess. The code analysis mainly produces
questions for the team — their answers are the valuable part.

```text
/as:agent-docs                      # whole repository: analyse, ask, report, write after approval
/as:agent-docs backend              # limit the run to one subtree
/as:agent-docs --depth 3            # deepest directory level that may get its own AGENTS.md (default 4)
```

In Codex use `$as:agent-docs` with the same arguments.

Resulting layout (example monorepo):

```text
AGENTS.md                           # one sentence + map: backend/, frontend/, ... + repo-wide commands
CLAUDE.md                           # @AGENTS.md
backend/AGENTS.md                   # commands, unenforced rules, internal libraries (e.g. preboot), pitfalls, spec links, guideline index
backend/CLAUDE.md                   # @AGENTS.md
backend/.guidelines/                # written by as:guidelines: rules for new code, reference files
  testing-guideline.md              # what a feature ships with, which test level for what, helpers to use
  architecture-guideline.md         # where new code goes, allowed communication
backend/src/.../modules/orders/AGENTS.md   # only because it has pitfalls or rules
frontend/AGENTS.md
...
```

How a run works:

1. **Inventory** — classifies directories (repo root / app root / module / skip) and shows the planned tree.
2. **Analysis** — read-only subagents, bottom-up (modules → apps → repo root); each reports what an agent would get
   wrong (conflicts, unenforced rules, pitfalls, missing commands) with evidence, lines to prune, drift, open questions
   and recommendations.
3. **Questions** — asks you about what code cannot tell (role of an internal library, conflicting conventions,
   unclear or legacy directories); the testing strategy and other topics go to `as:guidelines`.
4. **Report** — one row per file: `NEW` / `UPDATE` (with drift list) / `PRUNE` / `OK` / `STALE` / `MIGRATE`, plus
   recommendations that would make an agent more effective (missing scripts, env docs, reference examples…).
5. **Write** (after your approval) — minimal edits that keep hand-written sections; never deletes files without consent.
6. **Verify** — every referenced path and command exists; guideline indexes match `.guidelines/`.

Generated docs are in English. `.guidelines/` files are referenced from the app `AGENTS.md`, not `@`-imported, so they
do not fill the context until the agent needs them. Review the result with `git diff`; re-running should report `OK`.

### `guidelines` — rules for new code, from the code you have

`.guidelines/<topic>-guideline.md` tells an agent how the team writes one kind of code. `guidelines` measures the
app first — for each convention of the topic, how many places follow it and which variant the last six months of
changes use — then asks the team only what the counts cannot settle: which of two ways is the target (the other
becomes legacy: not used in new code, not migrated unless a task asks), which conventions are rules, and what the
code cannot show (what test level a feature must ship with). The file holds short imperative rules and 2–4
reference files to copy; nothing a linter, formatter or architecture test already enforces. Rules worth enforcing
with a tool are offered as issues.

```text
/as:guidelines                      # asks for the app and the topics (testing recommended first)
/as:guidelines backend testing api  # topics: testing, architecture, api, data, frontend, libraries, code-style, security
```

`agent-docs` keeps the guideline index in the app `AGENTS.md` and fixes drift in existing guidelines; `doctor`
reports an index that drifted.

### `spec-docs` — Markdown specification of module contracts

Builds a specification for people, not agents: what the system does, what each application is for, and what each
module promises to the rest of the application — requirements with Given/When/Then scenarios for happy, error and edge
paths. Scenario IDs (e.g. `ORD-003`) are stable, so tests can refer to them.

```text
/as:spec-docs                       # analyse, ask, report, write docs/spec/ after approval
/as:spec-docs --lang pl             # page content in Polish (default English)
/as:spec-docs backend               # limit the run to one subtree
```

Resulting layout:

```text
docs/spec/
  index.md                          # system: purpose, actors, apps/modules, main flows
  backend/index.md                  # app: modules and cross-module flows (monorepo only)
  backend/orders.md                 # module contract: operations, requirements, scenarios, rules, dependencies
```

Pages are Markdown formatted for people: breadcrumbs, a one-line purpose, a table of contents, requirements as quoted
SHALL sentences, scenarios marked ✅ happy / ❌ error / ⚠️ edge with Given/When/Then lists, open questions as callouts.
They read well on GitHub/GitLab, in an IDE preview and in a diff. A spec written by an earlier version as HTML is
converted to Markdown on the next run (content and IDs unchanged, links from `AGENTS.md` updated). Behaviour you
confirm as a bug is not specified: it goes to `docs/issues/` (older specs that parked bugs as open questions get them
moved).

An audit without writes is `/as:docs-check` (agent docs and spec together). `/as:spec-tests` reports which scenarios
are verified by tests (`COVERED` / `PARTIAL` / `MISSING`) and can save the gaps as issues; to make its mapping
deterministic, put the scenario ID in contract test names or tags (e.g. `@Tag("ORD-003")`,
`it("ORD-003 rejects out-of-stock order")`).

`skills/spec-docs/scripts/spec_lint.py` (Python, no dependencies) checks the spec mechanically: unique and well-formed
IDs, no ID reserved twice by parallel branches (`--against origin/HEAD`), resolving links and anchors, no leftover
HTML. Copy it into the repository and run it in CI to keep the spec consistent without an agent.

When `docs/spec/` exists, `agent-docs` links it from the repo `AGENTS.md` and lists the module pages in each app
`AGENTS.md` (links, not `@` imports), so an agent knows a module's contract before changing its behaviour. Run
`agent-docs` after `spec-docs` creates new pages.

## Development

### Structure

```text
.claude-plugin/plugin.json        # Claude Code manifest (name "as")
.claude-plugin/marketplace.json   # Claude Code marketplace "absolut-skills"
.codex-plugin/plugin.json         # Codex manifest (name "as", skills ./skills/)
.agents/plugins/marketplace.json  # Codex marketplace "absolut-skills"
skills/<name>/SKILL.md            # skill (= command) — shared by both hosts
skills/<name>/agents/openai.yaml  # Codex metadata for the skill
skills/<name>/scripts/            # stdlib-only helpers for deterministic work (optional)
references/                       # host-specific notes
tools/validate.py                 # format validation
tests/                            # tests of the validator and the scripts
```

### Adding a skill / command

1. Copy `skills/help/` to `skills/<new-name>/` (lowercase kebab-case) and replace its body.
2. In `SKILL.md`, set `name: <new-name>` and a specific `description` (when to use it, ≤1024 characters).
   For a command the user invokes explicitly, add `disable-model-invocation: true`.
3. In `agents/openai.yaml`, set `display_name`, `short_description`, `default_prompt` (`$as:<new-name> ...`);
   for an explicit-only command, set `policy.allow_implicit_invocation: false`.
4. Add a row to [`skills/README.md`](skills/README.md).
5. Run the validation.

### Validation

```bash
python3 tools/validate.py              # manifests, frontmatter, openai.yaml, links
uv run --with pytest pytest tests      # validator and script tests
claude plugin validate .               # optional: official Claude Code check
```

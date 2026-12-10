# Autopilot policy

How the stages of `as:deliver` follow the other skills with nobody to ask. The skills stay as they are; this policy
replaces their questions and approval gates.

## The rule

Wherever a followed skill says **ask**, **approve**, **confirm** or **offer**, do not ask: take the option the skill
would recommend — the recommended option, the preselected items, the smaller and more reversible change, the one that
keeps the existing contract; between equals, what serves the product's users better, as its product owner would — and
record it as an assumption:

- in the proposal, as a note under `## Open questions`:
  `> [!NOTE]` / `> Assumed by as:deliver: <question> — <choice>, because <reason>.`
- outside a proposal (finish, fix, review), in the stage report; the loop writes it to the run report.

Start-up decisions from the report and the feature page (acceptance criteria, non-goals, decisions) bind every
choice. An assumption never contradicts them.

The stronger-model question of a followed skill (`review`, see the host mapping) is never asked in a
stage: the answer given at start-up decides which stages get the stronger model.

## Human-only decisions

Do not assume these; return **blocked** with the question, the options and your recommendation:

- changing, adding or removing an acceptance criterion, a non-goal or a decision of the feature page;
- a contradiction between the feature page, its sources and the code that the page does not settle;
- deleting or irreversibly migrating user data;
- a new external service, paid dependency, licence or credential, or a security or permission model change not
  named by the feature page or the issue;
- breaking a contract used outside the repository (public API, event, file format) when the phase or the issue does
  not name it;
- opening a URL that is not `localhost` or a `local` environment of `docs/qa/index.md` (QA stage);
- a phase or an issue that cannot be delivered without one of the above.

## Per skill

**tech-lead** (Plan stage, [From feature](../../tech-lead/SKILL.md#from-feature)):

- Size: a feature phase always gets a change proposal with a `## Plan`, whatever its size (`as:finish` closes the
  phase through it). The "Beyond one feature" redirect to `as:roadmap` never applies to a phase.
- Branch: never asked — the run is already on its own branch (start-up).
- Clarify: answer from the page, its sources, the code and the start-up decisions; the rest by the rule.
- Options: run the architecture subagents when the size calls for them, then pick your recommendation; the table and
  the reason go to `## Decision` as usual.
- Product check of the draft: run it yourself, in a separate pass. A Suspect scenario → correct it in the proposal
  and record the assumption; a written rule to reconsider → the rule stays, save a `spec-gap` issue and name it in
  the report's open items (a criterion or decision that makes the phase undeliverable → blocked, as human-only).
- Write the proposal and its `## Plan` without the approval step; large changes get milestones. Set the phase
  `🔄 in progress`. No plan mode, no handoff — the loop implements it next.
- A change outside the roadmap → not this run: save it as an issue (`spec-gap`) instead of adding a phase.

**implement** (Implement stage): one milestone per stage (the whole plan without milestones). Baseline red → return
failed. A deviation that stays within the phase's scenarios and modules → edit `## Plan` (or the scenario) and record
the assumption; one that changes the scope → blocked. Do not ask between milestones — the stage ends at the milestone.

**finish** (Finish stage):

- Baseline red → return failed (the loop repairs it).
- New clones: run jscpd ephemerally without asking; if it cannot run, skip it and note it.
- Review: as in **review** below.
- Spec: proposals of this branch are confirmed; ID collision → renumber to the next free IDs; scenarios not
  implemented → keep the proposal open and add an unticked `## Plan` step for each (the loop implements them). Drift explained by the proposal or the
  feature's acceptance criteria → intended; any other drift → unintended: fix the code. Unsure → keep the spec, save a
  `spec-gap` issue.
- Feature pages: a user flow step or state, or an open question, that the stage's merged scenarios contradict →
  update the page. A non-goal, criterion or decision of this feature → human-only (blocked); of another feature →
  leave that page and add an open item for the report (`as:feature docs/features/<slug>`).
- Product check (also where `spec-docs` runs it for a new module page): run it yourself, in a separate pass. A
  Suspect item is never written as a scenario: fix the code when the fix stays within the stage's scenarios and
  modules, else save a `bug` issue (priority as suggested). A written rule to reconsider → a `spec-gap` issue and an
  open item for the report; the rule stays (changing a criterion or a decision is human-only).
- `**Verify:**` — run it if it runs locally, else leave it as an open item for the report.
- Contract tests: cover every `MISSING` and `PARTIAL` scenario of the merged proposals and the new behaviour. A new
  test that fails because the code breaks its scenario → fix the code; a scenario that looks wrong → keep the test out
  of the diff and save a `spec-gap` issue. Never weaken an assertion.
- Mutation check — for every new test of an `error` or `edge` scenario written in this stage, prove that it fails
  when the behaviour breaks:
  1. copy the production file to `${TMPDIR:-/tmp}/as-mutation/<tree>/<path in the repo>`, where `<tree>` is
     `git rev-parse --show-toplevel` with `/` replaced by `-` (one directory per worktree), and record
     `git hash-object <file>` in `<copy>.orig` next to it;
  2. make the smallest edit that breaks the scenario's behaviour (invert the guard, skip the effect), and record the
     mutated file's `git hash-object` in `<copy>.mutated`;
  3. run only that test (the module's test command filtered to it; no filter → the module's command, reading that
     test's result); it must fail;
  4. copy the file back, check that `git hash-object` matches `.orig`, then delete the copy and its two hash files.
     A mismatch fails the stage.

  The test still passes → it is weak: derive the expected value from the scenario, strengthen the assertion and
  repeat once. Still passes → save an `add-tests` issue (`p3`) with the mutation as evidence; that scenario never
  counts as covered until a later check of it reports `killed`. Report every result (`killed`, `strengthened`,
  `survived`) with the scenario ID, the file and the edit under Checks. Interactive `finish` does not run this check.
- Agent docs: apply only facts the branch made false or necessary (commands, rules, pitfalls); skip the rest.
- A module named by the proposal without a spec page → create it with the `spec-docs` procedure for that module, so
  the proposal can merge; other touched modules without a page → note them for the report.
- Do not commit — the loop does.

**fix** (Fix stage): the issues the loop selected; no list, no choice; the evidence re-check as in fix step 3 (a
misfitting priority → `git mv` without asking). `S` without a contract change → fixed here,
test-first, issue deleted; a `**Safe because:**` line that says `unproven` → run the cheapest check it names when
it is local and read-only (never a production system or a credential); otherwise, or still unproven → record it as an
assumption. An `add-tests` issue saved by a mutation check: strengthen the test, then run the same mutation check as
in **finish** and report its result under Checks (`survived` again → the issue stays). `M`/`L` or a contract change → a proposal through the tech-lead path as above (the loop
implements and finishes it); its `**Issue:**` meta line closes the issue. Evidence gone → delete the issue. A fix
that needs a human-only decision → blocked (an issues run skips the issue and goes on).

**review** (inside the Finish stage, and the Final review stage): [review](../../review/SKILL.md) in branch mode from
the run's base; inside a stage subagent its reviewers and verifiers run in sequence. More than 5
packages → review all of them. Run the Prove step without asking (provers in sequence inside the stage); a prover
that changed an existing file → stop proving and return failed with the diff (the loop repairs or sets it aside).
Act on each finding's status after the step, not on the prover's result: `refuted` → dropped; still `plausible` →
save it as a `p4` issue with "unconfirmed by as:review" in its Problem, for a human; it no longer counts as a Must or
Should finding; `proven` and `confirmed` Must and Should findings → fix them (a `proven` one starting from its test).
A finding that matches a problem the brief lists as fixed earlier in this run → do not fix it again: save it as an
issue and report it under Issues as returning (the loop runs the premise rule). Save the ones still failing after one fix attempt as issues (Must → `p2`,
`p1` for data or security; Should → `p3`). Drop Nice findings and refuted ones. Answer each question for the author
as the product owner: from the feature page, the proposal, the spec and the code, decide what serves the product's
users better —

- the answer is a gap or a defect (missing behaviour, unhandled case, inconsistent rule) → a finding: fix it when it
  stays within the stage's scenarios and modules, else save it as an issue (priority by the rubric);
- the answer is a choice (wording, default, naming, ordering) → make it by the rule and record the assumption;
- only a human-only decision goes to the report's open items, with the options and your recommendation.

A failed merge check goes to the report. The Final review stage reviews the whole diff from the base and returns
`clean` only when it fixed nothing.

**qa** (QA stage, run by the loop in the main thread): no target question — the loop names it, always with
`--env local`; the start question is skipped, and certified scripts are replayed (the run's own scenarios have none
yet, or changed ones, so they go through the browser anyway); scripts are recorded, repaired, checked and certified
without asking, a script that is not certified is removed or restored as `qa` step 5 says, and the scripts the stage
wrote are its changes — the loop commits them with the report. Playwright's browser does not start → the start-up
decision applies; without one (it started at start-up), the stage goes on without scripts, nothing is installed, and
the reason goes to the report's open items. A flaky script → a `bug` issue, `p3`, without asking; an app that does not answer is started with the `local` row's `Start`
command without asking (still no answer → QA `BLOCKED`, recorded, the run goes on); missing account variables →
those scenarios `BLOCKED`; `.qa/` is added to `.gitignore` without asking. A `FAIL` or a finding → issue without asking:
`p2` when it breaks a feature criterion or a main flow, `p1` for data loss or security, else `p3`; one per cause. A
`FAIL` the judge doubted (FAIL or OUTDATED) is still saved — the fix stage re-checks its evidence. `OUTDATED` and
`BLOCKED` → report only (for `as:qa-docs`), never fixed by editing `docs/qa/`. The product check runs on the session
model without its stronger-model question; a product note → issue without asking, as a `FAIL` (`bug`, priority as
suggested; a written rule to reconsider → `spec-gap` and an open item), so the next Fix stage takes it. The stage's log line names its report.

**audit** (Audit stage, run by the loop in the main thread, feature runs only): no target question — the feature and
the base come from the report. The auditor is a subagent with the brief alone (no subagents → a separate pass, card
`same agent`); the card's `**Auditor:**` reads `same run` — the stage has an independent context but the model that
built the feature, and the run report says that `as:audit` on another host is the stronger check. The card and its
screenshots are written without asking. Issues without asking: a `conflict` assumption → `bug`, `p2` (`p1` for data
loss or security), with the written line it breaks; a `not shown` criterion → `bug`, `p2`, or `add-tests`, `p3`, when
only the test is missing — the next Fix stage takes them, and a fix that would change a criterion, a non-goal or a
decision is blocked, as human-only. `partly` criteria, `owner` assumptions and unrequested changes are not fixed and
not saved: they are what the person reads first. An unrequested change that crosses a non-goal counts as a
`conflict`. The stage's log line names the card and its verdict.

**Issues** (any stage): saved per [../../issue/references/issue-format.md](../../issue/references/issue-format.md)
without asking, with `**Source:**` `as:deliver`, duplicates merged into the existing file. Out-of-plan problems in
nearby code are saved, never fixed in passing.

## Stage brief

```text
You are one stage of an unattended delivery (as:deliver). Nobody can answer questions.

Stage: {stage} — {target: proposal path, milestone, issue files, or base for the final review}
Run: {feature page docs/features/{slug}/index.md | issues run}
Report: {report path}
Start-up decisions and earlier assumptions: {from the report}
Checks: {test, lint, type-check, build commands}
Repair only: failing output of the previous attempt: {output}
Fixed earlier in this run: {review findings, QA failures and issues the stages table marks fixed, with their commits}
Premise only: this problem came back after {earlier fix: commit and one line}. Before fixing, state in one sentence
the assumption that fix rested on, name an observation that would come out differently if it were false, make it,
and fix from what it shows. Check whether the problem is a known class with an established pattern the earlier fix
reinvented in part; if so, fix with that pattern and name it. Report the assumption, the observation and its result under Assumptions.

Read {skill path}/SKILL.md and follow it for this stage only, with the policy in
{deliver skill path}/references/autopilot.md replacing every question and approval. If you cannot start subagents,
do their work yourself, in sequence. Run the checks before you return. Do not commit, push or switch branches.

Return exactly these sections:
- Result: done | blocked | failed (for the final review: clean | fixed)
- Changes: files changed and what each change does, in one line each
- Assumptions: each choice made by the policy, with its reason
- Issues: saved and deleted (file names)
- Checks: commands run and their result
- Blocked: the question, the options and your recommendation (only when blocked)
```

## Report

Feature run: `docs/features/<slug>/delivery.md`, in the feature page's language. Issues run:
`docs/deliveries/<branch>.md` (the branch name with `/` → `-`, e.g. `deliver-issues-2026-10-28.md`, so runs on
parallel branches never collide), in the language of the issues — never inside `docs/issues/`,
where every file is an issue. Link only files that stay — the feature page, archived proposals, the code; an open
proposal (archived later) and an issue (deleted when fixed) are named in backticks, not linked (`spec_lint.py`
checks this for the feature report).

```markdown
# Delivery: Partial order cancellation

**Feature:** [Partial order cancellation](index.md) · **Branch:** `deliver/partial-cancel` · **Base:** `a1b2c3d` · **Started:** 2026-10-27 22:10

**Result:** ⏹️ stopped — a scenario without a test, its issue is p4.

## Done criteria

| Criterion | |
|-----------|-|
| All phases done, no open proposal | ✅ |
| Checks green | ✅ |
| `spec_lint.py` OK | ✅ |
| Added and changed scenarios tested | ❌ `ORD-016`, issue `p4-ord-016-scenario-unclear` |
| Final review without Must | ✅ |
| No p1–p3 issue from this run | ✅ |
| Last QA run without FAIL | ✅ [run](../../qa/runs/2026-10-28-feature-partial-cancel.md), 2 OUTDATED for `as:qa-docs` |
| Audit without `not shown` or `conflict` | ✅ [card](acceptance.md): 🟡 owner decides, 1 assumption for you — auditor `same run` |

## Assumptions to review

- Start-up: Q2 refunds go to the original payment method (confirmed by the user).
- [Phase 2 proposal](../../spec/changes/archive/2026-10-28-partial-cancel-refunds.md#open-questions): cancelling the
  last item cancels the order.

## Stages

| # | Stage | Result | Notes |
|---|-------|--------|-------|
| 1 | Plan phase 2 | done | `partial-cancel-refunds`, 2 assumptions |
| 2 | Implement milestone 1 | done | |

## Open items

- `**Rollout:**` deploy Billing first. Set aside: none.
```

A Fix stage run under the premise rule notes `premise: <assumption> — <observation and its result>` in its row;
the loop reads it to tell a first return from a second.

The QA row reads `skipped — <reason>` when start-up skipped QA, and is left out when the project has no `docs/qa/`.
The Audit row exists only in a feature run; `## Assumptions to review` then lists the card's `conflict` and `owner`
assumptions first, with their class.

An issues run has the same sections with `**Run:** issues (<request>)` instead of `**Feature:**`, the criterion
"All selected issues closed or skipped, no open proposal" instead of the phases one, and two more sections after the
assumptions: `## Selected issues` (file names, in order) and `## Skipped issues` (file name, the question or failing
check, the options and your recommendation, the stash name) — the loop reads both on every stage.

The header (feature or run, branch, base, start) and the start-up decisions under `## Assumptions to review` are written
before the first stage; the stages table is appended stage by stage; the result, criteria, the rest of the assumptions
and open items at the end of the run (rewritten when a run resumes). Commits are in `git log <base>..`.

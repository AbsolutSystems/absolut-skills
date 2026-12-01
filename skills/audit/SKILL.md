---
name: audit
description: "Audit a delivered feature against its page before a person reviews it: for every acceptance criterion the branch delivers, collects the evidence (tests by scenario ID, mutation results, QA checkpoints and their screenshots) and has an auditor with fresh context — who sees the feature page, the diff and the evidence, never the builder's summary — decide whether it shows the criterion; classifies every assumption the delivery made as sourced, owner or conflict, with the written line that settles it, and lists behaviour in the diff that nothing written asked for. Writes the acceptance card docs/features/<slug>/acceptance.md with one screenshot per shown criterion: the page to read before merging. Changes no code. Best run on another model than the one that built the feature. Use only when the user explicitly invokes as:audit."
disable-model-invocation: true
argument-hint: "docs/features/<slug> [base]"
---

# Audit

The agent that built a feature also wrote its summary, and that summary always reads well. This skill gives the
person who merges three answers from someone who did not build it: is each acceptance criterion shown by evidence,
which of the assumptions made on the way need a human, and what was built that nobody asked for. Reads the feature
page, the delivery report, the run's proposals, the diff, the tests and the QA run; writes only the acceptance card,
its screenshots and — with consent — issues. Does not fix code, the page or the spec. Converse in the user's
language. Formats: [card](references/card-format.md), [auditor brief](references/brief.md). Host mechanics:
[Claude Code](../../references/claude-tools.md), [Codex](../../references/codex-tools.md).

Arguments (`$ARGUMENTS` in Claude Code, plain text after the mention in Codex):

- `docs/features/<slug>` — the feature to audit. None → list the feature pages with a phase archived on this branch
  and ask which.
- `[base]` — ref the branch is compared against (default: `**Base:**` of `docs/features/<slug>/delivery.md`, else
  `git merge-base HEAD origin/HEAD`, else the merge-base with `main` or `master`).

## Procedure

### 1. Scope

- Read the feature page ([format](../feature/references/feature-format.md)). **Delivered phases** are the roadmap
  phases whose archived proposal was added since the base
  (`git diff --name-only --diff-filter=A <base> -- docs/spec/changes/archive`). None → stop: this branch delivered
  nothing of the feature.
- **Criteria in scope**: the `AC<n>` those phases list. Criteria of other phases go to the card's Not delivered
  section with their phase status, unjudged.
- Record the commit (`git rev-parse --short HEAD`) and whether the tree is dirty; the audit covers the working tree
  (`git diff <base>`), and the card says so when it is dirty.

### 2. Evidence

Collect it in the main thread, mechanically — no judgement here, and nothing reworded:

- **Scenarios** — the IDs in each criterion's `**Realised by:**`. Still `planned` for a delivered phase → note it.
- **Tests** — `git grep -n '<ID>'` over the test directories: file and test name per scenario; none → `no test`.
- **Mutation** — the latest result for the ID in the delivery report's stages (`killed`, `strengthened`,
  `survived`); `—` without a report (interactive `as:finish` does not run the check).
- **QA** — the run the delivery report's QA row links, else the newest `docs/qa/runs/*feature-<slug>*.md`: the rows
  of checkpoint `<slug>/AC<n>` with result, viewport and screenshot (`.qa/<run>/…`, or next to the report for a
  `FAIL`), and the scenario's script when the row's evidence names one. A commit that changes code after the run's
  `**Commit:**` → mark the run `stale`: `git log <run commit>..HEAD -- . ':!docs' ':!.gitignore' ':!<scripts>'`, where
  `<scripts>` is the directory of `## Scripts` in `docs/qa/index.md` (left out without one) — the scripts and the
  ignore line a QA run writes are committed after it and change no code. No run → `no QA run`; a criterion with no user interface → `no UI`.
- **Assumptions** — verbatim, each with where it is recorded: the start-up decisions and `## Assumptions to review`
  of the delivery report, and every `Assumed by as:deliver` note in the delivered phases' archived proposals.
  Without a delivery report: the `## Open questions` and `## Decision` notes of those proposals that record a choice.

### 3. Auditor

One read-only subagent with the [auditor brief](references/brief.md) — a judgement subagent in the host mapping: ask
the user first, once, before starting it (inside `deliver`, its start-up answer stands). It
must not be the agent that built the feature and it never gets the stage reports, the commit messages or the summary
of the delivery report: only the feature page, the base, the evidence of step 2 and the assumptions. Without
subagents, run the brief yourself in a separate pass and mark the card `same agent`.

Before the card, open the screenshot of every criterion the auditor called `shown` on QA evidence and confirm that
its reason is visible there; a reason you cannot see becomes `partly` with "screenshot does not show it". A
screenshot that is not on this machine (`.qa/` is not committed) becomes `partly` with "screenshot not on this
machine" — never "does not show it" — and the card's Open items say to run `as:qa` here or the audit where the QA
run was made.

### 4. Card

Write `docs/features/<slug>/acceptance.md` per the [card format](references/card-format.md), replacing an earlier
card (its history is in git). The auditor's verdicts and classes go in as returned — nothing softened into a better
result. For every criterion `shown` on QA evidence, copy one screenshot (desktop first) with a shell copy to
`docs/features/<slug>/acceptance/AC<n>.png` and link it; delete the files of criteria no longer `shown`. When
`docs/spec/` or `docs/features/` exists, run `spec_lint.py` as in [feature](../feature/SKILL.md) step 6 and fix what
it reports on the card.

### 5. Issues and summary

- Offer to save (multi-select, all preselected) per [../issue/references/issue-format.md](../issue/references/issue-format.md),
  `**Source:**` `as:audit`: each `conflict` assumption (`bug`, `p2`; `p1` for data loss or security) with the
  written line it breaks as evidence; each `not shown` criterion (`bug`, `p2`, or `add-tests`, `p3`, when only the
  test is missing); a `survived` mutation not yet saved. `owner` assumptions and unrequested changes are questions
  for the person, not issues. Add the saved names to the card.
- Never change an acceptance criterion, a non-goal, a decision or a scenario to match the code.
- Summary in the conversation: the verdict line, then `conflict` and `not shown` first, the `owner` assumptions with
  what each changes for the user, the unrequested changes, the card path. Next: answer the `owner` items (a changed
  answer goes through `as:feature`), `as:fix` for the saved issues, then rerun `as:audit`.

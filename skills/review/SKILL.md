---
name: review
description: "Review a change for real defects with few false positives: your own branch before the PR (diff from base), or someone else's pull request (number or URL, in a separate worktree against the PR's real base). Three read-only reviewers with disjoint scopes — correctness and security, goal and contract, UI only when the diff touches it — report only findings with a concrete failure scenario; a separate verifier checks each Must and Should finding's statements against the code, corrects, re-rates or drops it; on request, a prover per unsettled finding runs a test for it. Large diffs are split into packages; you decide what is left out. Also checks the PR description against the diff and whether the branch merges cleanly. Own branch: you pick fixes, the rest can be saved to docs/issues/. Pull request: inline GitHub review comments, posted only after you approve them. Use when the user invokes as:review, or asks to review this branch before a PR or to review a pull request; not for a quick look at one file."
argument-hint: "[<PR number or URL> | <base>] [context]"
---

# Review

Find the defects a change introduces, and only those. A finding is worth the reader's time only when it names an input
or situation that produces a wrong outcome — or a written project rule the diff breaks — and every statement it
rests on holds in the code. Criteria and severity groups:
[../finish/references/review.md](../finish/references/review.md#review). Subagent briefs:
[references/briefs.md](references/briefs.md). Converse in the user's language. Host mechanics (subagents, asking):
[Claude Code](../../references/claude-tools.md), [Codex](../../references/codex-tools.md).

Arguments (`$ARGUMENTS` in Claude Code, plain text after the mention in Codex):

- `<PR number or URL>` — **PR mode**: someone else's pull request. Read-only on the code; the output is review
  comments on GitHub.
- `<base>` — **branch mode**: the current branch from this ref. No argument → branch mode from
  `git merge-base HEAD origin/HEAD`, else the merge-base with `main` or `master`.
- `[context]` — free text after the target (for example "focus on the migrations"), passed to every reviewer.

## Procedure

### 1. Target

Set three values the later steps use: the **merge-base** (where the change starts), the **base tip** (what it merges
into) and the **diff command**.

**Branch mode** — the change is the working tree: commits since the merge-base plus uncommitted and untracked changes.
Merge-base: `git merge-base <base> HEAD`. Base tip: `<base>` when it names a branch, else (no argument, or a commit
such as `finish`'s default merge-base) `origin/HEAD`, else `main` or `master`. Diff command: `git diff <merge-base>` (working tree against the merge-base — a three-dot diff would miss uncommitted
work), plus the untracked files from `git ls-files --others --exclude-standard`, read whole.

**PR mode** — needs `gh` authenticated for this repository (else stop and say so). `<remote>` is the git remote that
points at the PR's repository (`gh repo view --json url` matched against `git remote -v`; usually `origin`, `upstream`
when `origin` is your fork):

1. `gh pr view <PR> --json number,title,body,url,state,author,baseRefName,headRefName,headRefOid,closingIssuesReferences`.
   A closed or merged PR → ask whether to continue.
2. `git fetch <remote> <baseRefName> pull/<number>/head` (works for PRs from forks too). Base tip is
   `<remote>/<baseRefName>` — the branch the PR merges into, never an assumed `main`. Merge-base:
   `git merge-base <base tip> <headRefOid>`. Diff command: `git diff <merge-base>...<headRefOid>`.
3. The current worktree is already at `headRefOid` and clean → review in place. Otherwise check it out in a separate
   worktree so your working copy stays untouched: `<parent of main worktree>/<repo>-worktrees/review-pr-<number>`
   (main worktree as in [worktree-create](../worktree-create/SKILL.md) step 1), created with
   `git worktree add --detach <path> <headRefOid>`; on a re-review, an existing clean one is moved with
   `git -C <path> checkout --detach <headRefOid>`. All later commands run there.

Ignore generated files, lockfiles, `docs/issues/`. Show base tip, head, files and `+/-` lines. Empty diff → stop.

### 2. Context

- **Goal** — two or three sentences: what the change is for. Sources by weight: PR description and linked issues,
  change proposal of the branch (`docs/spec/changes/`), commit messages, `[context]`.
- **Rules** — the `AGENTS.md` files and `.guidelines/` on the paths of the changed files; the spec pages
  (`docs/spec/`) of the touched modules.
- **PR mode** — CI status (`gh pr checks <number>`): failing checks are noted, not reviewed; their failures are not
  findings.
- **Description vs diff** — significant changes the description does not mention, or a stated goal the diff does not
  reach, become **questions for the author**, not findings. An imperfect description is normal; raise it only when it
  hides a change or makes the goal impossible to judge.

### 3. Merge check and packages

**Merge check** — `git merge-tree --write-tree --name-only <base tip> <head>` (git 2.38+; `<head>` = `headRefOid`, or
`HEAD` in branch mode — committed work only, say so when there are uncommitted changes). Exit 0 → merges cleanly;
exit 1 → the lines after the first (the tree ID) up to the first blank line are the conflicting files; any other exit
or an error message → merge check not run, say why. Older git → skip and say so. This is merge readiness, not a
finding; the conflicting files are a risk signal for the choice of packages below.

**Packages** — a diff of 1500 or more changed lines, or 20 or more files → split it into packages of related files by
module or layer: a file with its test together, a file never split between packages, each package under 1500 changed
lines (a single larger file is its own package). The size limits a package; the number of packages follows from it.
Smaller diffs are one package.

More than 5 packages → do not choose alone. Show every package (name, files, `+/-` lines, UI or not) and the number of
subagents a full review takes (two per package, one more per package with UI files, plus the verifiers); they run in
parallel, so a full review costs tokens rather than time. Ask the user:

1. **Review all packages.**
2. **Review a selection** — show the one you propose, by the ranking below; the user can change it.
3. **Stop, the change should be split** — report the packages as the proposed split; nothing is reviewed.

Ranking for a selection, in this order:

1. packages of new code (files only added): nothing of them was ever reviewed;
2. a trust boundary: authentication and authorization, outside input, a payload sent to an external API, an
   irreversible write (migration, delete);
3. packages that other packages call into, and packages holding a conflicting file of the merge check;
4. size — last: it is only a proxy for the above.

A package that reviewed packages call into is left out only when the user says so. Every package left out is named
to the reviewers, and a finding that relies on how its code behaves is marked `rests on unreviewed <package>`.

### 4. Reviewers

For each package, in parallel, one read-only subagent per lens with the
[reviewer brief](references/briefs.md#reviewer):

| Lens | Covers | When |
|------|--------|------|
| Correctness and security | bugs, edge cases, error handling, concurrency and transactions, injection, authorization, secrets, data loss, behaviour under load | always |
| Goal and contract | the goal is reached, callers and consumers still work, spec scenarios and public API kept or intentionally changed, risky logic without a test, written project rules (`AGENTS.md`, `.guidelines/`) kept | always |
| UI | loading, error and empty states, dead controls, rendering of missing data, double submit and stale state, accessibility that blocks use, departures from `docs/design/index.md` when it exists (a raw value where a token exists, a hand-built control where the system has a component, a state that breaks its pattern) | the package has UI files |

Reviewers, verifiers and provers (step 6) are judgement subagents: where the host mapping offers a stronger model for them, ask the
user first, once — not when the skill that follows this one (`finish`, `deliver`) already has the answer.

Without subagents, run the lenses one after another in the main thread, each on its own pass over the diff.

### 5. Verify

Merge the candidates: same place and same cause → one finding; keep the lenses that raised it and the severity each
gave. Merge the questions the same way (same subject → one question); a question about a finding is attached to that
finding. Re-grade severity by the criteria, not by the reviewer's label; Nice is cost or clutter with no wrong
outcome — a candidate graded Nice only out of doubt is regraded or becomes a question.

Send to a verifier subagent with the [verifier brief](references/briefs.md#verifier) — one per file or module group,
in parallel, never the subagent that raised the finding:

- every **Must** and **Should** candidate;
- a **Nice** candidate that two lenses raised, or that one lens raised and another dismissed.

Without subagents, verify in a separate pass that re-reads the code from scratch.

- `confirmed` — keep.
- `plausible` — the verifier could not refute it, nor confirm it without running the code: keep, marked unverified.
- `refuted` — drop; keep only the count and a one-line reason for the summary.
- `correction` — rewrite the finding with the corrected fact; the report shows the corrected version only.
- The verifier's severity stands. When the final severity differs from the reviewers' label, record the move and who
  made it (`Should ← Must, lowered by the verifier`; `Should ← Nice, raised on re-grade`).

The other **Nice** candidates are not verified.

### 6. Prove

Reading cannot settle every finding; running the code can. Candidates: every `plausible` Must and Should, and every
`confirmed` Must. None → skip this step without a word.

Ask once, recommending yes: prove `N` findings by writing and running a test for each — `N` prover subagents, new
files only, one after another. Declined → the findings keep their status and "not proven" goes under not checked.

- **Branch mode** — in the working tree, provers one after another (parallel test runs collide).
- **PR mode** — in the review tree. First run the project's test command there; it does not run (dependencies
  missing) → ask once whether to install them as in [worktree-create](../worktree-create/SKILL.md) step 6; declined →
  skip this step and list it under not checked.

Before the first prover, record the tree: `git status --porcelain -uall` and a hash of tracked and untracked content,
`{ git diff; git ls-files -o --exclude-standard -z | xargs -0 git hash-object; } | git hash-object --stdin`. Then one
prover per finding with the [prover brief](references/briefs.md#prover): the smallest test or repro script that shows
the failure scenario, in the project's test location and style, run, with at most two attempts to repair the test's
own errors. It writes only new files. After each prover, the files it created are the new lines of
`git status --porcelain -uall` (not only the ones it reports); the hash taken without them must equal the record — it
does not → an existing file changed: stop the step, show the diff and ask how to restore it, never discard changes on
your own. Findings not yet proven keep their status.

| Prover result | Evidence | Finding becomes |
|---------------|----------|-----------------|
| `proven` — the test fails as the scenario predicts | the command, the output it printed, the output the goal requires | `proven` |
| `disproved` — the test passes | proof the scenario reached the code in question: an assertion that can hold only on that path, or line coverage from a tool the project already has | `refuted` (counted with the others); without that proof it stays `plausible` |
| `unprovable` — a race, an external system, no cheap test path | the reason | unchanged |

Statuses from here on: `proven`, `confirmed`, `plausible`, `refuted`. Keep, with each finding, the files its prover
created and its test code (the brief's Test code section); step 8 decides which files stay. **PR mode:** delete every
file the provers created now and check that `git status --porcelain -uall` matches the record (a file the test run
left, such as coverage output, is deleted too) — the test code lives on only in the comments.

Without subagents, prove in the main thread, one finding at a time, under the same rules.

### 7. Report

In the conversation:

- base ← head (PR: number, title, link), goal, scale, CI, merge check result;
- **coverage** — packages reviewed `N of M`; each package left out with its files and `+/-` lines;
- **verdict** — `ship` (no Must or Should, every package reviewed), `fix first` (a `proven` or `confirmed` Must), `fix or answer`
  (other Must or Should), or `partial` (no Must or Should, packages left out). With packages left out the verdict
  line repeats the coverage (`fix or answer — 5 of 9 packages`);
- **Must** and **Should** findings: file and line, the lens or lenses that raised it, what the code does, the failure
  scenario (or the broken rule, quoted with its file and line), the smallest fix, `proven` (with the command, its
  output and the required output), `confirmed` or `plausible` (with the prover's reason when `unprovable`), the severity move if any, `rests on unreviewed <package>`
  if so, and the questions attached to it;
- **Nice** findings, one line each;
- the remaining questions for the author;
- not checked: lenses skipped (no UI files), the Prove step if skipped or declined, `N` findings refuted (of them
  `M` disproved by a test).

### 8. Act

**Branch mode** — ask which findings to fix (multi-select; `proven` and `confirmed` Must preselected), and whether to
keep each `disproved` test. Then, before any fix, remove the step 6 files that will not stay: the test of a `proven`
finding not chosen (its code goes into the issue's evidence), a `disproved` test not kept, the files of `unprovable`
attempts. Before the first fix, run the test, lint, type-check and build commands from the relevant `AGENTS.md` files
and record the failures already there (inside `finish`, its step 2 did this; the failing tests of the chosen `proven`
findings are expected to turn green, not counted as added). Fix only the chosen findings, then rerun the checks; a fix
that adds a failure is reverted and reported. The fix of a `proven` finding starts from its test: it is the failing
test first, and it stays. Then offer to save the unfixed Must and Should findings as issues (multi-select, all preselected; Nice only
on request) per [../issue/references/issue-format.md](../issue/references/issue-format.md), `**Source:**`
`as:review`.

**PR mode** — never edit the PR's code. Draft one review:

- an inline comment per Must and Should finding, on the line of the new side of the diff: severity, the problem, the
  failure scenario, the suggested fix, with its attached questions; a `proven` finding is a statement with the test
  and its output, a `plausible` finding is phrased as a question.
  Written in the language of the PR description;
- the review body: goal as understood, verdict with coverage, the remaining questions for the author, merge check
  result, and the findings whose line is outside the diff. Its last line says that an AI wrote the review, naming
  the agent you run as, in the language of the PR description — for example
  `🤖 Review wygenerowane przez Claude (as:review)`. The line is not optional: it stays whatever comments are chosen.

Show the drafts and ask which comments to post (multi-select, all preselected) and the review event: `COMMENT`
(default), `REQUEST_CHANGES` (offered only with a `proven` or `confirmed` Must), or `APPROVE` (offered only with verdict `ship`).
Posting is public — nothing is sent without this approval. Write the payload to a temporary file outside the
repository and post it in one call:

```bash
gh api repos/{owner}/{repo}/pulls/<number>/reviews --method POST --input <payload.json>
# payload: {"commit_id": "<headRefOid>", "event": "COMMENT", "body": "...",
#           "comments": [{"path": "src/a.ts", "line": 42, "side": "RIGHT", "body": "..."}]}
```

Before posting, check every comment's `line` against the `@@` hunks of that file's new side in the diff; a line
outside them goes into the body instead. A `422` about comments anyway → move all inline comments into the body and
post once more; a `422` about the event (you cannot approve or request changes on your own PR) → post as `COMMENT`.
Show the review URL. Finally, offer to remove
the worktree (`git worktree remove <path>`) — only after the user confirms.

### 9. Summary

Findings per severity (fixed, saved as issues, or posted), proven and refuted counts, merge check, coverage, and what was not checked. Branch
mode, next steps in this order (Claude Code, if installed): if the diff touches authentication, authorisation, input
handling, secrets or data access, commit with `/commit-commands:commit` and scan the branch's commits with
`/claude-security` (it scans committed changes, not the working tree); then `/commit-commands:commit-push-pr`.

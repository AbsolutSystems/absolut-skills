---
name: orca-leader
description: "Coordinate several deliveries at once from inside the Orca app (orca.dev): starts one Orca worker per target (a documented feature or a group of saved issues), each in its own worktree and running as:deliver, then a worker on another model that checks the result with as:audit or as:review, sends its findings back to the builder, brings every question only a human may answer to the user in one place, and ends with a table of branches ready to review. The leader itself reads no code, fixes nothing, and never pushes or merges. Needs a running Orca with orchestration enabled. Use only when the user explicitly invokes as:orca-leader."
disable-model-invocation: true
argument-hint: "<docs/features/<slug> | docs/issues [request]>…"
---

# Orca leader

Run several [deliver](../deliver/SKILL.md) runs side by side and be the one place where they ask. Three roles, each a
separate session: the **leader** (this one) starts workers, passes messages and asks the user; a **builder** per target
runs `as:deliver` in its own worktree; a **reviewer** on another model checks what the builder committed. The skills
do the work, this one only decides who runs next, by the table in step 3. Worker briefs:
[references/briefs.md](references/briefs.md). Converse in the user's language. Host mechanics:
[Claude Code](../../references/claude-tools.md), [Codex](../../references/codex-tools.md).

Arguments (`$ARGUMENTS` in Claude Code, plain text after the mention in Codex) — one or more targets:

- `docs/features/<slug>` — a feature page with phases to deliver.
- `docs/issues [request]` — saved issues, filtered as in `deliver`.
- None → list the features with a `⏳ planned` or `🔄 in progress` phase and the open issues by module, and ask which.

## The leader's limits

- Reads feature pages, issue files, worker reports and `git` output — never source code. It does not judge a finding,
  fix, resolve a conflict or rerun checks: that is a worker's job.
- Never pushes, merges, rebases, deletes a branch or removes a worktree.
- Never answers for the user what [autopilot.md](../deliver/references/autopilot.md#human-only-decisions) reserves
  for a human, and never approves a worker's permission prompt.
- Starts workers only through Orca, never as the host's own subagents: a builder needs subagents of its own.

## Procedure

### 1. Preflight

- **Orca** — resolve the executable (`ORCA`): `ORCA_CLI_COMMAND` when set, else `orca`; on Linux outside an Orca
  terminal `orca-ide`, never bare `orca` (the screen reader). `ORCA status --json` must succeed, then load the guide
  of this version with `ORCA skills get orchestration` and its `parallel-start` and `placement-and-remote`
  references. **The guide wins over this skill on every command and flag.** No Orca, or orchestration disabled
  (Settings → Experimental) → stop and say so; suggest `as:deliver` for one target.
- **Repository** — clean working tree and every target committed: a new worktree starts from a commit, so an
  uncommitted feature page or issue does not exist there. Otherwise → ask to commit first. Record the current branch
  and commit: it is the base of every builder.
- **Local files** — a new worktree has no ignored files. List the ignored `.env*` files as in
  [worktree-create](../worktree-create/SKILL.md) step 5 and compare with `.worktreeinclude`; a missing one → show it
  and ask whether to add it (committed before the start). Dependencies are installed by Orca's setup script or by the
  builder.
- **Unfinished run** — `run-list` shows a Run whose objective starts with `as:orca-leader <repository path>` and whose
  targets are not all ready (`task-list --run <id>`, the worktrees' reports) → offer to continue it. Yes → take it
  over first with `run-use --id <id>`: Orca refuses follow-ups to finished workers from a session that does not
  coordinate their Run. Then go to step 3. Orca refuses the takeover → show why and stop.

### 2. Plan (one approval)

- **Overlap** — take each target's modules (`**Modules:**` of the feature page, `**Module:**` of the issues). Targets
  that share a module, or where one depends on the other, do not run together: the second waits and starts from the
  first one's branch. A `docs/issues` target may be split into groups with disjoint modules, one builder each; pass
  each group as its list of issue slugs.
- **Browser check** — with `docs/qa/index.md` and more than one builder at a time, all worktrees would share the same
  local address and database, and QA could test another builder's code. So builders run with QA skipped, and get their
  QA turn one at a time (step 3). Tests that use a fixed port or a shared database have the same problem: the
  `AGENTS.md` files say so → run those targets one after another.
- **Limits** — at most 3 builders at once; the rest queue.
- **Agents** — propose the builder's agent (the one this session runs on) and a reviewer on another model (Codex for
  Claude Code and the other way round); no second agent installed → the reviewer runs on the same one, and the final
  table says `same model`.

Show one table — target, group, branch, base, builder, reviewer, starts now or waits for what — and say that every
builder commits on its branch and that each target costs a full `as:deliver` run plus one or two checks. Remind the
user that a worker stopped at a permission prompt waits for them: the agents' permission setting in Orca must fit an
unattended run ([host mapping](../../references/claude-tools.md)). Ask once to start.

### 3. Coordinate

Create one Run (`run-create`, objective `as:orca-leader <repository path>: <targets>`). Start the builders of the
first group in parallel with the
[builder brief](references/briefs.md#builder), each in a new child worktree named `deliver-<slug>` with the recorded
branch as its base, task title `build <target>`. Then **end the turn**: Orca wakes this session on every message.
Never poll, sleep or watch.

On each wake take the state from Orca (`task-list`, `worker-list`) and git, not from memory. Go through **every**
target, not only the one that sent the message, and act on the first row that matches it:

- **QA is due** — QA was skipped only because builders run in parallel and has not run yet, or code changed after the
  target's last QA. Never due without `docs/qa/index.md`, or when start-up skipped QA for another reason.
- **A check is due** — there was no check yet, or after the last one the builder changed code or rejected an issue.
- **Blocking issue** — an open `p1`–`p3` issue of a check. `p4` issues are for the user: they go to the final table,
  never back to the builder.

| Message or state | Action |
|------------------|--------|
| a worker's `question` | step 4 |
| a permission prompt | tell the user which worker waits and for what |
| a worker stopped without a report | the guide's `recovery-and-cleanup` reference; `as:deliver` resumes from its files, so a retry goes to the **same worktree** with the same brief. The second stop of one target → tell the user |
| builder: `done`, QA due, another builder has the QA turn | wait. No check before QA: the audit would judge the screens without evidence |
| builder: `done`, QA due | follow-up to that builder: [QA turn](references/briefs.md#qa-turn) |
| builder: `done`, check due, and fewer than two checks so far or the user asked for one more | start the reviewer **in the builder's worktree** with the [reviewer brief](references/briefs.md#reviewer), task title `check <target> <n>`. The builder waits |
| nothing due, no blocking issue, nothing upheld | the target is ready; `ready with questions` when `p4` issues or `Owner` items are left |
| reviewer: blocking issues after the first check, nothing upheld | follow-up to the builder: [fix the findings](references/briefs.md#fix-the-findings), which makes QA and the check due again |
| reviewer: an upheld issue, or blocking issues after the second check; or a check due after two checks | step 4, with both positions — no third check without the user |
| builder: `stopped` | show the reason; a human-only decision → step 4, then a follow-up with the answer |
| waiting, a slot is free, and the target it builds on (if any) is ready | start it |
| waiting for a target that stopped | step 4: start from the recorded base, keep waiting, or drop it |
| all targets ready or stopped | step 5 |

One worker writes in a worktree at a time: never start a reviewer while the builder works, or the reverse. Send a
follow-up to the existing builder rather than starting a second one.

### 4. Questions

- The answer is written in a start-up decision, the feature page or an earlier answer of the user in this run →
  reply with it and name the source. Everything else goes to the user.
- Ask as the host mapping's "Asking the user to choose" says: which target, how it works today, each option with its
  consequence, the worker's recommendation. Several waiting workers → one batch, grouped by target.
- A dispute between builder and reviewer shows both positions with their evidence, and says which one the leader
  cannot settle; the leader gives no verdict of its own. Options: fix it (follow-up
  [fix the findings](references/briefs.md#fix-the-findings), then one more check); the builder is right (the same
  follow-up, telling it to delete the issue; no check when no code changed); accept as is (the issue stays open, the
  target is `ready with questions`).
- While the user decides, tell the worker it is waiting, as the guide says; the other targets go on.

### 5. Finish

- **Merge check** — for each pair of branches, `git merge-tree --write-tree --name-only <branch> <branch>`: list the
  conflicting files. When `docs/spec/` exists, also run
  [spec_lint.py](../spec-docs/scripts/spec_lint.py) `--between <branch> <branch>` for each pair: two branches may have
  taken the same scenario ID, and git can merge that without a conflict. Report, do not fix.
- **Table** — target, result (`ready`, `ready with questions`, `stopped`), branch and worktree, commits, the
  acceptance card or report to read first, who checked it (agent, `same model` if so), open items and stashes.
- **Next** — the suggested merge order (a base before what builds on it, then the fewest conflicts); per branch: read
  the card, then open the PR; after the merge `as:worktree-close <branch>`. After the first merge, the next branch
  needs its checks rerun on the merged base.

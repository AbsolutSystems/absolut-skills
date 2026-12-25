# Orca leader briefs

Write each brief to a file outside the repository and pass it with `--spec-file`; follow-ups go with `--body-file`.
Fill every `{placeholder}`. `{as}` is the absolute path of this plugin's `skills/` directory.

`{command:<skill>}` is the skill's command in the worker's agent: `/as:<skill>` in Claude Code, `$as:<skill>` in Codex.
Write it as a separate word with no backticks or punctuation attached: only then may the worker's model invoke a
command-only skill. An invoked skill is restored after the conversation is compacted, a file it once read is not, so
the file is the fallback, for example when a follow-up reaches the worker as command output.

## Builder

```text
Deliver {target} unattended in this worktree with the as:deliver procedure.

Invoke the skill {command:deliver} {target and request}
If it cannot be invoked, read {as}/deliver/SKILL.md and follow it with the same arguments.
You are its main thread: run its stages in your own subagents. Do not start Orca workers.
Base: {base commit} on {base branch}. This worktree already has its own branch; do not create another.
Already decided by the user: {answers, or "nothing"}
QA: {as the procedure says | skip it at start-up and record the reason "parallel run, QA turn follows"}

Differences from the procedure:
- Nobody sits at this terminal. Wherever start-up (step 1) asks, collect all its questions, each with its options and
  your recommendation, and send them as one Orca question to your coordinator, then end your turn. The question about
  starting is already answered: yes. If start-up has no open questions, send none and go on.
- After start-up ask nothing, as the procedure says. A human-only decision ends a feature run: finish the report and
  put the question in your result.
- Install the dependencies first if the checks cannot run without them.

Never push, merge, or work outside this worktree.

Finish with one worker_done whose body has exactly these lines:
Result: done | stopped — <reason>
Report: <path of delivery.md or docs/deliveries/<branch>.md>
Commits: <first>..<last>
Skipped: <issues or QA, with the reason, or none>
Decision needed: <question, options, recommendation, or none>
"stopped" is still outcome succeeded; failed means you could not run the procedure at all.
```

## Reviewer

Feature target → `audit`; issues target → `review`.

```text
Check work that another agent committed in this worktree. You did not build it. Do not change any code, test, spec
or feature page.

{Feature:} Invoke the skill {command:audit} {docs/features/<slug>} {base commit}
The card's Auditor line names your model, not "same run".
{Issues:} Invoke the skill {command:review} {base commit}
Use the review policy of {as}/deliver/references/autopilot.md, except that you fix nothing: every proven or confirmed Must and Should finding
becomes an issue. Leave no prover files behind.
If the skill cannot be invoked, read its SKILL.md in {as}/audit or {as}/review and follow it with the same arguments.
{Second check:} Findings of the previous check: {issue slugs}. Say for each whether it is fixed.
An issue with a **Rejected:** line: re-check it in the code. The builder is right → delete the issue file. You still
hold it → keep it and add the line "**Upheld:** <reason, with the code or spec it rests on>".

Nobody sits at this terminal: save issues without asking (format: {as}/issue/references/issue-format.md), do not ask
about a stronger model, and use your own subagents, not Orca workers. A finding must stand on the code, not on the
builder's report. Commit only the files you wrote under docs/, with the message "as:orca-leader: check {target} {n}".
Never push.

Finish with one worker_done whose body has exactly these lines:
Verdict: <the verdict of the card or of the review>
Issues: <issue files of the checks still open, p1-p4, with one line each, or none>
Upheld: <findings the builder rejected and you still hold, with the evidence, or none>
Owner: <assumptions and questions only the user can settle, or none>
Findings are a result, not a failure: the outcome is succeeded.
```

## Fix the findings

```text
Another model checked your branch and committed these issues: {issue files}. {Answers of the user, or nothing}
Invoke {command:deliver} again with the same arguments (or reread its SKILL.md) and run it from its start; it resumes from the report, and issues p1-p3 added on this branch
are its run issues. Re-check the evidence of each before you fix it.
An issue that does not hold in the code is neither fixed nor deleted: add the line "**Rejected:** <reason, with the
code or spec it rests on>" to its file and list it under Skipped issues in the report, so the loop leaves it to the
reviewer. Put this rule in the brief of every Fix stage. An issue the user has decided above: do what the user says
and take it off Skipped issues.
QA: {as the procedure says | skip it in this run with the reason "parallel run, QA turn follows", even if it ran before}
Finish with the same worker_done lines as before, plus:
Rejected: <issue, and the code that shows it does not hold, or none>
```

## QA turn

```text
The local environment is yours now; no other builder uses it. Invoke {command:deliver} again with the same arguments (or reread its SKILL.md) and run it from its start: it
resumes from the report, and QA is no longer skipped: replace that start-up decision in the report, and run the QA
stage even if one ran before the last code change. Before QA, stop any instance of the application left on the
local address by another worktree only if you can tell it is one, else ask, and start the application from this
worktree. Stop it when you finish. Finish with the same worker_done lines as before.
```

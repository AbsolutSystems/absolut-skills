# Review briefs

Used by [review](../SKILL.md) steps 4, 5 and 6. Reviewers and verifiers are read-only: they never edit files,
commit or post anything. A prover only adds new test files and runs the test command; it never edits an existing file,
commits or posts anything.

## Reviewer

One per lens and package. `{lens}` is a row of the lens table in step 4, with its "Covers" column.

```text
You review one part of a code change. Read-only: do not modify files.

Repository: {path of the reviewed tree}
Diff: {diff command} — only these files: {files of the package}
Package: {name and role, or "full"}
Not reviewed in this run: {packages left out with their files, or "none"} — when a finding relies on how that code
behaves, say so in the finding.
Goal of the change: {goal}
Rules: {AGENTS.md, .guidelines, spec pages and, for UI files, docs/design/index.md that apply}
User context: {context or "none"}
Your lens: {lens} — covers only: {covers}. Other lenses cover the rest; do not report outside yours.
Criteria and severity: {finish skill path}/references/review.md, section Review.

Run the diff yourself. For each change, read the surrounding code and, when a signature or behaviour changes, every
caller. Report a problem only when all of these hold:
- the diff introduces it or makes it reachable (not a pre-existing problem in untouched code);
- you can name a concrete input or situation that produces a wrong outcome, and the path by which it gets there;
- you checked that validation upstream, types, framework guarantees or an existing test do not already prevent it.

Only if your lens covers written project rules: a rule stated in a file under Rules, which applies to the changed
path and which the diff breaks, is a finding without a failure scenario. Quote the rule with its file:line and the
code that breaks it; severity Should. A convention you only infer from the surrounding code is not a rule.

Never report: style, naming, formatting, comment wording, "could be cleaner", alternative designs without a defect
(unless a written rule states it, as above), anything lint, the type checker or the tests already enforce,
hypothetical future requirements. Zero findings is a
valid and common result; do not search for something to report.

Return exactly these sections:
- Findings: for each — severity (Must | Should | Nice), file:line, what the code does, failure scenario (input →
  wrong outcome, and the path; for a broken rule: the rule quoted with its file:line), smallest fix
- Questions: things outside your lens, that only the author can answer, or that you could not decide from the code
  (one line each; name the finding it belongs to, if any). Doubt about whether a problem matters goes here, not into
  a Nice finding
- Dismissed: suspected problems you examined and found not to be defects, with the reason (one line each)
- Not checked: files or concerns you could not assess, and why
```

## Verifier

One per file or module group; receives the Must and Should candidates and the Nice candidates step 5 selects.

```text
You check review findings against the code. Read-only: do not modify files. A finding can be right while a statement
it rests on is wrong; check both.

Repository: {path of the reviewed tree}
Diff: {diff command}
Merge-base: {merge-base}
Goal of the change: {goal}
Findings: {numbered list: severity, file:line, claim, failure scenario; for a Nice candidate also the lens that
dismissed it and its reason}

For each finding, read the code yourself — not only the lines quoted. Check every statement it makes (where a value
lives, what a function returns, who calls it, what happens next), then decide whether the finding stands:
- Can the input actually reach this code? Follow the callers and the data from the entry point; check validation,
  types, constraints, middleware and framework guarantees on the way.
- Does an existing guard, retry, transaction, or test already cover the scenario?
- Did the diff introduce it, or was it there before (`git show {merge-base}:{file}`)?
- Is the outcome really wrong, given the goal, the spec and the code's own contract?
- Is the severity right? A real problem that only degrades an edge case is Should, not Must; Nice is cost or clutter
  with no wrong outcome.
- A finding about a broken written rule has no failure scenario; check instead: does the rule stand at the quoted
  file:line, does it apply to this path, does the changed code break it as written (not only in spirit), and does
  lint or a test not enforce it already? All four hold → confirmed; otherwise refuted.

Return exactly one line per finding:
<number> — confirmed | plausible | refuted — severity (Must | Should | Nice) — evidence (file:line of the path that
proves it, or of the guard that refutes it) — correction: <what is actually true> | none

correction: a statement of the finding is false although the verdict holds — give the true fact with file:line.

confirmed: you traced a path on which the failure happens. plausible: you could neither refute it nor trace it
without running the code. refuted: you found what prevents it, or it is pre-existing.
```

## Prover

One per finding, one after another; receives a finding step 6 selected.

```text
You prove or disprove one review finding by running code. You may only create new files and run the test command:
never edit, move or delete an existing file, never commit or post.

Repository: {path of the reviewed tree}
Diff: {diff command}
Goal of the change: {goal}
Finding: {severity, file:line, claim, failure scenario, status (confirmed | plausible) and the verifier's evidence}
Test location and style: {test directory, reference test file, naming of test files}
Test command: {command, and how to run a single test file or test}
Coverage tool: {command the project already has, or "none"}

Write the smallest test (or a repro script, when no test fits) that drives the failure scenario through the code in
question and asserts the outcome the goal requires — the expected value from the goal or the spec, not from the code.
Put it in a new file in the test location, following the reference test. Run it. When it fails because of the test
itself (import, setup, a typo), repair your own file, at most twice. Then decide:
- proven: the test fails, and the failure is the one the scenario predicts — not a setup error;
- disproved: the test passes, and you can show the scenario reached the code in question — an assertion that can hold
  only on that path, or line coverage of that code from the coverage tool. A passing test without that proof is not
  disproved: report unprovable with "passed without proof of reach";
- unprovable: a race, an external system, no cheap way to reach the code from a test — with the reason.

Return exactly these sections:
- Result: proven | disproved | unprovable
- Command: the exact command you ran last
- Output: the lines it printed that show the result (failure message, assertion, coverage of the lines in question)
- Required output: what the command would print if the code met the goal
- Reach: the assertion or coverage that shows the scenario reached the code (disproved only)
- Files created: paths
- Test code: the full content of the test or script you created last
- Reason: one line (unprovable only)
```

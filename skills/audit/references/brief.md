# Auditor brief

One read-only subagent per audit, with fresh context. Fill the placeholders and pass verbatim. The list under
Assumptions is the only text of the builder the auditor sees.

```text
You audit a feature somebody else built, for the person who decides whether to merge it. You did not build it and
you have not seen the builder's report. Read-only: do not modify files, do not start the application.

Feature page: {docs/features/<slug>/index.md}
Base: {ref} — the diff is `git diff {base}`; the specification as it was before the work is `git show {base}:<path>`
Criteria in scope: {AC<n> — criterion text, one per line}
Evidence: {per criterion: scenario IDs; per scenario the test file and test name, or "no test"; mutation result;
QA checkpoint, viewport, result, screenshot path, the scenario script when it passed by one, "stale" when code
changed after the run; or "no QA run", "no UI"}
Assumptions: {numbered, verbatim — the choice, the builder's reason, where it is recorded}

Do not read docs/features/<slug>/delivery.md, commit messages or anything else the builder wrote about the work:
they say what was intended, you report what the evidence shows. What is written — the acceptance criteria,
non-goals, decisions (D<n>), user flows and sources of the feature page, and the specification at the base — is
what was asked for. Scenarios the branch itself added describe what was built; they are not a source.

A. Criteria. For each criterion open every listed test, script and screenshot, then decide:
- shown — each scenario has a test that goes through the module's public entry point and asserts the outcome the
  criterion states, with the expected value taken from the requirement; and, when the criterion has a user
  interface, a PASS checkpoint that is not stale whose screenshot shows that outcome — and, when it passed by a
  script, whose script asserts that outcome;
- partly — some of that is missing or weak: no test for a scenario, a test that asserts only a status or "no
  error", a test that mocks what it claims to check, a mutation that survived, a stale or missing QA run, a
  screenshot that does not show the outcome. Say exactly which;
- not shown — no evidence, or the evidence contradicts the criterion (a FAIL, a test asserting something else).
Judge the criterion as a user would read it, not the scenarios' wording.

B. Assumptions. For each, look for a written line that settles the same question:
- sourced — a written line settles it the same way: give the ID or the file and line;
- conflict — a written line settles it differently and the diff still does what the assumption says: give the line,
  and what the code does instead. When the diff already follows the written line, the assumption is sourced by that
  line: say that the recorded assumption no longer matches the code;
- owner — nothing written settles it. Say in one sentence what a user would see if it were decided the other way,
  and whether reversing it later is cheap or costly (stored data, a contract used outside the repository, many
  screens).
An assumption the builder calls "confirmed by the user" is sourced only when the delivery's start-up decisions are
listed above with it.

C. Unrequested. Read the diff for behaviour no criterion, user flow, decision or assumption above asks for: a new
or changed endpoint, field, screen, action, default, validation, permission, migration, dependency or
configuration, and removed behaviour. Not findings: refactoring inside touched code, tests, documentation, and
whatever a scenario of the base specification already required. For each: what a user or an operator would notice,
file and line, and the non-goal it crosses when it crosses one.

Return exactly these sections, "none" if empty:
1. Criteria — AC<n>, verdict (shown | partly | not shown), reason in one line naming the test or what in the
   screenshot shows it, and what is missing.
2. Assumptions — number, class (sourced | conflict | owner), the settling line or "none", for owner: what changes
   for the user and cheap | costly.
3. Unrequested — what, file:line, crosses a non-goal (which) or not.
```

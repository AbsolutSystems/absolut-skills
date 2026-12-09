---
name: design-system
description: "Settle the design system of an application once and keep it in docs/design/: for a new application, 2–3 HTML versions of its key screen in different visual directions to choose from or mix; for an existing one, the tokens, components and patterns its code already uses, with the duplicates to settle. Writes one page — context of use, colour, type, spacing, shape, elevation and motion tokens with their contrast checked, components and where they live in the code, patterns for loading, empty, error and destructive states, writing rules, decisions — plus a specimen page of every component, so as:tech-lead, as:implement, as:review and any agent (through AGENTS.md) build and check the interface against it. Documentation only: tokens reach the code through as:tech-lead. Use only when the user explicitly invokes as:design-system."
disable-model-invocation: true
argument-hint: "[files… | notes] [--lang en|pl]"
---

# Design system

Keep one page that says how the application looks on screen, so every later screen is built from the same tokens,
components and patterns instead of each change inventing its own. The page describes the target; it never edits
the code — bringing tokens or components into the code is a change proposal (`as:tech-lead`).

Host-specific mechanics (subagents, asking questions, browser tools): [Claude Code](../../references/claude-tools.md),
[Codex](../../references/codex-tools.md). Page format: [references/design-format.md](references/design-format.md).
Directions and the quality floor: [references/directions.md](references/directions.md). Mockups and the viewer:
[../feature/references/mockups.md](../feature/references/mockups.md).

Arguments (`$ARGUMENTS` in Claude Code, plain text after the mention in Codex):

- files (a logo, a brand book PDF, screenshots of applications the user likes) and text in the same message (notes
  on the look, a client's e-mail) — sources, saved in step 6.
- `--lang en|pl` — language of a new page (default: the spec language, `lang` in the marker on the first line of
  `docs/spec/index.md`, else English). An existing page keeps its language.

Converse in the user's language.

## Procedure

### 1. Inventory

- `docs/design/index.md` exists → **update**: read it and its decisions; ask what changed (a new component, a
  rebrand, drift found by a review). When the change is in the code (new components, drift), run the
  [Extract brief](references/briefs.md#extract) on the touched area and compare it with the page.
- Otherwise find the user interface: front-end apps, token files (CSS custom properties, theme objects, the
  Tailwind configuration or `@theme`), global stylesheets, component directories and a UI library in use.
  - screens exist → **extract**: one read-only subagent per app (or per large area) with the
    [Extract brief](references/briefs.md#extract), in parallel; merge their reports.
  - no screens yet → **new**.
- Read `docs/roadmap/*/index.md` (`## Screens`, decisions about the look) and the user flows of `docs/features/`:
  they name the users and give the real content of the key screen. Read `.guidelines/frontend-guideline.md` when it
  exists. Read every source the user passed.
- Say the mode, what was found (counts of tokens, raw values, components, duplicates) and the key screen you
  propose — the one the users spend the most time on.

### 2. Clarify

Ask in small batches, most decisive first, with options from what step 1 found; never ask what the roadmap, the
feature pages or the code already answer:

- the context of use as one sentence ([directions](references/directions.md#start-from-the-context-of-use)) — who,
  where, in what light, how long;
- brand material and constraints: logo, colours or fonts that must stay, applications they like and dislike;
- platforms and the narrowest screen; light, dark or both; the accessibility level (default WCAG 2.2 AA);
- extract and update: for each duplicate (two button components, three primary blues), which one stays — the
  others become issues in step 6;
- whether to show new directions: recommended for **new**; for **extract** only when the user wants to change the
  look, otherwise the system is the one the code has, settled;
- whether to draw the mockups (the directions and the specimen) before the report, recommended yes: the yes is the
  approval to write under `docs/design/mockups/` ([when](../feature/references/mockups.md#when)). No → no directions,
  and the specimen is written only in step 6, after approval.

### 3. Directions

When step 2 calls for them: follow [mockups.md](../feature/references/mockups.md) with files in
`docs/design/mockups/` — 2–3 versions of the key screen (`key-screen-a.html` …), each a whole page behind a tab of
the viewer, shaped by [directions.md](references/directions.md): every version differs on at least two axes, uses
the real content, and keeps the quality floor. Each tab's `note` names its axes and trade-off. Give the path of
`mockups/index.html`, name the version you recommend and why, and iterate until the user picks one or a mix
("B, with the navigation of A"), which you build as a new version (the next letter) and recommend. In **update**
never overwrite the approved `key-screen.html`. These and the specimen are the only files written before step 5.

### 4. Specimen

Draft the page's tokens, components and patterns (format: [design-format.md](references/design-format.md)) from
the chosen direction, or from the code for **extract** without new directions. Then, with the mockups yes of
step 2, write `docs/design/mockups/specimen.html` (in **update**: `specimen-draft.html`, so the approved specimen
stays until step 6) and add it to `tabs.js`; without it, write the specimen in step 6. The specimen shows every
token (colour swatches with their names, the type scale, spacing, radii, elevation) and every component in its
states — buttons (default, hover, focus, disabled, danger), inputs with an error, a table with an empty and a loading state, an alert, an inline confirmation, the
navigation. It uses only the values of the drafted tokens, defined once as CSS custom properties at its top. With
extract it is built from the application's own styles, like a high-fidelity mockup.

Run `python3 <this skill's directory>/scripts/contrast.py "<text>:<background>" …`
([scripts/contrast.py](scripts/contrast.py)) for every text, icon and control colour on every background it is
used on. The script reads `#rgb` and `#rrggbb` only: convert other notations (`rgb()`, `hsl()`, `oklch()`, Tailwind
palette names) to `#rrggbb` first, compositing a translucent colour over the background it sits on, and keep the
original value next to the hex in the page. A pair below its threshold (4.5 for text, 3.0 for large text, icons and
control borders) is changed before the report, or kept only as a decision the user takes knowingly. Without
`python3`, compute the WCAG ratio by hand.

### 5. Report and gate

Show, briefly: the mode, the context of use, the chosen direction and what was rejected, the tokens (one line per
group, with the contrast results), the components with where they live or `not in code yet`, the patterns, the
decisions and open questions, the duplicates to save as issues, and the sources to save. Ask for approval: all, a
subset, or cancel. A cancelled run → ask whether to keep or delete the mockups written in this run (new version
files, `specimen-draft.html`, their `tabs.js` entries); files of an earlier approved run are never deleted here.

### 6. Write

- Sources first, as in [../feature/SKILL.md](../feature/SKILL.md) step 5, into `docs/design/sources/`.
- Write `docs/design/index.md` from the skeleton, or edit the existing page minimally: keep hand-written text and
  every `D` and `Q` ID; new ones take the next number. Set `**Updated:**` to today and the current commit
  (`git rev-parse --short HEAD`).
- Mockups: rename the chosen version to `key-screen.html` (replacing the earlier one only when this run chose a new
  direction) and `specimen-draft.html` to `specimen.html` (or write the specimen now, as in step 4, when step 2
  had no mockups yes), delete the rejected versions, bring `tabs.js` in line, and
  record the choice as a decision with what was rejected and why.
- Duplicates and raw values the user wants settled: offer each as an issue (kind `refactor`, `**Source:**
  as:design-system`) per [../issue/references/issue-format.md](../issue/references/issue-format.md); write the
  approved ones.
- Do not touch code, feature or roadmap pages, proposals or `AGENTS.md`. Never delete a page or a source without
  consent.

### 7. Verify

- Run `python3 <spec-docs skill directory>/scripts/spec_lint.py --features docs/design` from the repository root
  ([../spec-docs/scripts/spec_lint.py](../spec-docs/scripts/spec_lint.py)) and fix every `ERROR` in
  `docs/design/` (broken links and anchors). Every file in `sources/` is listed under `## Sources` — check by hand.
- Every colour pair in the page's Contrast column matches a `contrast.py` result; no pair is below its threshold
  without a decision.
- Every token and component row names a file in the code or `not in code yet`, and the files named exist.
- `specimen.html` defines exactly the page's tokens and uses no other colour, size or shadow; every file under
  `mockups/` is in `tabs.js`; no version letters are left.

### 8. Summary

Files written (page, mockups, sources, issues), the decisions, open questions, and what was not checked (areas not
explored, where the specimen only approximates the application). Next steps:

- tokens or components marked `not in code yet` → `as:tech-lead "bring the design system tokens from
  docs/design/index.md into the code"` (a change proposal, then `as:implement`);
- the page is new and the repository has `AGENTS.md` files → `as:agent-docs`, so the root `AGENTS.md` links it and
  every agent reads it before UI work;
- issues saved → `as:fix`;
- new feature mockups (`as:feature`) are now drawn in this system.

Do not commit.

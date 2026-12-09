# Design system format

The design system page is the one place that says how the application looks and behaves on screen: the tokens, the
components and where they live in the code, the patterns for common states, and the decisions behind them. An agent
reads it before any user-interface work; `as:tech-lead`, `as:implement` and `as:review` follow it. It describes the
target the code follows — the code is brought in line through change proposals, never by this page.

## Files

```text
docs/design/
  index.md                    # the design system page
  sources/                    # brand material, never edited after it is saved (logo, brand book, reference shots)
  mockups/                    # the viewer (index.html, copied), tabs.js, the chosen key screen and specimen.html
    index.html
    tabs.js
    key-screen.html           # the chosen direction on the key screen (key-screen-a.html … while the choice is open)
    specimen.html             # every token and component of the system on one page
```

Same rules as feature pages ([../../feature/references/feature-format.md](../../feature/references/feature-format.md)):
the constructs and readability rules of spec pages, marker `<!-- as:design-system lang=… -->` on the first line,
relative links, the spec language (`lang` in the marker of `docs/spec/index.md`), else English; token names, values
and fixed words stay English. Sources follow
[feature-format.md#sources](../../feature/references/feature-format.md#sources); mockups follow
[../../feature/references/mockups.md](../../feature/references/mockups.md).

shortcut: one design system per repository; when two apps need different looks, ask and keep one page per app under
`docs/design/<app>/` — add that layout here the first time it is needed.

## Rules

- **The text is the truth.** `specimen.html` and `key-screen.html` illustrate the page; where they differ, the page
  wins and the mockup is corrected. A choice made in a mockup is written down as a token, a rule or a decision.
- **Names by role, not by look.** `color.action`, `color.danger`, `space.3` — never `blue-500` as a role. A value
  appears once, in its token row; everything else refers to the token.
- **Where it lives.** Every token and component names the file in the code that holds it, or `not in code yet` until
  a change proposal brings it in; `as:implement` builds from those files, never from the mockups' CSS.
- **Short.** The top of the page — meta line, Principles, Context of use — fits in about one screen; the rest is
  tables, one row per token, component or pattern.
- Decisions `D<n>` and open questions `Q<n>` keep their numbers; new ones take the next number.

## Page skeleton

```markdown
<!-- as:design-system lang=en -->
# Design system

**Status:** active · **Updated:** 2026-12-09, commit `a1b2c3d` · **In code:** `src/styles/tokens.css`, `src/components/ui/` · **Mockups:** [viewer](mockups/index.html), [specimen](mockups/specimen.html)

**On this page:** [Tokens](#tokens) · [Components](#components) · [Patterns](#patterns) · [Writing](#writing) · [Do and don't](#do-and-dont) · [Decisions](#decisions) · [Sources](#sources) · [Open questions](#open-questions)

## Principles

Dense and calm: dispatchers scan long lists all day, so rows are compact, colour is kept for state, and the only
loud element is the action that needs them now.

## Context of use

Dispatchers on two 24-inch monitors in a lit office, 8-hour shifts; drivers on phones (360 px wide) outdoors.
Light theme only (D2). Accessibility: WCAG 2.2 AA.

## Tokens

### Colour

| Token | Value | Use | Contrast |
|-------|-------|-----|----------|
| `color.text` | `#1f2933` | body text | 14.76 on `color.surface` |
| `color.text-muted` | `#52606d` | secondary text, never below 14 px | 6.46 on `color.surface` |
| `color.surface` | `#ffffff` | page and table background | — |
| `color.action` | `#1d4ed8` | primary buttons, links, focus ring | 6.7 on `color.surface` |
| `color.danger` | `#b42318` | destructive actions, errors (always with an icon or a word) | 6.57 on `color.surface` |

### Type

| Token | Size / line height | Weight | Use |
|-------|--------------------|--------|-----|
| `font.family` | Inter, system-ui fallback | — | everything; tabular figures in tables |
| `type.body` | 14 / 20 | 400 | text, table cells |
| `type.title` | 20 / 28 | 600 | screen titles |

### Space, shape, elevation, motion

| Token | Value | Use |
|-------|-------|-----|
| `space.1` … `space.6` | 4, 8, 12, 16, 24, 32 px | padding and gaps; rows use `space.2` |
| `radius.control` | 4 px | buttons, inputs; panels have none |
| `elevation.overlay` | `0 8px 24px rgb(0 0 0 / 0.16)` | dialogs and menus only |
| `motion.quick` | 120 ms ease-out | feedback on hover, press, expand; none with reduced motion |

## Components

| Component | In code | Variants | Use when |
|-----------|---------|----------|----------|
| Button | `src/components/ui/Button.tsx` | primary, secondary, danger; sm, md | one primary per screen area |
| Data table | `src/components/ui/DataTable.tsx` | dense, comfortable | any list of more than 5 items |
| Status badge | not in code yet | info, success, warning, danger | a record's state in a table or header |

## Patterns

| Situation | Pattern |
|-----------|---------|
| Loading | skeleton rows in the table's shape; a spinner only inside a pressed button |
| Empty | one sentence on why it is empty and the action that fills it |
| Error | inline under the field or above the table, says what happened and what to do; no apology |
| Destructive action | inline confirmation naming the object ("Delete route R-12?"); a dialog only for bulk deletes |
| Saved | the changed row highlights for 2 s; no toast for actions the user can see |
| Forms | one column, labels above, required fields unmarked and optional ones marked |

## Writing

Sentence case, plain verbs, the button says what happens ("Assign driver", then "Driver assigned"). Glossary:
**route** (not trip), **stop** (not drop-off).

## Do and don't

- Do: right-align numbers and use tabular figures in tables.
- Don't: put content in cards on a card; don't use colour alone for state.

## Decisions

- **D1** — direction B (dense, neutral, one blue accent) over A (airy cards) and C (colour-coded areas): dispatchers compare many rows; A and C rejected ([mockups](mockups/index.html)).
- **D2** — light theme only: lit office, no night shifts ([brief](sources/2026-12-01-notes-brief.md)).

## Sources

| Source | Date | What it is | Gave |
|--------|------|------------|------|
| [brief](sources/2026-12-01-notes-brief.md) | 2026-12-01 | Client's notes on the look | D2, colours |

## Open questions

> [!NOTE]
> **Q1** — Do drivers need a dark theme in the phone view?
```

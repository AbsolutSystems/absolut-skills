# Subagent briefs

Fill the placeholders and pass verbatim. All subagents are read-only.

## Extract

One subagent per front-end app (or per large area of one app: screens, shared components).

```text
Read-only: do not modify files. You are helping write down the design system an application already uses, from
its code — what is there, not what should be.

App and area: {directory}
Style sources found so far: {token files, theme, Tailwind configuration, global stylesheets, or "none"}
Component directories found so far: {paths, or "none"}

Find and report, each item with file paths:
1. Tokens — every defined design value (CSS custom properties, theme entries, Tailwind theme): name, value, file,
   and how many places use it (`git grep -c`).
2. Raw values — colours, font sizes, spacing, radii and shadows written directly in components instead of a token:
   value, count, up to 3 example file:line; values within a few percent of a token are named next to it.
3. Typography — font families loaded (and from where), sizes and weights in use, line heights.
4. Components — shared UI components (buttons, inputs, selects, tables, dialogs, alerts, navigation, empty
   states): path, variants and sizes they accept, how many places use each; a library in use (and its theme).
5. Duplicates — two or more components or values doing the same job (two button components, three primary
   blues, hand-built dialogs next to the shared one): each with paths and counts.
6. Patterns — how the screens show loading, empty, error and success, confirm a destructive action, and lay out
   forms and lists: the usual way with one example path, and the exceptions.
7. Modes — dark mode, density settings, right-to-left, the narrowest layout supported (media queries in use).
Keep it under 80 lines; facts with counts, no recommendations.
```

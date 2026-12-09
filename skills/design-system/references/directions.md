# Visual directions

How `as:design-system` shapes the 2–3 versions of the key screen, and the floor every version keeps. The user
chooses between directions; the skill makes sure the choice is a real one.

## Start from the context of use

Write one sentence about the people and the setting before drawing anything: who uses the application, where, in
what light, for how long and how often. "Warehouse staff on a shared tablet at arm's length, gloves on, bright hall"
decides more than "logistics app". Every version answers that sentence; a version that would fit any application
in the category is redrawn.

## What makes versions different

A version is a direction, not a recolour. Each version differs from the others on at least two of these axes, and
its tab `note` names the axes and the trade-off in one sentence:

| Axis | From | To |
|------|------|----|
| Density | compact rows, many items per screen, for daily experts | airy, fewer items, for occasional users |
| Typography | one neutral family, hierarchy by size and weight | a characterful family for headings with a quiet text family |
| Colour strategy | neutral surfaces, one accent for actions and state | colour carries structure (areas, categories, status) |
| Shape | sharp, flat, divided by lines and space | soft, layered surfaces with elevation |
| Motion | none beyond feedback | short transitions that show where things went |

The content is the real content of the key screen (from the roadmap's screens or the feature's flow): real labels,
realistic numbers, long names, an empty cell, an error — never lorem ipsum. Choose the key screen the users spend
the most time on, not the login page.

## Application, not a landing page

- The user returns every day: predictability beats surprise. Controls look like controls, the same action looks the
  same everywhere, and nothing moves on its own.
- Data first: tables and forms carry the work, so the type scale, spacing and colour serve scanning and comparing
  (aligned numbers, tabular figures, clear row separation, visible sort and filter state).
- States are part of the design: loading, empty, error, disabled, selected, focused and destructive are designed
  in the specimen, not left to each screen.
- Spend boldness in one place (the brand colour, a heading face, the navigation) and keep the rest quiet.

## Defaults to question

These turn up in generated interfaces whatever the subject. Each is fine when the context of use asks for it;
none is taken because it is the first idea:

- every block of content in an identical rounded card with the same soft shadow;
- a gradient or glass effect as decoration;
- tiny all-caps labels above every heading, and labels that repeat the heading;
- a big-number-with-small-label tile row as the top of every screen;
- a dark theme because "tools look good dark", or a light one because it is safe — the context sentence decides;
- the same accent hue the category always uses (finance navy, health teal);
- an arrow or icon appended to every button;
- coloured side stripes on cards and alerts;
- a modal for anything that could happen inline.

## Floor every version keeps

- Contrast: body text and its background at least 4.5:1, large text, icons and control borders at least 3:1
  (checked with `scripts/contrast.py` in Verify).
- A visible focus indicator on every interactive element; nothing relies on colour alone (status has a word or an
  icon too).
- Motion respects `prefers-reduced-motion`.
- The layout holds at the narrowest screen the users have (from Clarify); text never sits on an image without a
  solid backing.

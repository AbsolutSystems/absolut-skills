# QA format

`docs/qa/` says how to check a web application the way a user uses it: where it runs, who logs in, which rules hold
on every screen, and which paths across features must work. `as:qa-docs` writes it; `as:qa` executes it in a browser
and writes the run reports. It never repeats what lives elsewhere: acceptance criteria stay on the feature pages
(`docs/features/<slug>/index.md`, [format](../../feature/references/feature-format.md)) and are executed from there;
module behaviour stays in `docs/spec/`.

## Files

```text
docs/qa/
  index.md                          # environments, accounts, roles, app-wide UI rules, links
  journeys.md                       # cross-feature paths, each with a slug ID (checkout-guest)
  runs/
    2026-10-29-journeys.md          # report of one run (target after the date)
    2026-10-29-journeys/            # screenshots of FAIL and OUTDATED checkpoints only
      first-order-3-mobile.png      # <checkpoint>[-<viewport>].png, '/' in an ID becomes '-'
.qa/                                # working files of every run — gitignored, never committed
  2026-10-29-journeys/
    first-order-2.png, first-order-s2.png  # every checkpoint and every step (<scenario>-s<n>.png)
    run.json, report.html           # the run's data and its evidence page
<scripts directory>/                # optional: a Playwright script per scenario — see Scenario scripts
```

Same rules as spec pages ([../../spec-docs/references/markdown-format.md](../../spec-docs/references/markdown-format.md)):
the constructs and readability rules listed there, marker `<!-- as:qa-docs lang=… -->` on the first line of
`index.md` and `journeys.md` (`<!-- as:qa lang=… -->` on run reports), relative links. Pages follow the spec language
(`lang` in the marker of `docs/spec/index.md`), else English; fixed values (results, status words) stay English.

## `index.md`

```markdown
<!-- as:qa-docs lang=en -->
# QA

How to check the shop in a browser. What each feature promises: [features](../features/index.md). Cross-feature
paths: [journeys](journeys.md). Last runs: [runs](runs/).

**Updated:** 2026-10-29, commit `a1b2c3d`

## Environments

| Name | URL | Kind | Start |
|------|-----|------|-------|
| local | http://localhost:5173 | local | `docker compose up -d && npm run dev` |
| staging | https://staging.shop.example | staging | deployed from `main` |

Production is never a QA target.

## Accounts and data

| Role | Login | Password | Data |
|------|-------|----------|------|
| customer | `QA_CUSTOMER_EMAIL` | `QA_CUSTOMER_PASSWORD` | `npm run seed:qa` — two products, one placed order |
| admin | `QA_ADMIN_EMAIL` | `QA_ADMIN_PASSWORD` | same seed |

## Roles

- **customer** — browses, orders, sees own orders; never sees `/admin`.
- **admin** — manages products and orders.

## App-wide rules

Checked on every screen of every run, in addition to the scenario's own checkpoints:

- **R1** — viewports: desktop 1440×900 and mobile 390×844; no horizontal scroll, nothing overlaps or is cut off.
- **R2** — every list has an empty state with a hint, not a blank area.
- **R3** — an error from the server shows a message in the page, never a raw error or a blank screen.
- **R4** — no console errors and no 5xx responses during a scenario.

## Scripts

| Directory | Run |
|-----------|-----|
| `e2e/qa` | `npx playwright test -c e2e/qa/playwright.config.ts` |
```

- **Environments:** `Kind` is `local` or `staging`; `as:qa` opens only these URLs (and `localhost`) without asking.
  `Start` is the command or the note a person needs to bring the environment up.
- **Accounts:** never write secrets. Login and password columns hold environment variable names (or "ask"); the
  agent reads them from the environment at run time. `Data` says how the test data is created or reset.
- **App-wide rules** `R<n>`: short, observable, checkable from a screenshot, the console or the network. Numbered
  once, never renumbered or reused.
- **Scripts** (optional): the directory of the [scenario scripts](#scenario-scripts) and the command that runs
  them all; a script file after it runs that one. Without the section `as:qa` executes every scenario in the browser.

## `journeys.md`

A journey is a path a user takes across features or screens that no single acceptance criterion covers. Steps are
**intent**, not selectors: the executor finds the controls, so a changed markup does not break the journey.

```markdown
<!-- as:qa-docs lang=en -->
[QA](index.md) › Journeys

# Journeys

### <a id="first-order"></a>First order

**Role:** customer · **Viewports:** desktop, mobile · **Crosses:** [Cart AC1](../features/cart/index.md#AC1), [Checkout AC2](../features/checkout/index.md#AC2)

**Given:** a logged-out customer, the QA seed loaded.

1. Open the shop and log in.
2. Add the cheapest product to the cart.
3. Check out with the test card.

**Checkpoints:**

- **first-order-1** (after step 1) — the header shows the customer's name.
- **first-order-2** (after step 2) — the cart badge shows 1 and the cart lists the product with its price.
- **first-order-3** (after step 3) — a confirmation page with an order number; the order appears in "My orders".
```

- **Journey ID** — a kebab-case slug, the anchor of the heading, given once when the journey is written: two to four
  words naming the path from the user's side (`checkout-guest`, `admin-blocks-customer`). Not a target word of
  `as:qa` (`journeys`, `branch`, `explore`), not of the form `j<n>`, not ending in `-<digits>`; unique across the
  file, removed journeys and `**Was:**` IDs included. Renaming a journey changes only its title; a journey whose
  meaning changes is a new journey and the old one is removed.
- Checkpoint IDs are `<journey ID>-<m>`, numbered from 1 within the journey. No journey or checkpoint ID is ever
  changed, renumbered or reused. A removed journey keeps its text with `**Status:** 🗑️ removed` after the meta line
  and a struck-through title (`### <a id="wishlist-share"></a>~~Share a wishlist~~`).
- **Legacy IDs** — files written before 1.19.0 use `J<n>` (heading `### <a id="J2"></a>J2 — …`, checkpoints
  `J2-<m>`); they stay valid and `as:qa` selects them. A journey migrated by `as:qa-docs` takes a slug, keeps the old
  ID as a second anchor and names it on a line after the meta line, so old run reports and issues still resolve:

  ```markdown
  ### <a id="checkout-guest"></a><a id="J2"></a>Guest checkout

  **Role:** customer · **Viewports:** desktop

  **Was:** J2
  ```

  Its checkpoints become `<slug>-<m>` with the same `<m>`.
- A checkpoint names an outcome a person can see (text, state, count, page), so a judge can decide it from a
  screenshot. "Works correctly" is not a checkpoint.
- `**Crosses:**` links the acceptance criteria the journey touches (none → leave the field out).

## Acceptance criteria as scenarios

`as:qa` runs a feature's criteria straight from its page: the criterion is the expected outcome, the scenarios in
`**Realised by:**` give the details (inputs, errors). Its checkpoint ID is the feature and criterion,
`<slug>/AC<n>` (in file names `<slug>-AC<n>`). A criterion with no outcome a person can observe in the browser (a background job, an e-mail) is
reported `BLOCKED` with the reason; `as:qa-docs` suggests a journey or a sharper criterion for it.

## Scenario scripts

Optional, and only when `index.md` has a `## Scripts` section. An agent walking a scenario in the browser is thorough
and slow; a scenario that already passed does not need to be thought through again. After a scenario passes, `as:qa`
keeps what the executor did as a Playwright script, and later runs replay the script — seconds, no model — and send
only what fails back to the browser. Scripts are ordinary end-to-end tests: they also run in CI with the `Run`
command.

```text
e2e/qa/
  playwright.config.ts              # from the as:qa template: one project per viewport of R1, baseURL from AS_QA_URL
  qa-fixture.ts                     # copied from as:qa, never edited: the checkpoint() helper
  first-order.spec.ts               # one file per scenario: <scenario ID>.spec.ts, '/' in an ID becomes '-'
  cart-AC1.spec.ts
```

```ts
// as:qa scenario first-order
// as:qa checkpoint first-order-1 3f9a1c2e4b5d
// as:qa checkpoint first-order-2 77d0a1b2c3e4
// as:qa checkpoint steps 5be2d0c41a7f
// as:qa certified 2026-10-29 a1b2c3d docs/qa/runs/2026-10-29-journeys.md 9c1e07aa52b1
import { test, expect } from './qa-fixture';

test('first-order', { tag: ['@desktop', '@mobile'] }, async ({ page, checkpoint }) => {
  await page.goto('/');
  await page.getByRole('link', { name: 'Log in' }).click();
  await page.getByLabel('E-mail').fill(process.env.QA_CUSTOMER_EMAIL!);
  await page.getByLabel('Password').fill(process.env.QA_CUSTOMER_PASSWORD!);
  await page.getByRole('button', { name: 'Log in' }).click();
  await checkpoint('first-order-1', async () => {
    await expect(page.getByRole('banner')).toContainText('Anna');
  });

  await page.getByRole('button', { name: 'Add to cart' }).first().click();
  await checkpoint('first-order-2', async () => {
    await expect(page.getByRole('link', { name: 'Cart' })).toContainText('1');
    await page.getByRole('link', { name: 'Cart' }).click();
    await expect(page.getByRole('listitem').filter({ hasText: 'Espresso cup' })).toContainText('12.00');
  });
});
```

- One `test` per file, titled with the scenario ID and tagged with the scenario's viewports (`@desktop`, `@mobile`)
  — the configuration runs a script only on the viewports it names, in `as:qa` and in CI alike; every checkpoint is one `checkpoint('<ID>', …)` call holding its
  assertions. The fixture names the step, takes the full-page screenshot into `.qa/<run>/` under the usual name and
  records console errors and 5xx responses since the previous checkpoint.
- **Assertions say what the checkpoint says** — the text, state, count or page of its expected outcome, nothing
  weaker: not only a URL, not "something is visible". Values come from the checkpoint and the test data, never from
  what the page happened to show.
- **Steps are how, assertions are what.** Controls are found as a user finds them — role, label, visible text
  (`getByRole`, `getByLabel`, `getByText`); a CSS or XPath selector only where nothing else identifies the control,
  with a comment saying why. No fixed waits (`waitForTimeout`), no `test.skip` or `test.fixme`, no `try`/`catch` or
  condition around an assertion. Logins come from the environment variables of `index.md`; no secret in a script.
- The header is written by `skills/qa/scripts/qa_scripts.py certify`, never by hand: the scenario, the fingerprint
  of each checkpoint's expected outcome as written at that moment (for a journey also `steps`: its role, viewports,
  start state and steps — not the criteria it crosses), and — on the `certified` line — the date, commit
  and run report of the judged run that passed, and the fingerprint of the file itself.

`qa_scripts.py status` gives each scenario one state:

| State | Meaning | `as:qa` |
|-------|---------|---------|
| `certified` | The script is the one that was certified and every expected outcome reads as it did then | replays it |
| `stale` | An expected outcome was rewritten, added or removed, or a journey's steps changed (`changed` names the checkpoints, and `steps`) | executes in the browser, then repairs the script |
| `uncertified` | The file was edited after it was certified, or never was | executes in the browser, then has the script checked again |
| `missing` | No script | executes in the browser, then records one |

A scenario's script is `orphan` when the journey or criterion is no longer active; `as:qa-docs` offers to delete it.

- **A replay is clean or it does not count.** A script that fails, or passes with a console error or a 5xx response
  recorded, proves nothing either way: the scenario is executed in the browser and judged as always. Only the judge
  says `FAIL`.
- **What a repair may change.** When the app changed on purpose and the scenario still passes in the browser, the
  steps and locators of its script are rewritten. The assertions of a checkpoint whose expected outcome was not
  rewritten stay as they are — a script is never made green by asking for less. A script is not touched while its
  scenario is `FAIL`, `OUTDATED` or `BLOCKED`.
- **Certified only after a check.** A new or repaired script is certified when the scenario passed in the browser in
  the same run, the script passed twice in a row, and a script check — someone who did not write it — found that
  every checkpoint asserts its expected outcome. Any later edit of the file takes the certificate away.
- **What a replay does not see.** It checks the checkpoints, console errors and 5xx responses. The app-wide rules a
  person judges from a screenshot (layout, empty states) and the product check run only for scenarios executed in the
  browser; a full pass in the browser from time to time keeps them honest.

## Run report

`docs/qa/runs/<YYYY-MM-DD>-<target>.md`, target in kebab-case (`journeys`, a journey ID such as `checkout-guest`, `branch-qa-skills`,
`feature-cart`, `explore-checkout`); another run of the same target on the same day takes the next free suffix (`-2`, `-3`, …). Every run writes
a report, also one that selected nothing (it says so) — `as:deliver` reads the report its QA stage wrote.

```markdown
<!-- as:qa lang=en -->
[QA](../index.md) › Runs › 2026-10-29 journeys

# QA run: journeys

**Target:** journeys · **URL:** http://localhost:5173 · **Commit:** `a1b2c3d` · **Host:** Claude Code · **Judge:** independent · **Executed:** 1 by script, 2 in the browser

**Result:** ❌ 1 FAIL · 1 OUTDATED · 5 PASS · 0 BLOCKED

| Checkpoint | Result | Evidence |
|------------|--------|----------|
| first-order-1 | PASS | header shows "Anna" |
| refund-partial-1 | PASS | script `e2e/qa/refund-partial.spec.ts` |
| first-order-2 | FAIL | badge shows 0 after adding — [screenshot](2026-10-29-journeys/first-order-2.png); `POST /api/cart` 500 |
| wishlist-save-1 | OUTDATED | "Wishlist" moved to the account menu (intended, commit `b2c3d4e`) — [screenshot](2026-10-29-journeys/wishlist-save-1.png) |

## App-wide rules

- R1 — FAIL on mobile: checkout button cut off — [screenshot](2026-10-29-journeys/first-order-3-mobile.png).

## Product notes

- first-order-4 — the order confirmation does not say who placed the order; support cannot tell a guest order from
  an account order — [screenshot](2026-10-29-journeys/first-order-4.png).

## Findings

Exploratory runs only: each with steps to reproduce, expected and actual, and evidence.

## Scripts

- Recorded and certified: `e2e/qa/first-order-guest.spec.ts`. Repaired: `e2e/qa/admin-login.spec.ts` (new login form).
- Not certified: `e2e/qa/profile-edit.spec.ts` — the script check: profile-edit-2 asserts only the URL.
- Flaky: refund-partial passed only on the retry (mobile).

## Issues

Saved: `p2-cart-add-returns-500` (first-order-2). Suggested for `as:qa-docs`: wishlist-save-1.
```

- Product notes come from the [product check](../../spec-docs/references/product-check.md): behaviour that passed
  because nothing written names it, but harms the product's users — what was seen, what the product should do
  instead and who loses what. They change no result; their screenshots are kept like those of a `FAIL`. The section
  is left out when there are none.

- Results: `PASS`, `FAIL` (the app breaks an expected outcome or an app-wide rule), `OUTDATED` (the journey no longer
  matches an intended change — see below), `BLOCKED` (could not be checked: missing data, an unreachable step, an
  outcome not visible in the browser; the reason in Evidence).
- **Feature criteria win.** A mismatch with a feature's acceptance criterion is always a `FAIL`. A journey step that
  disagrees with a change made on purpose (a proposal, a feature decision, a commit that says so) is `OUTDATED`.
  When the evidence does not tell which, it is a `FAIL` with the doubt in Evidence.
- `**Judge:**` is `independent` (a subagent judged without the executor's narrative) or `same agent` (no subagents).
- `**Executed:**` is left out when the project has no `## Scripts` section. A checkpoint that passed by a clean
  replay has `script <path>` as its evidence and no judge; `## Scripts` lists what the run recorded, repaired,
  could not certify (with the reason) and saw pass only on a retry, and is left out when empty.
- Only the screenshots of `FAIL` and `OUTDATED` checkpoints are moved next to the report; the rest stay in `.qa/`.
  Issues link the report, not `.qa/`.

## Evidence page

`.qa/<run>/report.html` — one self-contained HTML file for the person who wants to see what QA did: a summary
(counts, everything that is not `PASS` with links, broken rules, what was not checked), then every scenario with its
steps and, under each step, its screenshot and the checkpoints checked after it — expected outcome, result, the
judge's reason, screenshot, console errors and failed requests per viewport. A `FAIL` carries a red `FAILED` banner;
a filter hides the scenarios without problems. `skills/qa/scripts/qa_report.py` renders it from `.qa/<run>/run.json`
and embeds the images, so the file can be moved or sent; it is not committed (the Markdown report is the record).

```json
{
  "title": "journeys", "date": "2026-10-29", "url": "http://localhost:5173", "commit": "a1b2c3d",
  "host": "Claude Code", "judge": "independent", "report": "docs/qa/runs/2026-10-29-journeys.md", "lang": "en",
  "scenarios": [{
    "id": "first-order", "name": "First order", "role": "customer", "given": "a logged-out customer, the QA seed loaded",
    "steps": [
      {"action": "Add the cheapest product to the cart", "observed": "badge stayed 0", "screenshot": "first-order-s2.png"},
      {"action": "Check out with the test card", "observed": "the cart is empty", "not_done": true}
    ],
    "checkpoints": [{
      "id": "first-order-2", "after_step": 1, "expected": "the cart badge shows 1 and the cart lists the product",
      "results": [{"viewport": "desktop", "result": "FAIL", "reason": "badge shows 0 after adding",
                   "screenshot": "first-order-2.png", "console": ["TypeError: cart is undefined"],
                   "requests": ["POST /api/cart 500"]}]
    }],
    "not_executed": ["step 2 — nothing to check out"]
  }],
  "rules": [{"id": "R4", "checkpoint": "first-order-2", "viewport": "desktop", "what": "POST /api/cart returned 500"}],
  "skipped": ["cart/AC4 — planned, phase 2"],
  "product": ["first-order-4: the confirmation does not say who placed the order — support cannot tell a guest order"],
  "notes": ["wishlist-save-1 desktop: price label truncated"],
  "issues": ["p2-cart-add-returns-500 (first-order-2)"],
  "findings": [{"id": "F1", "title": "…", "priority": "p2", "steps": ["…"], "expected": "…", "actual": "…",
                "screenshots": ["F1.png"], "console": [], "requests": []}],
  "tried": ["double submit of the address form — one order"]
}
```

- Screenshot paths are relative to `run.json`. `after_step` is the 1-based step a checkpoint follows (a criterion
  without steps leaves it out). Every checkpoint has one result per viewport, with `result` one of the four values;
  a scenario shows its worst one. A result from a clean replay has `"by": "script"`, the script path as its `reason`
  and no steps. `rules` lists only broken rules; `product` holds the product notes (the page then
  reads "Needs attention" even when every checkpoint passed); `findings` and `tried` are for exploratory runs.
- Required: `scenarios` or `findings`, each scenario's and checkpoint's `id`, and `results`. The rest may be left out.

## Ownership

`as:qa-docs` writes `index.md` and `journeys.md`, and sets up the scripts directory (the configuration and the
fixture). `as:qa` writes `runs/`, `.qa/` (with the evidence page), the scenario scripts, and adds `.qa/` to `.gitignore` (with
consent). Feature pages, the spec and `docs/issues/` keep their own owners; `as:qa` and `as:qa-docs` only offer
issues there, and `as:qa-docs` deletes the issues its applied suggestions resolve.

# Acceptance card format

`docs/features/<slug>/acceptance.md` — what a person reads before merging a delivered feature: per acceptance
criterion the evidence and an auditor's verdict, then the assumptions that need them, then what was built unasked.
One card per feature, rewritten by every `as:audit` run; history is in git. It never repeats the feature page, the
delivery report or the QA run — it links them. In the feature page's language; fixed values stay English. Same
Markdown rules as feature pages ([feature format](../../feature/references/feature-format.md)): marker on the first
line, relative links that resolve, no raw HTML — `spec_lint.py` checks the card with the feature.

```markdown
<!-- as:audit lang=en -->
[Features](../index.md) › [Partial order cancellation](index.md) › Acceptance card

# Acceptance card: Partial order cancellation

**Branch:** `deliver/partial-cancel` · **Base:** `a1b2c3d` · **Commit:** `f6e7d8c` · **Audited:** 2026-10-28 · **Auditor:** Codex · independent · [delivery report](delivery.md)

**Verdict:** 🟡 owner decides — 1 of 2 criteria shown, 1 partly · 1 assumption for you · 1 unrequested change

## Criteria

### AC1 — Cancel one item before shipping ✅ shown

- **Tests:** `ORD-014` `OrderCancelItemsTest.cancelsOneItem` · `ORD-015` `OrderCancelItemsTest.rejectsShippedOrder` (killed)
- **QA:** PASS, desktop and mobile, script `e2e/qa/partial-cancel-AC1.spec.ts` — [run](../../qa/runs/2026-10-28-feature-partial-cancel.md)
- **Why:** the test asserts the item's status and the lower total; the screenshot shows the item marked cancelled and the new total.

![AC1](acceptance/AC1.png)

### AC2 — Refund of the cancelled item 🟡 partly

- **Tests:** `BIL-021` `RefundTest.refundsCancelledItem` · `BIL-022` no test
- **QA:** PASS, desktop — stale (code changed after the run)
- **Why:** the refund amount is asserted; nothing checks a refund the payment provider rejects (`BIL-022`).

## Assumptions

| # | Assumption | Class | Settled by, or what it changes | Reverse | Recorded in |
|---|------------|-------|--------------------------------|---------|-------------|
| 1 | Cancelling the last item cancels the order | 🟡 owner | Otherwise an order with no items stays open and still ships an empty parcel label | cheap | [phase 2 proposal](../../spec/changes/archive/2026-10-28-partial-cancel-refunds.md#open-questions) |
| 2 | Refund to the original payment method | ✅ sourced | [D2](index.md#decisions) | — | start-up |

## Unrequested changes

- `GET /orders/{id}` now returns `cancelledItems` — `backend/orders/OrderController.java:88`. Crosses no non-goal.

## Not delivered

- [AC3](index.md#AC3) — phase 3, ⏳ planned.

## Open items

- `**Rollout:**` deploy Billing first. Issues saved: `p3-bil-022-rejected-refund-untested`.
```

- `**Verdict:**` is one of: `✅ ready` (every criterion in scope `shown`, no `conflict`, no `owner` assumption, no
  unrequested change), `❌ not ready` (a criterion `not shown`, or a `conflict`), `🟡 owner decides` (anything else).
  Emoji and English words are fixed, first on the line; the counts follow.
- `**Auditor:**` is the host that ran the audit, then `independent` (a subagent that never saw the builder's
  reports), `same agent` (no subagents) or `same run` (the Audit stage of `as:deliver`: independent context, the
  same model that built the feature). Another model than the builder's is the stronger check: run `as:audit` on the
  other host and the card replaces this one.
- A criterion heading ends with its verdict — `✅ shown`, `🟡 partly`, `❌ not shown` — like a roadmap phase ends
  with its status. The three lines are a list. `**Tests:**` lists every scenario of `**Realised by:**` with its test (`file or class.test`) or
  `no test`, and the mutation result in brackets when there is one. `**QA:**` is the checkpoint result with its
  viewports, the scenario script in backticks when the criterion has one (the end-to-end test that keeps checking
  it), and the run link, or `no QA run`, `no UI`, with `stale` when code changed after the run.
  `**Why:**` is the auditor's reason, one or two lines.
- The image is the copied screenshot of a `shown` criterion (`acceptance/AC<n>.png`, desktop first); a criterion
  without a user interface, or not `shown`, has none. Other screenshots stay where `as:qa` put them.
- Assumptions are ordered `❌ conflict`, then `🟡 owner` (costly to reverse first), then `✅ sourced`. A `conflict`
  row names the written line it breaks and what the code does instead. `Recorded in` links an archived proposal or
  says `start-up`.
- Sections without content say `None.`; `## Not delivered` and `## Open items` are left out when empty. Open items
  carry the delivery report's `**Rollout:**` and `**Verify:**` items, a dirty tree, screenshots not on this machine, and the issues this audit saved
  (in backticks, not linked — an issue is deleted when fixed).

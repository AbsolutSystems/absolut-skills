import os
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/health/scripts"))
sys.path.insert(0, str(ROOT / "skills/spec-docs/scripts"))
sys.path.insert(0, str(ROOT / "skills/estimate/scripts"))
sys.path.insert(0, str(ROOT / "skills/feature/scripts"))
sys.path.insert(0, str(ROOT / "skills/doctor/scripts"))
sys.path.insert(0, str(ROOT / "skills/qa/scripts"))
sys.path.insert(0, str(ROOT / "skills/design-system/scripts"))

import contrast  # noqa: E402
from doctor import doctor  # noqa: E402
from estimate_totals import check, totals  # noqa: E402
from git_signals import signals  # noqa: E402
from qa_report import counts, data_uri, render, status, validate  # noqa: E402
import qa_scripts  # noqa: E402
from spec_lint import ids_added_on_both, lint, lint_features  # noqa: E402
from xlsx_text import markdown, sheets  # noqa: E402


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_git_signals_coupling_fixed_tests_and_large_commits():
    history = [("feat", {"a/x.py": 3, "b/y.py": 1})] * 5
    history += [("fix flaky", {"a/test_x.py": 2})] * 2
    history += [("format", {f: 0 for f in [f"f{i}.py" for i in range(31)] + ["a/x.py", "b/y.py"]})]
    history += [("lock", {"package-lock.json": 9, "docs/z.md": 9})]
    result = signals(history, ["docs/*", "*lock.json"], max_files=30)
    assert result["coupling"] == [{"a": "a/x.py", "b": "b/y.py", "shared": 5, "confidence": 0.83}]
    assert result["frequently_fixed_tests"] == [{"file": "a/test_x.py", "fix_commits": 2}]
    assert result["skipped_large_commits"] == 1
    assert result["churn"][0] == {"file": "a/x.py", "commits": 6, "lines": 15}
    assert not any(c["file"] in ("package-lock.json", "docs/z.md") for c in result["churn"])


MODULE = """<!-- as:spec-docs lang=en -->
# Orders

[Billing](billing.md#BIL-001)

### <a id="ORD-R1"></a>ORD-R1 — Place

#### <a id="ORD-001"></a>ORD-001 — Place an order
"""

PROPOSAL = """<!-- as:tech-lead lang=en -->
# Cancel

#### <a id="ORD-002"></a>ORD-002 — Cancel

**Kind:** ✅ happy · **Change:** 🆕 added

#### <a id="ORD-001"></a>ORD-001 — Place an order

**Kind:** ✅ happy · **Change:** ✏️ changed
"""


def spec(tmp_path: Path) -> Path:
    root = tmp_path / "docs/spec"
    write(root / "orders.md", MODULE)
    write(root / "billing.md", '# Billing\n\n#### <a id="BIL-001"></a>BIL-001 — Refund\n')
    write(root / "changes/cancel.md", PROPOSAL)
    return root


def test_spec_lint_clean(tmp_path):
    assert lint(spec(tmp_path)) == []


def test_spec_lint_duplicates_html_and_links(tmp_path):
    root = spec(tmp_path)
    write(root / "billing.md", '# Billing\n\n<b>x</b> <https://ok.example>\n\n#### <a id="ORD-001"></a>ORD-001 — Dup\n')
    write(root / "changes/other.md", PROPOSAL.replace("ORD-001", "ORD-009"))
    write(root / "old.html", "<html></html>")
    errors = "\n".join(lint(root))
    assert "legacy HTML page" in errors
    assert "billing.md:3: raw HTML" in errors and "ok.example" not in errors
    assert "duplicate ID 'ORD-001'" in errors
    assert "ID 'ORD-002' added by several open proposals" in errors
    assert "broken anchor 'billing.md#BIL-001'" in errors


def test_spec_lint_against_ref_finds_id_taken_on_other_branch(tmp_path):
    root = spec(tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    git(tmp_path, "checkout", "-qb", "other")
    write(root / "orders.md", MODULE + '\n#### <a id="ORD-002"></a>ORD-002 — Taken elsewhere\n')
    git(tmp_path, "commit", "-qam", "other")
    git(tmp_path, "checkout", "-q", "main")
    import os

    cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        errors = lint(Path("docs/spec"), "other")
    finally:
        os.chdir(cwd)
    assert errors == ["docs/spec/changes/cancel.md: added ID 'ORD-002' already used on other"]


def test_spec_lint_between_finds_id_added_on_two_branches_after_archiving(tmp_path, monkeypatch):
    page = tmp_path / "docs/spec/orders.md"
    write(page, MODULE)
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    for branch, start, number in [("a", "main", "777"), ("b", "main", "777"), ("c", "main", "778"), ("on-a", "a", "779")]:
        git(tmp_path, "checkout", "-qb", branch, start)
        write(page, page.read_text() + f'\n#### <a id="ORD-{number}"></a>ORD-{number} — Added\n')
        git(tmp_path, "commit", "-qam", branch)
    monkeypatch.chdir(tmp_path)
    spec_dir = Path("docs/spec")
    assert ids_added_on_both("a", "b", spec_dir) == ["ORD-777"]
    assert ids_added_on_both("a", "c", spec_dir) == []
    assert ids_added_on_both("a", "on-a", spec_dir) == []  # built on a: the same scenario, not a collision


FEATURE = """<!-- as:feature lang=en -->
[Features](../index.md) › Cancel

# Cancel

### <a id="AC1"></a>AC1 — Cancel one item

**Realised by:** [ORD-001](../../spec/orders.md#ORD-001) · **Source:** [order](sources/2026-10-12-order.pdf)

## Roadmap

### Phase 1 — Place ✅ done

[decision](../../spec/changes/archive/2026-10-01-place.md)

### Phase 2 — Cancel 🔄 in progress

[proposal](../../spec/changes/cancel.md)

### Phase 3 — Mark orders as done, work in progress view ⏳ planned

## Sources

| File | Date |
|------|------|
| [order](sources/2026-10-12-order.pdf) | 2026-10-12 |
"""


def features(tmp_path: Path) -> Path:
    spec(tmp_path)
    root = tmp_path / "docs/features"
    write(root / "index.md", "# Features\n\n[Cancel](cancel/index.md)\n")
    write(root / "cancel/index.md", FEATURE)
    write(root / "cancel/sources/2026-10-12-order.pdf", "%PDF")
    write(root / "cancel/sources/notes.md", "<b>legacy html is fine in sources</b> [x](missing.md)\n")
    write(root / "cancel/sources/.DS_Store", "")
    write(tmp_path / "docs/spec/changes/archive/2026-10-01-place.md", "# Place\n")
    return root


def test_feature_lint_clean_except_unlisted_source(tmp_path):
    assert lint_features(features(tmp_path)) == [
        f"{tmp_path}/docs/features/cancel/index.md: source 'notes.md' is not listed under Sources"
    ]


def test_feature_lint_links_anchors_and_roadmap(tmp_path):
    root = features(tmp_path)
    (root / "cancel/sources/notes.md").unlink()
    text = FEATURE.replace("#ORD-001", "#ORD-099").replace('id="AC1"', 'id="X1"')
    text = text.replace("changes/archive/2026-10-01-place.md", "changes/cancel.md")
    text = text.replace("(../../spec/changes/cancel.md)", "(../../spec/orders.md)")
    write(root / "cancel/index.md", text)
    errors = "\n".join(lint_features(root))
    assert "broken anchor '../../spec/orders.md#ORD-099'" in errors
    assert "malformed anchor 'X1'" in errors
    assert "'Phase 1 — Place ✅ done' is done but links no archived proposal" in errors
    assert "'Phase 2 — Cancel 🔄 in progress' is in progress but links no open proposal" in errors
    assert "Phase 3" not in errors


def test_xlsx_text_shared_inline_and_sparse_cells(tmp_path):
    import zipfile

    main = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rel = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    book = tmp_path / "pricing.xlsx"
    with zipfile.ZipFile(book, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook {main} {rel}><sheets>'
                   '<sheet name="Prices" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/sharedStrings.xml", f'<sst {main}><si><t>Item</t></si><si><t>a|b</t></si></sst>')
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {main}><sheetData>'
                   '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="inlineStr"><is><t>Price</t></is></c></row>'
                   '<row r="2"/>'
                   '<row r="3"><c r="A3" t="s"><v>1</v></c><c r="C3"><f>1+1</f><v>2</v></c></row>'
                   '</sheetData></worksheet>')
    assert markdown(sheets(str(book))) == (
        "## Prices\n\n| Item | Price |  |\n|---|---|---|\n| a\\|b |  | 2 |\n"
    )


ANALYSIS = """# Cancel items

## Estimate

| Step | Block | Min | Likely | Max |
|------|-------|-----|--------|-----|
| 1.1 Cancel operation | Item cancellation | 2 | 3 | 6 |
| 1.2 Refund | Item cancellation | 1 | 2 | 3 |
| 2.1 Questions, demo | Communication | 1,1 | 1,5 | 2 |

Second table after text:

| Step | Block | Min | Likely | Max |
|------|-------|-----|--------|-----|
| 2.2 Docs | Communication | 2.2 | 2.2 | 2.2 |

## Optional additions

| Step | Block | Min | Likely | Max |
|------|-------|-----|--------|-----|
| O1 Email to customer | Cancellation email | 1 | 2 | 4 |
"""

CLIENT = """| Zakres | Godziny | Oczekiwane |
|--------|---------|------------|
| Item cancellation | 3–9 h | 5,5 h |
| **Communication** | 3,3–4,2 h | 4 h |
| **Razem** | 6,3–13,2 h | 9,5 h |

| Opcja | Godziny | Oczekiwane |
|-------|---------|------------|
| Cancellation email | 1–4 h | 2,5 h |
"""

CLIENT_TEXT_NUMBERS = """| Zakres | Opis | Godziny | Oczekiwane |
|--------|------|---------|------------|
| Item cancellation | 3 or 9 h, 5.5 h | 1–2 h | 1 h |
| Communication | | 3,3–4,2 h | 4 h |
| Cancellation email | | 1–4 h | 2,5 h |
"""


def test_estimate_totals_blocks_options_and_pert():
    result, errors = totals(ANALYSIS)
    assert errors == []
    assert result["blocks"] == [
        {"block": "Item cancellation", "min": 3, "likely": 5, "max": 9, "expected": 5.5},
        {"block": "Communication", "min": 3.3, "likely": 3.7, "max": 4.2, "expected": 4},
    ]
    assert result["options"] == [{"block": "Cancellation email", "min": 1, "likely": 2, "max": 4, "expected": 2.5}]
    assert result["total"] == {"min": 6.3, "likely": 8.7, "max": 13.2, "expected": 9.5}
    assert check(result, CLIENT) == []


def test_estimate_totals_reports_bad_rows_and_client_mismatch():
    _, errors = totals(ANALYSIS.replace("| 2 | 3 | 6 |", "| 4 | 3 | x |"))
    assert errors == ["step '1.1 Cancel operation': min, likely and max must be numbers"]
    _, errors = totals(ANALYSIS.replace("| 2 | 3 | 6 |", "| 4 | 3 | 6 |"))
    assert errors == ["step '1.1 Cancel operation': expected min <= likely <= max"]
    result, _ = totals(ANALYSIS)
    errors = check(result, CLIENT.replace("5,5 h", "5 h").replace("| Cancellation email", "| Email"))
    assert errors == [
        "client.md: block 'Item cancellation' should show 3–9 h, expected 5.5 h",
        "client.md: no table row for block 'Cancellation email'",
    ]
    errors = check(result, CLIENT_TEXT_NUMBERS)
    assert errors == [
        "client.md: block 'Item cancellation' should show 3–9 h, expected 5.5 h",
        "client.md: no total row showing 6.3–13.2 h, expected 9.5 h in the table of the blocks",
    ]
    swapped = CLIENT.replace("| 3–9 h | 5,5 h |", "| 5,5–9 h | 3 h |")
    assert check(result, swapped) == ["client.md: block 'Item cancellation' should show 3–9 h, expected 5.5 h"]
    total_row = "| **Razem** | 6,3–13,2 h | 9,5 h |\n"
    total_elsewhere = CLIENT.replace(total_row, "") + "\n" + total_row
    assert check(result, total_elsewhere) == [
        "client.md: no total row showing 6.3–13.2 h, expected 9.5 h in the table of the blocks"
    ]
    _, errors = totals(ANALYSIS.replace("| Step | Block | Min |", "| Step | Area | Min |", 1))
    assert errors[0].startswith("step '1.1 Cancel operation': no column block")


def test_doctor_reports_outdated_and_broken_setup(tmp_path, monkeypatch):
    (tmp_path / "AGENTS.md").write_text("# Repo\n\n<!-- as:working-principles v2 -->\n## Working principles\n"
                                        "<!-- /as:working-principles -->\n")
    (tmp_path / "CLAUDE.md").write_text("@AGENTS.md\n")
    (tmp_path / "app/.guidelines").mkdir(parents=True)
    (tmp_path / "app/AGENTS.md").write_text("- `.guidelines/api-guideline.md` — read before an endpoint.\n")
    (tmp_path / "app/CLAUDE.md").write_text("see AGENTS.md\n")
    (tmp_path / "app/.guidelines/testing-guideline.md").write_text("# Testing guideline\n")
    (tmp_path / "docs/health").mkdir(parents=True)
    (tmp_path / "docs/health/health.css").write_text("/* as:health css v1 — old */\n")
    (tmp_path / "docs/health/2026-01-10.json").write_text("{}")
    (tmp_path / "docs/spec/changes").mkdir(parents=True)
    (tmp_path / "docs/spec/changes/cancel-items.md").write_text("# Cancel items\n")
    (tmp_path / "docs/issues").mkdir(parents=True)
    (tmp_path / "docs/issues/p1-crash.md").write_text("x")
    (tmp_path / "docs/issues/p3-slow.md").write_text("x")
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "add", ".")
    git(tmp_path, "-c", "core.hooksPath=/dev/null", "commit", "-qm", "base", "--date", "2026-01-01T00:00:00")
    subprocess.run(["git", "commit", "--amend", "-qC", "HEAD"], cwd=tmp_path, check=True,
                   env={**os.environ, "GIT_COMMITTER_DATE": "2026-01-01T00:00:00", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t"})
    monkeypatch.chdir(tmp_path)
    checks = doctor(tmp_path, date(2026, 6, 1))["checks"]
    found = {(c["area"], c["status"], c["detail"]) for c in checks}
    assert ("working principles", "WARN", "v2, current is v3") in found
    assert ("agent docs", "WARN", "app: CLAUDE.md is not exactly @AGENTS.md") in found
    assert ("guidelines", "WARN", "app: .guidelines/testing-guideline.md not listed in AGENTS.md") in found
    assert ("guidelines", "WARN", "app: AGENTS.md lists missing .guidelines/api-guideline.md") in found
    assert any(c["area"] == "assets" and c["detail"].startswith("docs/health/health.css: v1") for c in checks)
    assert ("change proposals", "WARN", "cancel-items.md: untouched for 151 days") in found
    assert ("issues", "WARN", "p1: 1, p3: 1") in found
    assert ("health", "WARN", "last run 142 days ago") in found


def test_doctor_checks_what_scenario_scripts_need(tmp_path, monkeypatch):
    (tmp_path / "docs/qa").mkdir(parents=True)
    (tmp_path / "docs/qa/index.md").write_text("# QA\n\n## Scripts\n\n| Directory | Run |\n|-----------|-----|\n"
                                              "| `e2e/qa` | `npx playwright test -c e2e/qa/playwright.config.ts` |\n")
    (tmp_path / "e2e/qa").mkdir(parents=True)
    (tmp_path / "package.json").write_text('{"devDependencies": {"vite": "5"}}')
    cache = tmp_path / "browsers"
    cache.mkdir()
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(cache))
    git(tmp_path, "init", "-q", "-b", "main")
    monkeypatch.chdir(tmp_path)

    def qa():
        return {(c["status"], c["detail"], c["fix"]) for c in doctor(tmp_path, date(2026, 6, 1))["checks"]
                if c["area"] == "qa scripts"}

    assert qa() == {
        ("WARN", "e2e/qa/qa-fixture.ts missing", "as:qa-docs"),
        ("WARN", "@playwright/test is not a dependency of the scripts directory", "add @playwright/test as a dev dependency"),
        ("WARN", f"no Playwright browsers in {cache}", "npx playwright install"),
    }
    (tmp_path / "e2e/qa/qa-fixture.ts").write_text("// as:qa-fixture v0 — old\n")
    (tmp_path / "package.json").write_text('{"devDependencies": {"@playwright/test": "1.49"}}')
    (cache / "chromium-1148").mkdir()
    assert qa() == {("WARN", "qa-fixture.ts: v0, current is v1", "as:qa-docs")}
    (tmp_path / "e2e/qa/qa-fixture.ts").write_text((ROOT / "skills/qa/assets/qa-fixture.ts").read_text())
    assert qa() == {("OK", "e2e/qa: fixture, @playwright/test, browsers", "")}
    (tmp_path / "docs/qa/index.md").write_text("# QA\n")  # no scripts: nothing to check
    assert qa() == set()


def test_doctor_edge_cases_from_review(tmp_path, monkeypatch):
    (tmp_path / "AGENTS.md").write_text("<!-- as:working-principles v9 -->\n<!-- /as:working-principles -->\n"
                                        "Backend rules: `backend/.guidelines/testing-guideline.md`.\n")
    (tmp_path / "CLAUDE.md").write_text("@AGENTS.md\n")
    for app in ("backend", "frontend"):
        (tmp_path / app).mkdir()
        (tmp_path / app / "CLAUDE.md").write_text("@AGENTS.md\n")
    (tmp_path / "backend/pom.xml").write_text("<project/>")
    (tmp_path / "frontend/package.json").write_text("{}")
    (tmp_path / "backend/.guidelines/api").mkdir(parents=True)
    (tmp_path / "backend/.guidelines/testing-guideline.md").write_text("x")
    (tmp_path / "backend/.guidelines/api/errors.md").write_text("x")
    (tmp_path / "backend/AGENTS.md").write_text("- `.guidelines/testing-guideline.md`\n- `.guidelines/api/errors.md`\n")
    (tmp_path / "frontend/AGENTS.md").write_text("# Frontend\n")
    (tmp_path / "docs/spec/changes").mkdir(parents=True)
    (tmp_path / "docs/spec/changes/new.md").write_text("x")
    (tmp_path / "docs/issues").mkdir(parents=True)
    (tmp_path / "docs/issues/P1-crash.md").write_text("x")
    (tmp_path / "docs/health").mkdir(parents=True)
    (tmp_path / "docs/health/2026-99-01.json").write_text("{}")
    git(tmp_path, "init", "-q", "-b", "main")  # no commits yet
    monkeypatch.chdir(tmp_path)
    checks = doctor(tmp_path, date(2026, 6, 1))["checks"]
    found = {(c["area"], c["status"], c["detail"]) for c in checks}
    assert ("working principles", "WARN", "v9, newer than this plugin's v3") in found
    assert not [c for c in checks if c["area"] == "guidelines" and c["status"] == "WARN"]
    assert ("guidelines", "INFO", "frontend: app without guidelines") in found
    assert not [c for c in checks if c["area"] == "change proposals"]
    assert ("issues", "WARN", "not named p<1-4>-<slug>.md: P1-crash.md") in found
    assert ("health", "INFO", "never run") in found


def qa_run(*results: str, journey: str = "checkout-guest") -> dict:
    checkpoints = [
        {"id": f"{journey}-{n}", "after_step": 1, "expected": "<b>seen</b>", "results": [{"viewport": "desktop", "result": r, "screenshot": f"{journey}-{n}.png"}]}
        for n, r in enumerate(results, 1)
    ]
    return {"scenarios": [{"id": journey, "steps": [{"action": "Open", "screenshot": f"{journey}-s1.png"}], "checkpoints": checkpoints}]}


def test_qa_report_marks_failures_and_counts_results():
    run = qa_run("PASS", "FAIL", "OUTDATED")
    assert validate(run) == []
    assert counts(run) == {"FAIL": 1, "BLOCKED": 0, "OUTDATED": 1, "PASS": 1}
    assert status(run["scenarios"][0]) == "FAIL"
    page, missing = render(run, lambda path: None if path == "checkout-guest-2.png" else "data:image/png;base64,AAAA")
    assert missing == ["checkout-guest-2.png"]
    assert page.count('<span class="banner">FAILED</span>') == 1
    assert '<a href="#checkout-guest-2-desktop">checkout-guest-2</a>' in page  # linked from the summary
    assert 'id="checkout-guest"' in page and 'id="checkout-guest-2"' in page
    assert "&lt;b&gt;seen&lt;/b&gt;" in page and "<b>seen</b>" not in page
    assert "Everything checked passed" not in page
    assert "Everything checked passed" in render(qa_run("PASS"), lambda path: "data:,")[0]


def test_qa_report_product_notes_need_attention_though_all_passed():
    run = qa_run("PASS") | {"product": ["ticket-create-2: the ticket has no <author>"]}
    assert counts(run) == {"FAIL": 0, "BLOCKED": 0, "OUTDATED": 0, "PASS": 1}
    page = render(run, lambda path: "data:,")[0]
    assert "Everything checked passed" not in page and "Needs attention" in page
    assert "<b>Product notes</b>" in page and "the ticket has no &lt;author&gt;" in page


def test_qa_report_rejects_unknown_result_and_unjudged_checkpoint():
    run = qa_run("PASSED")
    run["scenarios"][0]["checkpoints"].append({"id": "checkout-guest-9", "results": []})
    errors = validate(run)
    assert any("'PASSED' is not one of" in e for e in errors)
    assert any(e.startswith("checkout-guest-9: no results") for e in errors)
    assert validate({}) == ["run has no scenarios and no findings"]
    assert status({"id": "J2"}) == "BLOCKED"


def test_qa_report_links_legacy_journey_ids():
    page = render(qa_run("FAIL", journey="J2"), lambda path: "data:,")[0]
    assert '<a href="#J2-1-desktop">J2-1</a>' in page
    assert 'id="J2"' in page and 'id="J2-1"' in page


def test_qa_report_embeds_only_images_inside_the_run_directory(tmp_path):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "a.png").write_bytes(b"png")
    (tmp_path / "secret.png").write_bytes(b"png")
    (run_dir / "notes.txt").write_text("x")
    assert data_uri(run_dir, "a.png") == "data:image/png;base64,cG5n"
    assert data_uri(run_dir, "../secret.png") is None
    assert data_uri(run_dir, "notes.txt") is None
    assert data_uri(run_dir, "gone.png") is None


QA_JOURNEYS = """<!-- as:qa-docs lang=en -->
# Journeys

### <a id="first-order"></a>First order

**Role:** customer

1. Open the shop and log in.

**Checkpoints:**

- **first-order-1** (after step 1) — the header shows the customer's name.
- **first-order-2** (after step 2) — the cart badge shows 1 and the cart lists the product
  with its price.

### <a id="wishlist-share"></a>~~Share a wishlist~~

**Status:** 🗑️ removed

- **wishlist-share-1** (after step 1) — a link is shown.
"""

QA_FEATURE = """<!-- as:feature lang=en -->
# Cart

### <a id="AC1"></a>AC1 — Add a product

> As a customer I can add a product to the cart.

**Realised by:** planned — phase 1

### <a id="AC2"></a>~~AC2 — Gift wrap~~

> Removed.
"""

QA_SCRIPT = "import { test, expect } from './qa-fixture';\n\ntest('first-order', async ({ page, checkpoint }) => {});\n"


def qa_docs(tmp_path: Path) -> dict:
    write(tmp_path / "docs/qa/journeys.md", QA_JOURNEYS)
    write(tmp_path / "docs/features/cart/index.md", QA_FEATURE)
    return qa_scripts.scenarios(tmp_path / "docs/qa", tmp_path / "docs/features")


def test_qa_scripts_finds_active_scenarios_with_wrapped_checkpoints(tmp_path):
    known = qa_docs(tmp_path)
    assert list(known) == ["first-order", "cart/AC1"]  # the removed journey and criterion are left out
    assert list(known["first-order"]) == ["first-order-1", "first-order-2", "steps"]
    assert known["first-order"]["first-order-2"] == qa_scripts.fingerprint(
        "the cart badge shows 1 and the cart lists the product with its price."
    )
    assert list(known["cart/AC1"]) == ["cart/AC1"]


def test_qa_scripts_state_follows_the_script_and_the_written_outcome(tmp_path):
    known = qa_docs(tmp_path)
    scripts = tmp_path / "e2e/qa"
    assert {s["id"]: s["state"] for s in qa_scripts.status(scripts, known)["scenarios"]} == {
        "first-order": "missing", "cart/AC1": "missing"}

    script = scripts / "first-order.spec.ts"
    write(script, QA_SCRIPT)
    # a script without a header (hand-written, or not yet certified) is found by its file name, never `missing`
    assert qa_scripts.status(scripts, known)["scenarios"][0] == {
        "id": "first-order", "state": "uncertified", "script": script.as_posix(), "changed": []}
    certified = qa_scripts.certify(QA_SCRIPT, "first-order", known["first-order"], "2026-10-29", "a1b2c3d", "docs/qa/runs/r.md")
    write(script, certified)
    assert qa_scripts.status(scripts, known)["scenarios"][0] == {
        "id": "first-order", "state": "certified", "script": script.as_posix(), "changed": []}
    assert qa_scripts.certify(certified, "first-order", known["first-order"], "2026-10-29", "a1b2c3d", "docs/qa/runs/r.md") == certified

    # an edit of the script after certification, even of one assertion, takes the certificate away
    assert qa_scripts.state(certified.replace("=> {}", "=> { expect(1).toBe(1); }"), known["first-order"]) == ("uncertified", [])
    # a rewritten expected outcome makes the script stale and names the checkpoint
    write(tmp_path / "docs/qa/journeys.md", QA_JOURNEYS.replace("shows 1", "shows 2"))
    rewritten = qa_scripts.scenarios(tmp_path / "docs/qa", tmp_path / "docs/features")
    assert qa_scripts.state(certified, rewritten["first-order"]) == ("stale", ["first-order-2"])
    # so does a changed step or start state, while the criteria a journey crosses do not count
    write(tmp_path / "docs/qa/journeys.md", QA_JOURNEYS.replace("Open the shop", "Open the wholesale shop"))
    resteps = qa_scripts.scenarios(tmp_path / "docs/qa", tmp_path / "docs/features")
    assert qa_scripts.state(certified, resteps["first-order"]) == ("stale", ["steps"])
    write(tmp_path / "docs/qa/journeys.md", QA_JOURNEYS.replace("**Role:** customer", "**Role:** customer · **Crosses:** [Cart AC1](../features/cart/index.md#AC1)"))
    crossing = qa_scripts.scenarios(tmp_path / "docs/qa", tmp_path / "docs/features")
    assert qa_scripts.state(certified, crossing["first-order"]) == ("certified", [])
    # a script whose scenario is no longer active is an orphan
    write(scripts / "wishlist-share.spec.ts", "// as:qa scenario wishlist-share\n")
    assert qa_scripts.status(scripts, known)["orphans"] == [(scripts / "wishlist-share.spec.ts").as_posix()]


def test_qa_scripts_results_are_green_only_without_failures_and_noise():
    import base64, json

    def attachment(cid, noise):
        body = base64.b64encode(json.dumps({"screenshot": f".qa/r/{cid}.png", "noise": noise}).encode()).decode()
        return {"name": f"as-qa:{cid}", "contentType": "application/json", "body": body}

    def spec(title, project, status, noise=(), step_error=None):
        steps = [{"title": f"{title}-1"}, {"title": f"{title}-2", **({"error": {"message": step_error}} if step_error else {})}]
        result = {"status": status, "steps": steps, "attachments": [attachment(f"{title}-1", list(noise))]}
        if step_error:
            result["error"] = {"message": f"\x1b[31m{step_error}\x1b[39m"}
        return {"title": title, "tests": [{"projectName": project, "results": [result]}]}

    report = {"suites": [{"specs": [spec("first-order", "desktop", "passed")], "suites": [{"specs": [
        spec("first-order", "mobile", "failed", step_error="badge shows 0"),
        spec("refund-partial", "desktop", "passed", noise=["request: POST /api/refund 500"]),
        spec("wishlist-save", "desktop", "passed"),
    ]}]}]}
    found = {r["id"]: r for r in qa_scripts.results(report)}
    assert found["first-order"]["state"] == "red"
    assert found["first-order"]["failed"] == [{"viewport": "mobile", "step": "first-order-2", "message": "badge shows 0"}]
    assert found["refund-partial"]["state"] == "red" and found["refund-partial"]["failed"] == []  # passed, but a 5xx
    assert found["wishlist-save"]["state"] == "green"
    assert found["wishlist-save"]["checkpoints"] == [
        {"id": "wishlist-save-1", "viewport": "desktop", "screenshot": ".qa/r/wishlist-save-1.png", "noise": []}]


def test_doctor_checks_tauri_build_cache_sweep(tmp_path, monkeypatch):
    (tmp_path / "desktop/src-tauri").mkdir(parents=True)
    (tmp_path / "desktop/src-tauri/Cargo.toml").write_text("[package]\n")
    (tmp_path / "desktop/package.json").write_text('{"scripts": {"dev": "vite"}}')
    git(tmp_path, "init", "-q", "-b", "main")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("doctor.shutil.which", lambda name: None if name == "cargo-sweep" else "/bin/" + name)

    def tauri():
        return {(c["status"], c["detail"], c["fix"]) for c in doctor(tmp_path, date(2026, 6, 1))["checks"]
                if c["area"] == "tauri"}

    assert tauri() == {
        ("WARN", "desktop: no package.json script running cargo sweep", "as:init"),
        ("WARN", "cargo-sweep not installed", "cargo install cargo-sweep"),
    }
    (tmp_path / "desktop/package.json").write_text('{"scripts": {"clean:target": "cargo sweep --time 1 src-tauri"}}')
    monkeypatch.setattr("doctor.shutil.which", lambda name: "/bin/" + name)
    assert tauri() == {("OK", "cargo-sweep and the sweep script in 1 Tauri app(s)", "")}
    (tmp_path / "desktop/src-tauri/Cargo.toml").unlink()  # not a Tauri project: nothing to check
    assert tauri() == set()


def test_contrast_wcag_ratios_and_thresholds(capsys):
    assert contrast.check("#000:#ffffff") == {"pair": "#000:#ffffff", "ratio": 21.0, "aa_text": True, "aa_large": True}
    grey = contrast.check("#777777:#fff")  # WCAG: 4.48, the classic just-fails-AA grey
    assert (grey["ratio"], grey["aa_text"], grey["aa_large"]) == (4.48, False, True)
    assert contrast.check("#fff:#777777")["ratio"] == 4.48  # order does not matter
    assert contrast.main(["#12345:#fff"]) == 1
    assert capsys.readouterr().out.startswith("ERROR ")

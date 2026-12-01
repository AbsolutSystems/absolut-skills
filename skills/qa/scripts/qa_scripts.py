#!/usr/bin/env python3
"""Scenario scripts of as:qa: which can be replayed, certify one, read a replay's results (stdlib only).

Usage:
  qa_scripts.py status --scripts <dir> [--qa docs/qa] [--features docs/features]
  qa_scripts.py certify <script> --scenario <id> --report <run report> --commit <sha> [--date YYYY-MM-DD]
                        [--qa docs/qa] [--features docs/features]
  qa_scripts.py results <playwright json report>

A scenario is an active journey of docs/qa/journeys.md or an active acceptance criterion of a feature page
(`<slug>/AC<n>`). Its script carries a header written by `certify`:

  // as:qa scenario first-order
  // as:qa checkpoint first-order-1 3f9a1c2e4b5d
  // as:qa checkpoint steps 5be2d0c41a7f
  // as:qa certified 2026-10-29 a1b2c3d docs/qa/runs/2026-10-29-journeys.md 9c1e07aa52b1

The checkpoint value is the fingerprint of the expected outcome as written when the script was certified; `steps`
(journeys only) fingerprints the role, viewports, start state and steps — what the script does to get there; the last
value of the certified line is the fingerprint of the file without that line. `status` prints JSON with one state per
scenario: `certified` (replay it), `stale` (an expected outcome or a journey's steps were rewritten,
added or removed since), `uncertified`
(the file changed after it was certified, or never was) and `missing`; plus `orphans`, scripts of scenarios that are
no longer active. `results` prints one entry per scenario of a replay: `green` only when every viewport passed and
the fixture recorded no console error and no 5xx response. Errors are printed as `ERROR …` lines with exit code 1.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

HEADING_RE = re.compile(r"^###\s+((?:<a id=\"[^\"]+\"></a>)+)(.*)$")
ANCHOR_RE = re.compile(r'<a id="([^"]+)"></a>')
CHECKPOINT_RE = re.compile(r"^- \*\*([A-Za-z0-9-]+)\*\*\s*(?:\([^)]*\))?\s*[—-]\s*(.*)$")
REMOVED_RE = re.compile(r"\*\*Status:\*\*\s*🗑️")
AC_RE = re.compile(r"^AC\d+$")
HEADER_RE = re.compile(r"^// as:qa (scenario|checkpoint|certified)\s+(.*)$")
CROSSES_RE = re.compile(r"\s*·\s*\*\*Crosses:\*\*.*$")
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
SCRIPT_GLOBS = ("*.spec.ts", "*.spec.js", "*.spec.mjs")
ATTACHMENT = "as-qa:"


def fingerprint(text: str) -> str:
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:12]


def blocks(text: str) -> list[tuple[list[str], str, list[str]]]:
    """(anchor ids, title, body lines) of every `###` heading that has an anchor."""
    found, current = [], None
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if m:
            current = (ANCHOR_RE.findall(m.group(1)), m.group(2).strip(), [])
            found.append(current)
        elif line.startswith("#"):
            current = None
        elif current is not None:
            current[2].append(line)
    return found


def removed(title: str, body: list[str]) -> bool:
    return title.startswith("~~") or any(REMOVED_RE.search(line) for line in body)


def journeys(text: str) -> dict[str, dict[str, str]]:
    """Active journeys: journey ID → {checkpoint ID: fingerprint of its expected outcome}."""
    found: dict[str, dict[str, str]] = {}
    for ids, title, body in blocks(text):
        if removed(title, body):
            continue
        checkpoints: dict[str, str] = {}
        steps: list[str] = []  # role, viewports, start state and steps: everything above **Checkpoints:**
        in_steps, current = True, None
        for line in body:
            in_steps = in_steps and not line.startswith("**Checkpoints:**")
            if in_steps and not line.startswith("**Was:**"):
                steps.append(CROSSES_RE.sub("", line))  # links to the criteria it crosses do not change the path
            m = CHECKPOINT_RE.match(line)
            if m:
                current = m.group(1)
                checkpoints[current] = m.group(2)
            elif current and line.startswith(" ") and line.strip():
                checkpoints[current] += " " + line.strip()  # a wrapped checkpoint line
            else:
                current = None
        if checkpoints:
            found[ids[0]] = {cid: fingerprint(expected) for cid, expected in checkpoints.items()}
            found[ids[0]]["steps"] = fingerprint(" ".join(steps))
    return found


def criteria(slug: str, text: str) -> dict[str, dict[str, str]]:
    """Active acceptance criteria of one feature page: `<slug>/AC<n>` → {same ID: fingerprint of title and quote}."""
    found = {}
    for ids, title, body in blocks(text):
        if not AC_RE.match(ids[0]) or removed(title, body):
            continue
        quote = " ".join(line.lstrip("> ").strip() for line in body if line.startswith(">"))
        sid = f"{slug}/{ids[0]}"
        found[sid] = {sid: fingerprint(f"{title} {quote}")}
    return found


def scenarios(qa: Path, features: Path) -> dict[str, dict[str, str]]:
    found: dict[str, dict[str, str]] = {}
    page = qa / "journeys.md"
    if page.is_file():
        found.update(journeys(page.read_text(encoding="utf-8")))
    for page in sorted(features.glob("*/index.md")) if features.is_dir() else []:
        found.update(criteria(page.parent.name, page.read_text(encoding="utf-8")))
    return found


def header(text: str) -> dict:
    """The as:qa header of a script: scenario, {checkpoint: fingerprint}, and the certified line's fields."""
    found: dict = {"scenario": None, "checkpoints": {}, "certified": None}
    for line in text.splitlines():
        m = HEADER_RE.match(line)
        if not m:
            continue
        kind, parts = m.group(1), m.group(2).split()
        if kind == "scenario" and parts:
            found["scenario"] = parts[0]
        elif kind == "checkpoint" and len(parts) >= 2:
            found["checkpoints"][parts[0]] = parts[1]
        elif kind == "certified" and len(parts) >= 4:
            found["certified"] = {"date": parts[0], "commit": parts[1], "report": parts[2], "file": parts[3]}
    return found


def body_fingerprint(text: str) -> str:
    """Fingerprint of the script without its certified line, line endings normalised."""
    lines = [line.rstrip() for line in text.splitlines() if not line.startswith("// as:qa certified")]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:12]


def state(text: str, current: dict[str, str]) -> tuple[str, list[str]]:
    """State of one script against the scenario as written now, with the checkpoints that differ."""
    head = header(text)
    if not head["scenario"]:
        return "uncertified", []  # never certified: a hand-written script, or the recorder's before `certify`
    changed = sorted(c for c in set(current) | set(head["checkpoints"]) if current.get(c) != head["checkpoints"].get(c))
    if changed:
        return "stale", changed
    if not head["certified"] or head["certified"]["file"] != body_fingerprint(text):
        return "uncertified", []
    return "certified", []


def status(scripts: Path, known: dict[str, dict[str, str]]) -> dict:
    files: dict[str, Path] = {}
    orphans = []
    by_name = {sid.replace("/", "-"): sid for sid in known}
    for pattern in SCRIPT_GLOBS:
        for path in sorted(scripts.rglob(pattern)) if scripts.is_dir() else []:
            sid = header(path.read_text(encoding="utf-8"))["scenario"] or by_name.get(path.name.split(".spec.")[0])
            if sid in known:
                files[sid] = path
            elif sid:
                orphans.append(path.as_posix())
    result = []
    for sid, current in known.items():
        path = files.get(sid)
        found, changed = state(path.read_text(encoding="utf-8"), current) if path else ("missing", [])
        result.append({"id": sid, "state": found, "script": path.as_posix() if path else None, "changed": changed})
    return {"scenarios": result, "orphans": orphans}


def certify(text: str, sid: str, current: dict[str, str], day: str, commit: str, report: str) -> str:
    """The script with a fresh header: scenario, current checkpoint fingerprints, certified line."""
    body = "\n".join(line for line in text.splitlines() if not HEADER_RE.match(line)).lstrip("\n")
    lines = [f"// as:qa scenario {sid}"] + [f"// as:qa checkpoint {cid} {fp}" for cid, fp in current.items()]
    plain = "\n".join(lines) + "\n" + body + "\n"
    certified = f"// as:qa certified {day} {commit} {report} {body_fingerprint(plain)}"
    return "\n".join(lines + [certified]) + "\n" + body + "\n"


def specs(suite: dict):
    yield from suite.get("specs", [])
    for child in suite.get("suites", []):
        yield from specs(child)


def results(report: dict) -> list[dict]:
    """One entry per scenario (spec title) of a Playwright JSON report."""
    found: dict[str, dict] = {}
    for suite in report.get("suites", []):
        for spec in specs(suite):
            entry = found.setdefault(spec["title"], {"id": spec["title"], "state": "green", "checkpoints": [], "failed": []})
            for test in spec.get("tests", []):
                viewport = test.get("projectName", "")
                runs = test.get("results", [])
                if not runs:
                    entry["failed"].append({"viewport": viewport, "step": None, "message": "not run"})
                    continue
                last = runs[-1]
                for attachment in last.get("attachments", []):
                    if attachment.get("name", "").startswith(ATTACHMENT) and attachment.get("body"):
                        data = json.loads(base64.b64decode(attachment["body"]))
                        entry["checkpoints"].append({
                            "id": attachment["name"][len(ATTACHMENT):], "viewport": viewport,
                            "screenshot": data.get("screenshot"), "noise": data.get("noise", []),
                        })
                if last.get("status") != "passed":
                    step = next((s["title"] for s in last.get("steps", []) if s.get("error")), None)
                    message = ANSI_RE.sub("", (last.get("error") or {}).get("message", last.get("status", "")))
                    entry["failed"].append({"viewport": viewport, "step": step, "message": message.strip()[:500]})
                elif len(runs) > 1:
                    entry.setdefault("flaky", []).append(viewport)  # passed only on a retry
    for entry in found.values():
        if entry["failed"] or any(c["noise"] for c in entry["checkpoints"]):
            entry["state"] = "red"
    return list(found.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "certify"):
        p = sub.add_parser(name)
        p.add_argument("--qa", default="docs/qa", type=Path)
        p.add_argument("--features", default="docs/features", type=Path)
    sub.choices["status"].add_argument("--scripts", required=True, type=Path)
    c = sub.choices["certify"]
    c.add_argument("script", type=Path)
    c.add_argument("--scenario", required=True)
    c.add_argument("--report", required=True)
    c.add_argument("--commit", required=True)
    c.add_argument("--date", default=date.today().isoformat())
    sub.add_parser("results").add_argument("report", type=Path)
    args = parser.parse_args()

    if args.command == "results":
        try:
            report = json.loads(args.report.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            print(f"ERROR {args.report}: {error}")
            return 1
        print(json.dumps(results(report), ensure_ascii=False, indent=2))
        return 0
    known = scenarios(args.qa, args.features)
    if args.command == "status":
        print(json.dumps(status(args.scripts, known), ensure_ascii=False, indent=2))
        return 0
    if args.scenario not in known:
        print(f"ERROR {args.scenario}: not an active journey or acceptance criterion")
        return 1
    if not args.script.is_file():
        print(f"ERROR {args.script}: no such script")
        return 1
    text = certify(args.script.read_text(encoding="utf-8"), args.scenario, known[args.scenario], args.date, args.commit, args.report)
    args.script.write_text(text, encoding="utf-8")
    print(json.dumps({"script": args.script.as_posix(), "scenario": args.scenario, "state": state(text, known[args.scenario])[0]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())

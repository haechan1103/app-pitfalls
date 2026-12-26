#!/usr/bin/env python3
"""Keep score of a checkup: count the verdicts, save them in the project, compare with the last run.

    python3 scorecard.py template --patterns login-fails,logged-out > results.json   # a form to fill in
    python3 scorecard.py template --all > results.json
    python3 scorecard.py template --from-preview suggestions.json > results.json
    python3 scorecard.py template --last --project . > results.json   # the same checks as the last saved run
    python3 scorecard.py check results.json --project . --lang ko    # validate and print without saving
    python3 scorecard.py save results.json --project .      # also save this checkup for later comparison
    python3 scorecard.py show --project .                   # past checkups of this project

A results file is {"scope": "full" | "quick", "project": "name", "checks": [{...}]}. Each check has:
  id        from the form
  verdict   pass, partial, gap, unknown (cannot tell from the code), or na (does not apply)
  where     "path/file.ext:line" of the code that was read; required for pass, partial and gap
  severity  critical, high, medium or low; required for partial and gap
  problem   one short line: what a user of the app runs into; required for partial and gap
  cause     one short line: what the code does at `where` that leads to it (required for critical and high)
  fix       one short line: what to change; required for partial and gap
  verify    one short line: how to see that it is fixed (required for partial and gap)
  note      anything else (required for unknown; say what would settle it)

Counting is done here, not by hand, so the numbers in a report are exact. Saved runs live in
<project>/.app-pitfalls/checkups/. Standard library only.

Exit codes: 0 done, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from project_files import folder_for, previous_runs, verify_location
from inline_report import render, summary

CATALOG = Path(__file__).resolve().parent.parent / "data" / "checks.json"
VERDICTS = ("pass", "partial", "gap", "unknown", "na")
JUDGED = ("pass", "partial", "gap")
OPEN = ("partial", "gap")
SEVERITIES = ("critical", "high", "medium", "low")
TEXT_FIELDS = ("where", "severity", "problem", "cause", "fix", "verify", "note")


def load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def tally(results: list[dict], catalog_items: dict[str, dict]) -> dict:
    """Counts per verdict: overall, for main and minor checks, per area, and open items per severity."""
    def empty():
        return {verdict: 0 for verdict in VERDICTS}
    overall, main, minor, areas = empty(), empty(), empty(), {}
    severity = {level: 0 for level in SEVERITIES}
    for result in results:
        item = catalog_items[result["id"]]
        for bucket in (overall, minor if item["minor"] else main, areas.setdefault(item["area"], empty())):
            bucket[result["verdict"]] += 1
        if result["verdict"] in OPEN and result.get("severity") in severity:
            severity[result["severity"]] += 1
    return {"overall": overall, "main": main, "minor": minor, "areas": areas, "severity": severity}


def judged(counts: dict) -> int:
    return counts["pass"] + counts["partial"] + counts["gap"]


def compare_runs(previous: dict, results: list[dict]) -> dict:
    """Change against the previous run, on the checks both runs judged."""
    before = {r["id"]: r["verdict"] for r in previous["checks"]}
    now = {r["id"]: r["verdict"] for r in results}
    both = [cid for cid in now if before.get(cid) in JUDGED and now[cid] in JUDGED]
    return {
        "since": previous["saved_at"][:10], "judged_both": len(both),
        "passed_then": sum(1 for cid in both if before[cid] == "pass"),
        "passed_now": sum(1 for cid in both if now[cid] == "pass"),
        "fixed": [cid for cid in both if before[cid] != "pass" and now[cid] == "pass"],
        "improved": [cid for cid in both if before[cid] == "gap" and now[cid] == "partial"],
        "regressed": [cid for cid in both if before[cid] == "pass" and now[cid] != "pass"],
        "worsened": [cid for cid in both if before[cid] == "partial" and now[cid] == "gap"],
        "unverified": [cid for cid in before if before[cid] in OPEN and now.get(cid) not in JUDGED],
        "first_time": [cid for cid in now if now[cid] in JUDGED and before.get(cid) not in JUDGED],
    }


def form_row(item: dict, extra: dict | None = None) -> dict:
    row = {"id": item["id"], "minor": item["minor"], "text": item["text"], "verdict": "", "where": "",
           "severity": "", "problem": "", "cause": "", "fix": "", "verify": "", "note": ""}
    row.update(extra or {})
    return row


def command_template(args, catalog: dict) -> int:
    if args.last:
        runs = previous_runs(Path(args.project).resolve())
        if not runs:
            print("No saved checkup in this project yet. Use --patterns or --all.", file=sys.stderr)
            return 2
        previous = json.loads(runs[-1].read_text(encoding="utf-8"))
        before = {row["id"]: row for row in previous["checks"]}
        items = [item for item in catalog["items"] if item["id"] in before]
        print(json.dumps({"scope": previous.get("scope") or "quick", "project": previous.get("project") or "", "checks": [
            form_row(item, {"last_time": {"verdict": before[item["id"]]["verdict"], "where": before[item["id"]].get("where", "")}})
            for item in items]}, ensure_ascii=False, indent=1))
        return 0
    if args.from_preview or args.ids:
        if args.from_preview:
            preview = json.loads(Path(args.from_preview).read_text(encoding="utf-8"))
            if not isinstance(preview, dict) or preview.get("kind") != "test_suggestions":
                raise ValueError("Use the JSON from first_run.py --json.")
            ids = {cid for card in preview["cards"] for cid in card["checks"]}
        else:
            ids = {item.strip() for item in args.ids.split(",") if item.strip()}
        items = [item for item in catalog["items"] if item["id"] in ids and not (args.no_minor and item["minor"])]
        if not items or ids - {item["id"] for item in catalog["items"]}:
            raise ValueError("Choose one or more known check IDs.")
        print(json.dumps({"scope": "focused", "project": "", "checks": [form_row(item) for item in items]},
                         ensure_ascii=False, indent=1))
        return 0
    wanted = None if args.all else {name.strip() for name in (args.patterns or "").split(",") if name.strip()}
    known = {entry["id"] for entry in catalog["patterns_list"]}
    if wanted is not None and (not wanted or wanted - known):
        print(f"Give --all or --patterns with ids from the catalog. Unknown: {sorted((wanted or set()) - known)}", file=sys.stderr)
        return 2
    items = [item for item in catalog["items"] if (wanted is None or item["pattern"] in wanted) and not (args.no_minor and item["minor"])]
    print(json.dumps({"scope": "full" if args.all and not args.no_minor else "quick", "project": "", "checks": [form_row(item) for item in items]},
                     ensure_ascii=False, indent=1))
    return 0


def command_grade(args, catalog: dict) -> int:
    catalog_items = {item["id"]: item for item in catalog["items"]}
    try:
        data = json.loads(Path(args.results).read_text(encoding="utf-8"))
        rows = data["checks"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot read the results file: {error}", file=sys.stderr)
        return 2
    project = Path(args.project).resolve()
    if not isinstance(rows, list) or not rows or len(rows) > len(catalog_items):
        raise ValueError("Give a non-empty list of checks from this catalog.")
    scope = data.get("scope") or "quick"
    if scope not in ("quick", "focused", "full") or (scope == "full" and len(rows) != len(catalog_items)):
        raise ValueError("Use focused or quick for a subset. A full checkup covers the whole catalog.")
    if not isinstance(data.get("project", ""), str) or len(data.get("project", "")) > 180:
        raise ValueError("Expected a short project name.")
    sizes = {}
    problems, results, seen = [], [], set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError("Each row needs a check ID.")
        if any(not isinstance(row.get(k, ""), str) or len(row.get(k, "")) > 2000 for k in TEXT_FIELDS):
            raise ValueError("Keep the evidence, notes and directions to short text fields.")
        cid = row.get("id")
        fields = {name: str(row.get(name) or "").strip() for name in TEXT_FIELDS}
        verdict = str(row.get("verdict") or "").strip().lower()
        fields["severity"] = fields["severity"].lower()
        if cid not in catalog_items:
            problems.append(f"{cid}: not a check id in this catalog")
        elif cid in seen:
            problems.append(f"{cid}: listed twice")
        elif verdict not in VERDICTS:
            problems.append(f"{cid}: verdict must be one of {', '.join(VERDICTS)} (got \"{verdict}\")")
        elif (verdict in JUDGED or fields["where"]) and not verify_location(fields["where"], project, sizes):
            problems.append(f"{cid}: use a real project-relative file:line, or mark it unknown with a note.")
        elif verdict == "unknown" and not fields["note"]:
            problems.append(f"{cid}: explain what would settle this unknown.")
        elif verdict in OPEN and fields["severity"] not in SEVERITIES:
            problems.append(f"{cid}: \"{verdict}\" needs `severity`: one of {', '.join(SEVERITIES)}")
        elif verdict in OPEN and fields["severity"] in ("critical", "high") and not fields["cause"]:
            problems.append(f"{cid}: high impact needs a code-level cause.")
        elif verdict in OPEN and not fields["verify"]:
            problems.append(f"{cid}: include a specific regression test in verify.")
        elif verdict in OPEN and not (fields["problem"] and fields["fix"]):
            problems.append(f"{cid}: \"{verdict}\" needs `problem` and `fix`, one short line each")
        else:
            seen.add(cid)
            if verdict not in OPEN:
                fields["severity"] = ""
            results.append({"id": cid, "verdict": verdict, **fields})
    if problems:
        print(f"{len(problems)} problems, nothing saved:", file=sys.stderr)
        for problem in problems[:40]:
            print(f"  {problem}", file=sys.stderr)
        return 2

    earlier = previous_runs(project)
    counts = tally(results, catalog_items)
    change = compare_runs(json.loads(earlier[-1].read_text(encoding="utf-8")), results) if earlier else None
    now = datetime.now(timezone.utc)
    record = {"saved_at": now.isoformat(timespec="seconds"), "scope": scope,
              "project": str(data.get("project") or "").strip() or project.name,
              "catalog": {"version": catalog["version"], "patterns": catalog["patterns"], "checks": catalog["checks"]},
              "counts": counts, "change": change, "checks": results}
    text = render(record, catalog, args.lang, args.details)
    if args.command == "check":
        print(text)
        return 0
    folder = folder_for(project, create=True)
    target = folder / f"{now.strftime('%Y%m%d-%H%M%S%f')}.json"
    with target.open("x", encoding="utf-8") as out:
        out.write(json.dumps(record, ensure_ascii=False, indent=1) + "\n")

    print(text)
    print(("\n저장 위치  " if args.lang == "ko" else "\nSaved  ") + str(target))
    return 0


def command_show(args, catalog: dict) -> int:
    runs = previous_runs(Path(args.project).resolve())
    if not runs:
        print("이 프로젝트에 저장된 점검이 없어요." if args.lang == "ko" else "No saved checkups in this project yet.")
        return 0
    pattern_of = {item["id"]: item["pattern"] for item in catalog["items"]}
    for path in runs:
        record = json.loads(path.read_text(encoding="utf-8"))
        counts = record["counts"]["overall"]
        patterns = sorted({pattern_of[row["id"]] for row in record["checks"] if row["id"] in pattern_of})
        print(f"{path.stem}  {summary(counts, args.lang)}")
        print("  " + ", ".join(patterns))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Keep score of a checkup and compare with the last one.")
    commands = parser.add_subparsers(dest="command", required=True)
    template = commands.add_parser("template", help="print a results form for chosen patterns or the whole catalog")
    selection = template.add_mutually_exclusive_group(required=True)
    selection.add_argument("--from-preview", help="JSON from first_run.py --json")
    selection.add_argument("--ids", help="comma-separated individual check IDs")
    selection.add_argument("--patterns", help="comma-separated pattern ids")
    selection.add_argument("--all", action="store_true", help="every check in the catalog")
    template.add_argument("--no-minor", action="store_true", help="leave out minor checks")
    selection.add_argument("--last", action="store_true", help="the checks of this project's last saved run, with last time's verdicts for reference")
    template.add_argument("--project", default=".", help="project folder, for --last")
    for name, help_text in (("check", "validate and print findings without saving"),
                            ("save", "print findings and save a checkup for comparison")):
        cmd = commands.add_parser(name, help=help_text)
        cmd.add_argument("results", help="filled results form")
        cmd.add_argument("--project", default=".", help="project folder (default: current folder)")
        cmd.add_argument("--lang", choices=("ko", "en"), default="en")
        cmd.add_argument("--details", action="store_true", help="include check IDs, passing and inapplicable checks")
    show = commands.add_parser("show", help="list this project's saved checkups")
    show.add_argument("--project", default=".")
    show.add_argument("--lang", choices=("ko", "en"), default="en")
    args = parser.parse_args()
    try:
        catalog = load_catalog()
        return {"template": command_template, "check": command_grade, "save": command_grade, "show": command_show}[args.command](args, catalog)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        print(f"Cannot use this checkup. {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

"""Render a checkup directly in a terminal, with no file writes or display dependencies."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

LEVELS = ("critical", "high", "medium", "low")
KO = {"critical": "치명", "high": "높음", "medium": "보통", "low": "낮음",
      "pass": "통과", "partial": "부분 충족", "gap": "미통과", "unknown": "판단 보류", "na": "해당 없음",
      "where": "위치", "cause": "원인", "fix": "수정", "verify": "검증", "note": "근거", "check": "기준",
      "fixed": "해결", "improved": "부분 개선", "regressed": "다시 발생", "worsened": "악화",
      "unverified": "지난번 문제 중 이번에 확인 못 함", "first_time": "새로 판정"}
EN = {"pass": "Passed", "partial": "Partial", "gap": "Gap", "unknown": "Needs evidence", "na": "Not applicable",
      "where": "Location", "cause": "Cause", "fix": "Fix", "verify": "Test", "note": "Evidence", "check": "Check",
      "fixed": "Fixed", "improved": "Improved", "regressed": "Regressed", "worsened": "Worsened",
      "unverified": "Previously open, still unverified", "first_time": "Newly graded"}


def clean(text: str) -> str:
    # Project names and saved notes may contain terminal control sequences.
    return " ".join("".join(c if c.isprintable() else " " for c in str(text)).split())


def summary(counts: dict, lang: str) -> str:
    ko = lang == "ko"
    total = sum(counts.get(k, 0) for k in ("pass", "partial", "gap"))
    passed = counts.get("pass", 0)
    if total:
        score = (f"판정 {total}개 중 {passed}개 통과" if ko else f"{passed} of {total} passed") + f" ({passed / total:.0%})"
    else:
        score = "판정한 항목 없음" if ko else "No checks graded"
    labels = KO if ko else EN
    extra = [f"{labels[key]} {counts[key]}" for key in ("partial", "gap", "unknown", "na") if counts.get(key)]
    return " · ".join([score, *extra])


def render(record: dict, catalog: dict, lang: str, details: bool = False) -> str:
    ko = lang == "ko"
    labels = KO if ko else EN
    titles = {item["id"]: item["text"] for item in catalog["items"]}
    if ko:
        titles.update(json.loads((Path(__file__).resolve().parents[1] / "data/checks.ko.json").read_text(encoding="utf-8")))
    rows = record["checks"]
    if not rows or any(row["id"] not in titles or row["verdict"] not in ("pass", "partial", "gap", "na", "unknown")
                       for row in rows) or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Expected distinct, graded catalog checks.")
    lines = [f"App Pitfalls  ·  {clean(record['project'])}  ·  {clean(record['saved_at'][:10])}",
             summary(Counter(row["verdict"] for row in rows), lang)]
    diff = record.get("change")
    if diff:
        n, old, new = diff["judged_both"], diff["passed_then"], diff["passed_now"]
        if n:
            lines.append(f"지난번과 공통으로 판정한 {n}개 중 통과 {old} → {new}" if ko else
                         f"Passing on the same {n} checks this time and last time  {old} → {new}")
        else:
            lines.append("두 번 모두 판정한 항목이 없어요." if ko else "No checks graded in both runs.")
        for key in ("regressed", "worsened", "fixed", "improved", "unverified", "first_time"):
            ids = diff.get(key, [])
            if ids:
                lines.append(f"  {labels[key]} {len(ids)}  " + ", ".join(clean(cid) for cid in ids))

    open_rows = [r for r in rows if r["verdict"] in ("partial", "gap")]
    open_rows.sort(key=lambda row: LEVELS.index(row["severity"]) if row.get("severity") in LEVELS else len(LEVELS))
    for n, row in enumerate(open_rows, 1):
        level = row.get("severity") or ""
        severity = labels.get(level, clean(level).title())
        lines.extend(["", f"{n}. [{severity} · {labels[row['verdict']]}] {clean(row['problem'])}"])
        for key in ("where", "cause", "fix", "verify", "note"):
            if row.get(key):
                lines.append(f"   {labels[key]}  {clean(row[key])}")
        if details:
            lines.append(f"   {labels['check']}  {row['id']}  {titles[row['id']]}")
    for verdict in ("unknown", "pass", "na"):
        if verdict != "unknown" and not details:
            continue
        group = [r for r in rows if r["verdict"] == verdict]
        if not group:
            continue
        lines.extend(["", f"{labels[verdict]} ({len(group)})"])
        for row in group:
            title = titles[row["id"]]
            lines.append(f"  - {row['id']}  {title}" if details else f"  - {title}")
            if row.get("where"):
                lines.append("    " + clean(row["where"]))
            if row.get("note"):
                lines.append("    " + clean(row["note"]))
    return "\n".join(lines)

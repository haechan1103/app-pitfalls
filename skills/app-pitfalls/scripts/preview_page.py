"""Render a portable test sheet. Source content and review text stay out of the page."""
from __future__ import annotations

import html
import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
EN = {
    "title": "Before you ship", "test": "Test", "files": "source files", "done": "tried",
    "intro": "Try these scenarios in a test environment. The code hints show where to start looking.",
    "status": "What happened?", "untested": "Untried", "ok": "Worked", "failed": "Reproduced",
    "do": "Try this", "expect": "Expected result", "start": "Start here", "next": "Next test",
    "copy": "Copy review prompt", "copied": "Copied", "manual": "Select and copy the text below.",
    "preview": "Review prompt", "all": "Include all tests", "focus": "Focus on this test",
    "counts": "Catalog matches", "review": "malfunction reviews", "issue": "completed issues",
    "note": "These are topic counts from two samples. They do not predict whether this app has a bug.",
    "own": "of your distinct review texts mention this topic", "info": "Evidence and checks",
    "empty": "No relevant code hints in this selection. Try another folder or a wider change range.",
    "partial": "The scan was limited. Narrow the folder to cover more source files.",
    "local": "Only your selections on this page change. Copy the prompt to take the results with you.",
    "prompt": "Use $app-pitfalls to investigate the selected scenarios in this project. Read the implementation first. Treat the paths and manual observations below as clues. Report confirmed user impact with file and line, the smallest fix and a regression test. Separate unknowns. Leave the code unchanged.",
}
KO = {
    "title": "출시 전 점검", "test": "테스트", "files": "개 소스 파일", "done": "개 확인",
    "intro": "테스트 환경에서 직접 확인하세요. 표시된 코드는 조사할 출발점이며, 결함 여부는 아직 확인되지 않았어요.",
    "status": "직접 해보니 어땠나요?", "untested": "확인 전", "ok": "정상 동작", "failed": "문제 재현",
    "do": "재현 방법", "expect": "기대 결과", "start": "먼저 볼 코드", "next": "다음 테스트",
    "copy": "점검 요청 복사", "copied": "복사했어요", "manual": "아래 내용을 선택해서 복사하세요.",
    "preview": "점검 요청 미리 보기", "all": "모든 테스트 포함", "focus": "이 테스트만 포함",
    "counts": "관련 사례", "review": "오작동 리뷰", "issue": "완료된 이슈",
    "note": "서로 다른 두 표본에서 이 주제가 언급된 횟수예요. 이 앱에서 문제가 생길 확률을 뜻하지 않아요.",
    "own": "건의 내 리뷰에서 관련 표현을 찾았어요", "info": "집계 근거와 점검 항목",
    "empty": "관련 코드를 찾지 못했어요. 다른 소스 폴더를 지정하거나 변경 범위를 넓혀 보세요.",
    "partial": "일부 파일을 건너뛰었어요. 폴더 범위를 좁히면 더 자세히 확인할 수 있어요.",
    "local": "선택한 결과는 이 페이지에서만 유지돼요. 점검 요청을 복사하면 결과도 함께 담겨요.",
    "prompt": "$app-pitfalls로 이 프로젝트의 아래 시나리오를 점검해 줘. 경로와 직접 확인한 결과는 단서로만 보고 실제 구현을 먼저 읽어 줘. 확인한 사용자 영향과 파일·줄 번호, 최소 수정 방향, 회귀 테스트를 알려 줘. 확인할 수 없는 부분은 따로 적고 코드는 그대로 둬.",
}


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def page(result: dict) -> str:
    lang = result["lang"]
    texts = KO if lang == "ko" else EN
    cards = result["cards"]
    n = len(cards)
    scan = result["scan"]
    catalog = result["catalog"]
    heading = "어디서 막힐까요?" if lang == "ko" else "What could go wrong?"
    count = f'{scan["files"]:,}' + ("" if lang == "ko" else " ") + texts["files"]
    project = esc(result["project"])
    badge = (f'{n}가지 시나리오' if lang == "ko" else f'{n} test' + ('s' if n != 1 else ''))
    css = (ASSETS / "preview.css").read_text(encoding="utf-8")
    js = (ASSETS / "preview.js").read_text(encoding="utf-8")
    parts = [f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{project} · App Pitfalls</title><style>{css}</style></head>
<body><header><div class="wrap"><div class="brand"><span class="logo" aria-hidden="true"><i></i><i></i><i></i></span>App Pitfalls</div>
<div class="repo"><span>{project}</span><small>{count}</small></div></div></header>
<main class="wrap"><div class="intro"><div><div class="eyebrow">{texts["title"]} <b> / </b> {badge}</div>
<h1>{heading}</h1><p>{texts["intro"]}</p></div>''']
    if cards:
        parts.append(f'''<div class="progress tools"><span id="counter" aria-live="polite"></span>
<progress max="{n}" value="0" aria-label="{texts['done']}"></progress></div>''')
    parts.append('</div>')
    if scan["limit_reached"] or scan["skipped"]:
        parts.append(f'<p class="warn">{texts["partial"]}</p>')
    if not cards:
        return "".join(parts) + f'<p class="warn">{texts["empty"]}</p></main></body></html>'
    parts.append(f'<div class="layout"><nav aria-label="{texts["test"]}">')
    for i, c in enumerate(cards):
        parts.append(f'''<a href="#case{i}" data-i="{i}"><span class="no">{i+1:02d}</span>
<span>{esc(c["title"])}<small>{esc(c["pattern"])}</small></span><span class="mark" aria-hidden="true">↗</span></a>''')
    parts.append('</nav><div class="right">')
    for i, c in enumerate(cards):
        info = ""
        if c["review_mentions"]:
            k, total = c["review_mentions"], result["feedback"]["distinct_texts"]
            info = f'<span class="pill">{k} / {total} {texts["own"]}</span>'
        choices = "".join(f'<button type="button" data-status="{key}" aria-pressed="{str(key=="untested").lower()}">{texts[key]}</button>'
                          for key in ("untested", "ok", "failed"))
        next_button = f'<button class="next">{texts["next"]} →</button>' if n > 1 else ""
        parts.append(f'''<article id="case{i}" aria-labelledby="title{i}">
<div class="card"><div class="eyebrow small"><span class="tag">{texts["test"]} {i+1:02d}</span>{info}</div>
<h2 id="title{i}" tabindex="-1">{esc(c["title"])}</h2>
<div class="source"><span>{texts["start"]}</span> <code>{esc(c["where"])}</code></div>
<div class="step"><span aria-hidden="true">↳</span><div><h3>{texts["do"]}</h3><p>{esc(c["try"])}</p></div></div>
<div class="step expected"><span aria-hidden="true">✓</span><div><h3>{texts["expect"]}</h3><p>{esc(c["expect"])}</p></div></div>
<details><summary>{texts["info"]}</summary><div class="counts">
<span>{texts["review"]} <b>{c['catalog_reviews']:,} / {catalog['reviews']:,}</b></span>
<span>{texts["issue"]} <b>{c['catalog_issues']:,} / {catalog['issues']:,}</b></span></div>
<p class="fine">{texts["note"]}</p><div class="ids">{''.join(f'<code>{esc(cid)}</code>' for cid in c["checks"])}</div></details></div>
<div class="result tools"><div><h3>{texts["status"]}</h3><div class="group" role="group" aria-label="{texts["status"]}">{choices}</div></div>{next_button}</div>
</article>''')
    safe = json.dumps({"cards": cards, "labels": texts}, ensure_ascii=False).replace("<", "\\u003c")
    parts.append(f'''</div></div>
<footer class="tools"><div><button id="copy">{texts["copy"]} <span aria-hidden="true">⧉</span></button>
<label><input type="checkbox" id="all" checked> {texts["all"]}</label>
<span id="notice" role="status"></span></div>
<details id="preview"><summary>{texts["preview"]}</summary><textarea readonly aria-label="{texts['preview']}"></textarea></details>
<p class="fine">{texts["local"]}</p></footer></main><script type="application/json" id="model">{safe}</script><script>{js}</script></body></html>''')
    return "".join(parts)

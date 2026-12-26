#!/usr/bin/env python3
"""Group recurring phrases locally. Print counts and catalog IDs, never review text.

Input can be one review per line, CSV with a body/text/review column, a JSON
list, or the JSON object from fetch_reviews.py. Use - for JSON on stdin and --json for machine-readable output.
Matches are suggestions for reading, never a diagnosis.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

# Keep the same signal definitions for the published survey and a local export.
# Bounded phrases in English, Korean, Japanese, French, Spanish and Portuguese.
# A review can mention several topics, but each topic counts at most once.
PHRASES = {
    "login-fails": (
        r"\b(?:can['’]?t|cannot|unable to|won['’]?t let me|couldn['’]t) (?:log ?in|sign ?in)|\blogin (?:fail|error|doesn['’]t work)",
        r"로그인.{0,6}(?:안 ?[돼되됨]|오류|불가|실패|못)|로그인할 수 없",
        r"ログイン.{0,5}(?:できな|できま[せし]|失敗|エラー)",
        r"impossible de (?:me |se )?connecter|n['’]arrive (?:pas|plus) à me connecter|connexion impossible",
        r"no (?:puedo|me deja|consigo) (?:iniciar sesi[oó]n|entrar|acceder)|error al iniciar sesi[oó]n",
        r"n[aã]o (?:consigo|deixa) (?:entrar|logar|fazer (?:o )?login)|erro (?:no|de) login",
    ),
    "logged-out": (
        r"\b(?:log(?:s|ged|ging)|sign(?:s|ed|ing)) me out|keeps? (?:logging|signing) out",
        r"(?:자꾸|강제|계속|자동|매번).{0,5}로그아웃|매번 로그인",
        r"勝手にログアウト|毎回ログイン|ログアウトされ",
        r"me déconnecte|déconnecté.{0,10}tout le temps",
        r"(?:cierra|cerró) (?:la |mi )?sesi[oó]n|me desloguea",
        r"desloga|sai da (?:minha )?conta|pede login toda",
    ),
    "wont-open": (
        r"\b(?:won['’]?t|doesn['’]?t|cannot|can['’]?t|will not|does not) (?:even )?(?:open|launch|start)(?: the app| at all| anymore| up)?(?:[.!?,]|$)|app (?:won['’]?t|doesn['’]?t|will not|does not) (?:open|launch)",
        r"(?:어플|앱|실행|접속).{0,7}(?:안 ?열|안 ?켜|안 ?돼|안 ?됨|안 ?되|불가)",
        r"(?:起動|開くことが)できな|開かない|立ち上がらな|起動しな",
        r"(?:ne )?s['’]ouvre (?:pas|plus)|impossible d['’]ouvrir l['’]appli",
        r"(?:la app|aplicaci[oó]n) no (?:se )?abre|no (?:se )?abre la (?:app|aplicaci[oó]n)",
        r"(?:aplicativo|app) n[aã]o abre|n[aã]o (?:consigo abrir|abre) o (?:aplicativo|app)",
    ),
    "crash-freeze": (
        r"\b(?:crash(?:es|ing|ed)?|freez(?:es|ing)|froze|force clos(?:es|ing))\b",
        r"튕[기겨김겼]|멈[추춤춰]|강제 ?종료|먹통|자꾸 꺼",
        r"フリーズ|強制終了|すぐ落ち|固ま[るっり]|クラッシュ|落ちま[すし]",
        r"\bplant(?:e|age|ait)\b|se (?:fige|ferme tout[e]? seul)",
        r"se (?:cierra sol[ao]|congela|queda (?:colgad|congelad))|crashea",
        r"\btrav(?:a|ando|ou|amentos?)\b|fecha sozinh[oa]",
    ),
    "broke-after-update": (
        r"(?:since|after|ever since) (?:the |this |your )?(?:new |latest |last |recent )?(?:updat|version)|after i updated",
        r"(?:업데이트|업뎃|업뎃트|업뎃한) ?(?:이?후|하고|하니|했더니|부터|되[고니]|한 ?뒤)",
        r"(?:アップデート|アプデ|更新)(?:後|して|したら|から|以降)",
        r"(?:depuis|après) (?:cette |la |votre )?(?:dernière |nouvelle )?(?:mise à jour|maj|version)",
        r"(?:desde|después de|tras) (?:la |que )?(?:[uú]ltima |nueva )?(?:actualiza|versi[oó]n)",
        r"(?:depois|desde|ap[oó]s) (?:da? |a |que )?(?:[uú]ltima |nova )?(?:atualiza|atualizou|vers[aã]o)",
    ),
    "notifications": (
        r"\b(?:notifications?|push alerts?|badges?)\b", r"알림|푸시|푸쉬", r"通知|バッジ",
        r"\bnotifications?\b", r"notificaci[oó]n", r"notificaç(?:ão|ões)",
    ),
    "paid-not-delivered": (
        r"\b(?:charged|paid|billed).{0,45}(?:twice|still (?:no |can['’]?t|locked)|never (?:got|received)|didn['’]?t (?:get|receive)|not received|no access)",
        r"이중 ?결제|중복 ?결제|돈만 (?:나[가감갔]|빠)|결제.{0,16}(?:안 들어|없[어요음]|안 돼|못 받)",
        r"二重(?:課金|請求)|課金.{0,10}反映され|支払ったのに",
        r"(?:débité|facturé|prélevé).{0,15}deux fois|payé.{0,20}rien reçu",
        r"(?:cobraron|cobr[oó]).{0,12}dos veces|pagu[eé].{0,20}no (?:recib|me lleg)",
        r"(?:cobrou|cobrado).{0,12}duas vezes|paguei.{0,20}n[aã]o receb",
    ),
    "verification-code": (
        r"verification code|one[- ]time (?:code|password)|\botp\b|(?:text|sms) code",
        r"인증 ?(?:번호|문자|코드)", r"認証(?:番号|コード)|確認コード",
        r"code (?:de vérification|de validation|par sms)", r"c[oó]digo (?:de verificaci[oó]n|por sms)",
        r"c[oó]digo (?:de verificaç[aã]o|de confirmaç[aã]o|por sms)",
    ),
    "sync-fails": (
        r"\bout of sync|(?:doesn['’]?t|won['’]?t|not|stopped|isn['’]?t) sync|sync (?:fail|error)",
        r"동기화.{0,6}(?:안|오류|실패|문제)", r"同期(?:が|でき|され|しな|エラー)",
        r"ne se synchronise|synchronisation (?:impossible|échouée)",
        r"no (?:se )?sincroniza|error de sincronizaci[oó]n", r"n[aã]o sincroniza|erro de sincronizaç[aã]o",
    ),
    "data-lost": (
        r"(?:lost|deleted|wiped|erased).{0,16}\b(?:data|progress|history|saves?|drafts?|notes?|photos?)\b|(?:progress|drafts?|history|photos?) (?:disappeared|gone)",
        r"(?:기록|데이터|사진|저장|작성).{0,10}(?:날아|사라|삭제|없어졌)",
        r"(?:データ|履歴|写真|記録).{0,5}(?:消え|失わ)",
        r"(?:perdu|effacé).{0,18}(?:données|progression|historique)",
        r"(?:perd[ií]|borr[oó]).{0,18}(?:datos|progreso|historial)",
        r"(?:perdi|apagou).{0,18}(?:dados|progresso|histórico)",
    ),
    "slow-heavy": (
        r"battery drain|drain(?:s|ing)? (?:my |the )?battery|overheat|\b(?:so|very|extremely|incredibly) slow\b|\blaggy\b",
        r"배터리.{0,8}(?:소모|닳|광탈)|발열|너무 ?느[리림려]",
        r"バッテリー.{0,8}(?:消耗|減り)|重すぎ|遅すぎ|発熱",
        r"très lent|trop lent|vide la batterie|surchauff",
        r"(?:muy|demasiado) lent[oa]|consume (?:mucha |la )?bater[ií]a|se calienta",
        r"muito lent[oa]|consome (?:muita )?bateria|esquenta muito",
    ),
    "empty-loading-states": (
        r"stuck (?:on|at|in) (?:the |a )?(?:loading|splash|spinner)|(?:endless|infinite) loading|load(?:s|ing) forever",
        r"무한 ?로딩|로딩만|계속 로딩", r"読み込み中のまま|無限ロード|ずっと読み込み|ローディングのまま",
        r"chargement (?:sans fin|infini)|bloqué.{0,10}chargement",
        r"se queda cargando|carga infinita", r"fica (?:s[oó] )?carregando|carregamento infinito",
    ),
}
RULES = {pid: re.compile("|".join(f"(?:{part})" for part in parts)) for pid, parts in PHRASES.items()}


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text[:8000]).casefold().split())


def matches(text: str) -> list[str]:
    normalized = normalize(text)
    return [pid for pid, rule in RULES.items() if rule.search(normalized)]


def read_reviews(path: str) -> list[str]:
    if path == "-":
        raw = sys.stdin.read(16_000_001)
    else:
        with Path(path).open("rb") as source:
            raw = source.read(16_000_001)
    if len(raw) > 16_000_000:
        raise ValueError("Split the export into smaller files.")
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8-sig")
    if path == "-" or path.lower().endswith(".json"):
        data = json.loads(raw)
        rows = data.get("reviews") if isinstance(data, dict) else data
        if not isinstance(rows, list):
            raise ValueError("Expected a list of reviews or an object with a reviews list.")
    elif path.lower().endswith(".csv"):
        rows = list(csv.DictReader(io.StringIO(raw)))
    else:
        rows = [line for line in raw.splitlines() if line.strip() and not line.startswith(("#", "---"))]
    result = []
    for row in rows:
        if isinstance(row, str):
            text = re.sub(r"^\[[a-z]{2} \d{4}-\d{2}-\d{2} ★\d v[^\]]+\]\s*", "", row)
        elif isinstance(row, dict):
            body = next((row.get(k) for k in ("body", "text", "review", "content") if isinstance(row.get(k), str)), None)
            if body is None:
                raise ValueError("Expected a body, text, review or content field.")
            text = str(row.get("title") or "") + " " + body
        else:
            raise ValueError("Expected review strings or objects.")
        if text.strip():
            result.append(text)
    if not result:
        raise ValueError("No review text found.")
    return result


def summarize(reviews: list[str]) -> dict:
    unique = dict.fromkeys(normalize(text) for text in reviews)
    hits = Counter()
    matched = 0
    for text in unique:
        ids = matches(text)
        hits.update(ids)
        matched += bool(ids)
    return {"rows": len(reviews), "distinct_texts": len(unique), "with_mentions": matched,
            "mentions": dict(hits.most_common()), "unit": "distinct texts with a phrase, multiple topics possible"}


TOPICS = {
    "login-fails": ("Sign-in failures", "로그인 실패"),
    "logged-out": ("Unexpected sign-outs", "강제 로그아웃"),
    "wont-open": ("Launch failures", "실행 불가"),
    "crash-freeze": ("Crashes or freezes", "강제 종료·멈춤"),
    "broke-after-update": ("After an update", "업데이트 이후"),
    "notifications": ("Notifications", "알림"),
    "paid-not-delivered": ("Payment or delivery problems", "중복 결제·결제 후 미지급"),
    "verification-code": ("Verification codes", "인증 번호"),
    "sync-fails": ("Sync problems", "동기화 실패"),
    "data-lost": ("Lost data", "데이터 손실"),
    "slow-heavy": ("Performance or battery", "성능·배터리"),
    "empty-loading-states": ("Stuck loading", "무한 로딩"),
}


def topic(pid: str, lang: str) -> str:
    return TOPICS[pid][1 if lang == "ko" else 0]


def render_text(result: dict, lang: str) -> str:
    n, matched = result["distinct_texts"], result["with_mentions"]
    if lang == "ko":
        lines = [f"중복을 뺀 리뷰 {n}건 중 {matched}건에서 관련 표현을 찾았어요.",
                 "한 리뷰가 여러 주제에 포함될 수 있어요. 실제 오류 여부는 따로 확인하세요."]
    else:
        lines = [f"Matched phrases in {matched} of {n} distinct review texts.",
                 "Topics can overlap. Read the feedback in context before diagnosing a problem."]
    for i, (pid, count) in enumerate(result["mentions"].items(), 1):
        lines.append(f"{i}. {topic(pid, lang)}  {count}" + ("건" if lang == "ko" else ""))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", help="TXT, JSON, CSV or - for JSON on stdin")
    parser.add_argument("--lang", choices=("ko", "en"), default="en")
    parser.add_argument("--json", action="store_true", help="output counts with catalog IDs")
    args = parser.parse_args()
    try:
        result = summarize(read_reviews(args.file))
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Cannot read reviews. {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render_text(result, args.lang))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

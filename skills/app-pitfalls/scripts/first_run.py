#!/usr/bin/env python3
"""Pick a few manual tests from local source hints. No network or code execution.

    python3 first_run.py --demo
    python3 first_run.py --project . --lang ko
    python3 first_run.py --project . --changed --base main --json
    python3 first_run.py --project . --reviews feedback.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

from review_signals import read_reviews, summarize, topic
from inline_report import clean

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "evals/checkup-finds-planted-gaps/files/dailybite"
MAX_FILES, MAX_BYTES, MAX_FILE = 2500, 48 * 1024 * 1024, 512 * 1024
SOURCE = set("js jsx ts tsx mjs cjs vue svelte astro html swift m mm h kt kts java xml dart go py rb php rs cs ex exs scala clj elm fs lua".split())
SKIP = set("""node_modules bower_components vendor vendors pods carthage plugins-local build dist out target coverage
generated deriveddata packages-cache bin obj tmp temp private credentials secrets migrations __pycache__ venv env
tests test e2e __tests__ __mocks__ fixtures samples examples docs evals snapshots mocks storybook""".split())
EXCLUDE = re.compile(r"(^|[.\-_])(spec|test|tests|mock|generated|bundle|min|secret[s]?|credentials?|env|keys?|fixture|pb|g)([.\-_]|$)|\.d\.ts$|firebaseoptions|googleservice-info", re.I)
# A match is a starting location for inspection. Order breaks ties by impact.
# Strong signals identify a workflow. Generic UI or network work comes last.
CUES = {
    "paid-not-delivered": r"mark[-_]?paid|payment[_-]?(?:intent|sheet|session|succeeded)|checkout\.sessions|confirm[_-]?payment|payForOrder|acceptPayment|purchasePackage|requestPurchase|checkoutSession|purchaseToken|finishTransaction|verifyReceipt|verifyPurchase|transaction\.finish|tossPayments",
    "account-switch": r"(?:switch|change|select|setActive)[_\-]?(?:account|profile|workspace|organization|tenant)|accountSwitcher|activeWorkspaceId|activeAccountId",
    "notifications": r"push[_-]?(?:token|registration|subscription)|register(?:ForRemoteNotifications|Push)|get(?:Expo|Device)?PushToken|firebaseMessaging|messaging\(\)\.getToken|didRegisterForRemoteNotifications|onNewToken|pushManager\.subscribe|MessagingService|webpush\.send|requestNotificationPermission",
    "forced-update-loop": r"(?:min(?:imum)?|check|require[d]?)[_\-]?(?:app[_\-]?)?version(?:Gate|Code|Name)?\b|versionGate|force[d]?Update|updateRequired|nativeApplicationVersion|minimumSupportedBuild",
    "draft-recovery": r"(?:save|load|restore|remove|update|write|delete|persist|get|set)[_-]?draft|auto[_-]?save|draft(?:Store|Text|Content|Cache)|save[_-]?as[_-]?draft",
    "logged-out": r"refresh[_-]?(?:token|session|access)|token[_-]?refresh|rotateSession|renewToken|authStateChanges|onAuthStateChanged|silentSignIn",
    "login-loop": r"signIn\.social|/sign-in/social|signInWithOAuth|auth(?:orization)?Callback|oAuthCallback|handleRedirectCallback|signInWithRedirect|authorizeWithProvider|signInWith(?:Google|Apple)|SocialLogin|ASWebAuthenticationSession",
    "login-fails": r"\b(?:sign[_-]?in|log[_-]?in|authenticate)(?:with(?:email|credentials|password)\w*|Async|User)?\s*\(|/auth/(?:login|sign-in)\b(?!/social)|signInWithPassword|onLoginSubmit|passwordSignIn",
    "verification-code": r"one[-_]?time[-_]?(?:code|password)|verification[_-]?code|verify[_-]?(?:otp|sms|code)|request[_-]?otp|otpInput|smsRetriever",
    "time-zone": r"\b(?:zonedDateTime|rrule|recurrenceRule|isAllDay|allDay|scheduleNotification|scheduledAt|appointmentTime|eventStart|eventEnd)\b|scheduleReminder|calendar\.date\(",
    "search-results": r"search[_-]?(?:query|results?|bar|field|term|text|controller|params\.get\(['\x22]q['\x22]\))|(?:on|handle|perform|debounce[d]?|execute|fetch|run|submit|get|set)[_-]?search|UISearchController|type=['\x22]search|/search\?",
    "permission-denied": r"(?:request|check|askFor)(?:\w{0,20})permission|requestAuthorization|permissionsAndroid|shouldShowRequestPermissionRationale|permission\.(?:camera|photos|location)|getUserMedia|permissions\.query",
    "upload-download": r"upload(?:file|task|image|photo|bytes|attachment|part|session)|multipart(?:file|body|form|upload)|\.upload\s*\(|fileUploader|presignedUrl|imagePicker|type=['\x22]file|didFinishPicking",
    "links-navigation": r"linking\.(?:getInitialURL|addEventListener)|deep[_-]?link|universalLink|onOpenURL|applicationLink|appLinks\.get|continueUserActivity|handleIncomingURL|intent\.data|ACTION_VIEW",
    "sync-fails": r"(?:syncQueue|syncChanges|pendingWrites|pendingChanges|offlineQueue|syncWorker|syncManager|syncEngine|pushChanges|replicate\.to|startSync|syncAdapter|conflictResolver)",
    "duplicate-actions": r"onSubmit\b|handleSubmit|submitForm|create(?:Order|Booking|Reservation|Post|Ticket|Payment)|idempotency[-_]?key|submitButton|@submit",
    "scroll-state-lost": r"infiniteScroll|onEndReached|useInfiniteQuery|loadMore\s*\(|fetchNextPage|pagingSource|nextCursor|nextPageToken",
    "media-playback": r"AVPlayer|audioSession|audioFocus|MediaPlayer|ExoPlayer|onPlaybackStatusUpdate|audioPlayer|videoPlayer|<audio\b|<video\b|useAudioPlayer",
    "device-connection": r"BluetoothGatt|CBCentralManager|BluetoothManager|bleManager|connectToDevice|startScanForDevices|onConnectionStateChange|requestDevice\(",
    "core-task-blocked": r"navigation\.(?:navigate|replace|push|reset)\s*\(|\b(?:router|navController)\.(?:push|replace|navigate)\s*\(|NavigationStack\s*[{(]|NavigationLink\s*[(]|Navigator\.(?:push|pushNamed)\s*\(|create(?:Native)?StackNavigator",
    "rewards-coupons": r"(?:apply|redeem|validate|use|check)[_-]?(?:coupon|voucher|promo)|couponCode|discountCode|redeemPoints",
    "wont-open": r"loadRemoteConfig|fetchRemoteConfig|hideAsync\(|preventAutoHideAsync|splashScreen|startupConfig|bootstrapApp|initializeApp\(|didFinishLaunchingWithOptions",
    "server-network": r"\bfetch\s*\(|axios\.(?:get|post|put|request)|URLSession\.|http\.(?:get|post)|requests\.(?:get|post)|\bfetchJson\b|okHttpClient|retrofit\.Builder|httpClient\.(?:get|post|send)",
    "layout-input": r"<(?:input|textarea|form|TextInput)\b|\b(?:TextField|EditText|OutlinedTextField|TextFormField|UITextField|TextEditor)\s*\(|KeyboardAvoidingView",
    "i18n-rtl-ime": r"isComposing|composition(?:start|end)|onKeyDown|onSubmitEditing|markedTextRange|onEditorAction",
    "accessibility": r"\b(?:accessibilityLabel|aria-label|aria-labelledby|accessibilityIdentifier|IconButton|contentDescription|accessibilityHint)\b|<button\b",
}
ANCHORS = {
    "login-loop": re.compile(r"signIn\.social|signInWith|Callback|Session\(", re.I),
    "paid-not-delivered": re.compile(r"mark[-_]?paid|payment[_-]?intent|paymentSheet|confirm[_-]?payment|verifyReceipt|verifyPurchase|transaction\.finish", re.I),
    "notifications": re.compile(r"push[_-]?token|registerForRemoteNotifications|onNewToken|pushManager\.subscribe", re.I),
    "forced-update-loop": re.compile(r"min(?:imum)?[_-]?(?:app[_-]?)?version|minimumSupportedBuild|nativeApplicationVersion", re.I),
    "logged-out": re.compile(r"await .*(?:refresh[_-]?token|refreshSession)|rotateSession", re.I),
}
# Prefer decision points to SDK setup and endpoint constants.
DECISIONS = {
    "paid-not-delivered": re.compile(r"mark[-_]?paid|transaction\.finish|verifyPurchase\s*\(", re.I),
    "forced-update-loop": re.compile(r"(?:current(?:Version)?|installedVersion)\s*(?:<=?|>=?)\s*min(?:imum)?(?:Version)?\b|(?:compareVersions?|semver\.lt)\s*\(", re.I),
}
COMPILED = {pid: re.compile(pattern, re.I) for pid, pattern in CUES.items()}
IMPORT = re.compile(r"^\s*(?://|#|/\*|\*|<!--|import\b|from\s+\S+\s+import|using\s|export\s+\{)")
RUNTIME = re.compile(r"\b(?:await|return|throw|if|func|function|def|async|fun)\b|\(|=>|<\w", re.I)


def safe_path(path: Path) -> bool:
    return (not path.is_absolute() and '..' not in path.parts
            and not any(p.startswith('.') or p.lower() in SKIP for p in path.parts)
            and path.suffix.lower()[1:] in SOURCE and not EXCLUDE.search(path.name)
            and all(c.isprintable() for c in path.as_posix()))


def git_paths(project: Path, base: str) -> list[Path]:
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9./_~-]{0,180}", base):
        raise ValueError("Use a commit ID, branch or tag for --base.")
    def names(*args):
        command = ["git", "--no-pager", "--no-optional-locks", "-c", "core.fsmonitor=false",
                   "-C", str(project), *args, "--", "."]
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15)
        if result.returncode:
            raise ValueError("Cannot list changes. Check that the project is in Git and the base exists.")
        return {Path(os.fsdecode(name)) for name in result.stdout.split(b"\0") if name}
    changed = names("diff", "--no-ext-diff", "--no-textconv", "--relative", "--name-only",
                    "--diff-filter=ACMRT", "--no-renames", "-z", base)
    paths = changed | names("ls-files", "--others", "--exclude-standard", "-z")
    return sorted(p for p in paths if safe_path(p))


def walk(project: Path):
    for folder, dirs, files in os.walk(project):
        dirs[:] = sorted(name for name in dirs if not name.startswith(".") and name.lower() not in SKIP
                         and not (Path(folder) / name).is_symlink())
        for filename in sorted(files):
            relative = (Path(folder) / filename).relative_to(project)
            if safe_path(relative):
                yield relative


def scan(project: Path, base: str | None) -> tuple[dict, dict]:
    """Never import, build, or execute the target. Emit paths and line numbers only."""
    hits = {}
    info = {"files": 0, "skipped": 0, "limit_reached": False, "mode": "changed" if base else "project"}
    total = 0
    for relative in (git_paths(project, base) if base else walk(project)):
        path = project / relative
        try:
            meta = path.lstat()
            if not stat.S_ISREG(meta.st_mode) or meta.st_size > MAX_FILE or path.resolve() != path:
                info["skipped"] += 1
                continue
            if info["files"] >= MAX_FILES or total + meta.st_size > MAX_BYTES:
                info["limit_reached"] = True
                break
            raw = path.read_bytes()
            if b"\x00" in raw:
                info["skipped"] += 1
                continue
            total += len(raw)
            info["files"] += 1
            source = raw.decode("utf-8", errors="replace")
        except (OSError, RuntimeError):
            info["skipped"] += 1
            continue
        # Keep source line numbers when discarding full-line comments and imports.
        lines = source.splitlines()
        candidates = []
        in_comment = None
        for n, line in enumerate(lines, 1):
            text = line.strip()
            if in_comment:
                if in_comment in text:
                    in_comment = None
                continue
            end = "*/" if text.startswith("/*") else "-->" if text.startswith("<!--") else None
            if end and end not in text:
                in_comment = end
            if not text or len(text) > 1600 or IMPORT.match(text):
                continue
            candidates.append((n, text))
        for pid, rule in COMPILED.items():
            best = 10 if pid in DECISIONS else 6 if pid in ANCHORS else 3
            if hits.get(pid, (0,))[0] == best:
                continue
            for n, line in candidates:
                decision = pid in DECISIONS and DECISIONS[pid].search(line)
                if not decision and not rule.search(line):
                    continue
                rank = 1 + int(bool(RUNTIME.search(line))) + int(bool(rule.search(path.stem)))
                if decision:
                    rank += 7
                elif pid in ANCHORS and ANCHORS[pid].search(line):
                    rank += 3
                if rank > hits.get(pid, (0,))[0]:
                    hits[pid] = (rank, f"{relative.as_posix()}:{n}")
                if rank == best:
                    break
    return hits, info


def select(project: Path, lang: str, limit: int, base: str | None = None, feedback: dict | None = None) -> dict:
    stats = json.loads((ROOT / "data/stats.json").read_text(encoding="utf-8"))
    scenarios = json.loads((ROOT / "data/scenarios.json").read_text(encoding="utf-8"))
    evidence = {p["id"]: p for p in stats["patterns"]}
    hits, info = scan(project, base)
    mentions = feedback["mentions"] if feedback else {}
    # App-specific phrases lead. Review volume alone never establishes severity.
    ordered = sorted((pid for pid in CUES if pid in hits),
                     key=lambda pid: (-mentions.get(pid, 0), list(CUES).index(pid)))
    cards = []
    for pid in ordered[:limit]:
        row, test = evidence[pid], scenarios[pid]
        cards.append({"pattern": pid, "where": hits[pid][1], **test[lang], "checks": test["checks"],
                      "review_mentions": mentions.get(pid, 0), "catalog_reviews": row["count"],
                      "catalog_issues": row["issue_count"]})
    return {"project": clean(project.name), "lang": lang, "kind": "test_suggestions", "scan": info,
            "catalog": {"reviews": stats["reviews"]["total"], "issues": stats["issues"]["total"]},
            "feedback": feedback, "cards": cards, "other_matches": ordered[limit:],
            "unmapped_mentions": {k: v for k, v in mentions.items() if k not in hits}}


def render_text(result: dict) -> str:
    ko = result["lang"] == "ko"
    info = result["scan"]
    count = len(result["cards"])
    scope = (("변경 파일" if ko else "changed files") if info["mode"] == "changed"
             else ("소스 파일" if ko else "source files"))
    lines = [f"App Pitfalls  ·  {result['project']}  ·  " +
             (f"{scope} {info['files']}개" if ko else f"{info['files']} {scope}")]
    if count:
        lines.append(f"먼저 해 볼 테스트 {count}개입니다. 아직 실행하거나 판정하지 않았어요." if ko else
                     f"Try these {count} tests first. None have been run or graded." if count > 1 else
                     "Try this test first. It has not been run or graded.")
    if info["limit_reached"] or info["skipped"]:
        lines.append((f"건너뛴 파일 {info['skipped']}개. 검사 범위를 좁혀 다시 실행하세요." if ko else
                      f"Partial scan. Skipped {info['skipped']} files. Try a smaller source folder."))
    if result["feedback"]:
        n = result["feedback"]["distinct_texts"]
        lines.append(f"중복을 뺀 리뷰 {n}개에서 관련 표현을 찾았어요. 한 리뷰가 여러 주제를 언급할 수 있어요." if ko else
                     f"Checked {n} distinct review texts for phrases. One review can mention several topics.")
    for i, card in enumerate(result["cards"], 1):
        mention = card["review_mentions"]
        lines.extend(["", f"{i}. {card['title']}", "   " + card["where"]])
        if mention:
            lines.append(f"   내 리뷰에서 {mention}건 언급" if ko else f"   Mentioned in {mention} of your review texts")
        lines.extend(["   " + ("재현  " if ko else "Try       ") + card["try"],
                      "   " + ("정상  " if ko else "Expected  ") + card["expect"]])
    if not result["cards"]:
        lines.append("연결할 코드 단서가 없어요. 소스 경로나 변경 범위를 확인하세요. 통과로 집계하지 않습니다." if ko else
                     "No matching code hints. Check the source folder or change range. No checks were graded.")
    if result["unmapped_mentions"]:
        lines.append(("\n코드 단서를 찾지 못한 리뷰 주제  " if ko else "\nReview topics without a code hint  ") +
                     ", ".join(f"{topic(key, result['lang'])} ({value})" for key, value in result["unmapped_mentions"].items()))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--project", type=Path, help="project root, default current directory")
    mode.add_argument("--demo", action="store_true", help="use the bundled fictional checkout app")
    parser.add_argument("--lang", choices=("ko", "en"), default="en")
    parser.add_argument("--changed", action="store_true", help="focus on tracked changes since HEAD and new unignored files")
    parser.add_argument("--base", help="compare the working tree against this Git branch, commit or tag")
    parser.add_argument("--reviews", help="TXT, JSON, CSV, or - for JSON on stdin. Prioritize matching topics.")
    parser.add_argument("--limit", type=int, default=3, help=f"maximum suggestions, 1–{len(CUES)}")
    parser.add_argument("--json", action="store_true", help="structured output including suggested check IDs")
    parser.add_argument("--html", type=Path, help="create an offline test sheet at a new .html path")
    args = parser.parse_args()
    project = (DEMO if args.demo else args.project or Path.cwd()).resolve()
    if not project.is_dir() or not 1 <= args.limit <= len(CUES):
        parser.error(f"Choose an existing project directory and a limit from 1 to {len(CUES)}.")
    if args.demo and (args.changed or args.base):
        parser.error("Use a Git project for changed files.")
    try:
        review_data = summarize(read_reviews(args.reviews)) if args.reviews else None
        result = select(project, args.lang, args.limit, args.base or ("HEAD" if args.changed else None), review_data)
        if args.demo:
            result["project"] = "DailyBite (가상 앱)" if args.lang == "ko" else "DailyBite (fictional app)"
        if args.html:
            from preview_page import page
            if args.html.suffix.lower() != ".html":
                raise ValueError("Choose a new .html file.")
            document = page(result)
            with args.html.open("x", encoding="utf-8") as out:
                out.write(document)
            print(f"HTML  {args.html}", file=sys.stderr)
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render_text(result))
    except (OSError, RuntimeError, ValueError, csv.Error, subprocess.TimeoutExpired) as error:
        print(f"Cannot prepare tests. {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

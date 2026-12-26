"""Offline smoke and regression tests for the distributed skill."""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SK = ROOT / "skills" / "app-pitfalls"
TOOLS = SK / "scripts"
sys.path.insert(0, str(TOOLS))

import first_run
import fetch_reviews
import review_signals
import scorecard
import report
import measure_latency


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def cli(tool, *args, success=True, cwd=None, stdin=None):
    result = subprocess.run([sys.executable, "-B", str(TOOLS / f"{tool}.py"), *map(str, args)],
                            input=stdin, encoding="utf-8", capture_output=True, cwd=cwd, timeout=15)
    if result.returncode != (0 if success else 2):
        raise AssertionError(f"{tool} exited {result.returncode}: {result.stderr[:400]}")
    return result.stdout if success else result.stderr


class Catalog(unittest.TestCase):
    def test_all_ids_present_and_stable(self):
        checks = read(SK / "data/checks.json")
        korean = read(SK / "data/checks.ko.json")
        stats = read(SK / "data/stats.json")
        history = read(SK / "data/history.json")[-1]
        index = {c["id"]: c for c in checks["items"]}
        self.assertEqual(len(index), len(checks["items"]))
        self.assertEqual(len(index), checks["checks"])
        self.assertEqual(set(index), set(korean))
        self.assertTrue(all(re.search("[가-힣]", s) for s in korean.values()))
        self.assertEqual(stats["catalog"]["checks"], len(index))
        self.assertEqual(history["checks"], len(index))
        self.assertEqual(history["patterns"], len(checks["patterns_list"]))
        self.assertEqual(sum(row["checks"] for row in checks["patterns_list"]), len(index))
        self.assertEqual(sum(c["minor"] for c in index.values()), checks["minor"])
        self.assertEqual(history["bug_reports"], stats["issues"]["total"])
        self.assertEqual(history["reviews"], stats["reviews"]["total"])
        self.assertEqual(history["screened"], stats["screen"]["total"])
        actual = {}
        for path in (SK / "references").glob("*.md"):
            for key, text in re.findall(r"^- `([a-z-0-9]+\.\d+)` (.+)$", path.read_text(encoding="utf-8"), re.M):
                self.assertNotIn(key, actual)
                actual[key] = text.removeprefix("(minor) ")
        self.assertEqual(actual, {k: c["text"] for k, c in index.items()})

    def test_topics_and_denominators(self):
        stats = read(SK / "data/stats.json")
        wide, reviews, issues = stats["screen"], stats["reviews"], stats["issues"]
        self.assertEqual(sum(wide["ratings"].values()), wide["total"])
        self.assertTrue(0 < reviews["total"] <= wide["total"])
        self.assertTrue(0 < issues["with_merged_pr"] <= issues["total"])
        self.assertEqual(len(set(issues["projects"])), issues["apps"])
        self.assertEqual(set(review_signals.RULES), {t["id"] for t in wide["topics"]})
        self.assertTrue(0 < wide["with_mentions"] <= wide["total"])
        for topic in wide["topics"]:
            self.assertTrue(topic["apps"] <= topic["count"] <= wide["with_mentions"])
        for row in stats["patterns"]:
            self.assertEqual(round(row["count"] / reviews["total"], 3), row["share"])
            self.assertEqual(round(row["issue_count"] / issues["total"], 3), row["issue_share"])
            self.assertLessEqual(row["issue_merged_prs"], row["issue_count"])

    def test_references_and_scenarios(self):
        catalog = scorecard.load_catalog()
        known = {c["id"] for c in catalog["items"]}
        topics = {p["id"] for p in catalog["patterns_list"]}
        scenarios = read(SK / "data/scenarios.json")
        self.assertEqual(set(first_run.CUES), set(scenarios))
        self.assertTrue(set(scenarios) | set(review_signals.RULES) <= topics)
        for item in scenarios.values():
            self.assertTrue(set(item["checks"]) <= known)
            for lang in ("en", "ko"):
                self.assertEqual(set(item[lang]), {"title", "try", "expect"})
                self.assertTrue(all(item[lang].values()))
        for path in [*ROOT.glob("*.md"), SK / "SKILL.md", *(SK / "references").glob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if link.startswith(("https://", "http://")):
                    continue
                file, _, anchor = link.partition("#")
                target = path.parent / file if file else path
                self.assertTrue(target.is_file() or (target.is_dir() and (target / "SKILL.md").is_file()), (path.name, link))
                if re.fullmatch(r"L[0-9]+", anchor):
                    self.assertTrue(target.read_text(encoding="utf-8").splitlines()[int(anchor[1:])-1].strip())
                elif anchor:
                    headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
                    self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings], link)


class Workspace(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name).resolve()
        self.app = self.tmp / "small project"
        self.app.mkdir()

    def source(self, path, text):
        target = self.app / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target


class Suggestions(Workspace):
    def test_demo_has_real_anchors_but_no_verdict(self):
        data = json.loads(cli("first_run", "--demo", "--json", "--lang", "ko", cwd=self.tmp))
        self.assertEqual(data["kind"], "test_suggestions")
        self.assertEqual([c["pattern"] for c in data["cards"]],
                         ["paid-not-delivered", "notifications", "forced-update-loop"])
        self.assertIn("core-task-blocked", data["other_matches"])
        for card in data["cards"]:
            path, n = card["where"].rsplit(":", 1)
            lines = (first_run.DEMO / path).read_text(encoding="utf-8").splitlines()
            self.assertTrue(lines[int(n) - 1].strip())
            self.assertNotIn("verdict", card)
            self.assertRegex(card["try"], "[가-힣]")
        self.assertFalse(list(self.tmp.iterdir())[1:])

    def test_plain_demo_points_at_decisions_without_internal_ids(self):
        result = cli("first_run", "--demo", "--lang", "ko", cwd=self.tmp)
        self.assertIn("가상 앱", result)
        self.assertIn("src/checkout/pay.ts:16", result)
        self.assertIn("src/update/versionGate.ts:10", result)
        self.assertEqual(result.count("재현  "), 3)
        self.assertEqual(result.count("정상  "), 3)
        self.assertNotIn("forced-update-loop.", result)
        self.assertNotIn("html", result.lower())
        self.assertEqual(list(self.tmp.iterdir()), [self.app])

    def test_sample_copies_only_into_an_unoccupied_location(self):
        for fixture in ("reviews-to-code", "checkup-finds-planted-gaps"):
            script = SK / "evals" / fixture / "place-files.sh"
            target = self.tmp / fixture
            target.mkdir()
            subprocess.run(["bash", script], cwd=target, check=True)
            sentinel = target / "dailybite/App.tsx"
            sentinel.write_text("existing change", encoding="utf-8")
            result = subprocess.run(["bash", script], cwd=target, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "existing change")

    def test_false_hints_and_unsafe_files_stay_out(self):
        self.source("src/view.ts", """// registerPush()
/*
const intent = confirmPayment()
*/
import { checkVersionGate } from './version'
const draftId = '123'
const fmt = {timeZone: 'UTC'}
""")
        self.source("private/internals.swift", "refreshToken()")
        self.source("src/secrets.ts", "logIn()")
        self.source("node_modules/lib.ts", "confirmPayment()")
        self.source("views/Login.test.tsx", "login()")
        self.source(".config/key.js", "requestPermission()")
        self.source("image.py", "\x00uploadFile()")
        self.source("huge.ts", "markPaid()" + " " * first_run.MAX_FILE)
        outside = self.tmp / "elsewhere.ts"
        outside.write_text("confirmPayment()", encoding="utf-8")
        (self.app / "hidden.ts").symlink_to(outside)
        content = cli("first_run", "--project", self.app, "--json")
        result = json.loads(content)
        self.assertEqual(result["cards"], [])
        self.assertEqual(result["scan"]["files"], 1)
        self.assertNotIn("123", content)
        self.assertFalse((self.app / ".app-pitfalls").exists())

    def test_sources_across_stacks(self):
        self.source("web/start.vue", "<form @submit='save'>")
        self.source("ios/Assets.swift", "let picker = ImagePicker()")
        self.source("android/Reminder.kt", "val start = ZonedDateTime.now()")
        self.source("mobile/UI.dart", "await requestCameraPermission()")
        self.source("api/work.py", "def save_draft(payload): pass")
        self.source("src/jobs.ts", "await authClient.signIn.social({})")
        data = first_run.select(self.app, "en", 12)
        ids = {card["pattern"] for card in data["cards"]}
        self.assertTrue({"duplicate-actions", "upload-download", "time-zone", "permission-denied",
                         "draft-recovery", "login-loop"} <= ids)
        self.assertNotIn("login-fails", ids)

    def test_changed_tracks_staged_unstaged_and_untracked(self):
        def git(*args):
            subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                            "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                           cwd=self.app, check=True, capture_output=True)
        git("init", "-q")
        self.source("unchanged.ts", "confirmPayment()")
        self.source("old.py", "pass")
        self.source(".gitignore", "skip.py")
        git("add", ".")
        git("commit", "-m", "baseline")
        self.source("old.py", "refresh_token()")
        self.source("new.js", "saveDraft()")
        git("add", "new.js")
        self.source("extra.jsx", "<TextInput />")
        self.source("skip.py", "logIn()")
        data = json.loads(cli("first_run", "--project", self.app, "--changed", "--json"))
        self.assertEqual({c["pattern"] for c in data["cards"]}, {"draft-recovery", "logged-out", "layout-input"})
        cli("first_run", "--project", self.app, "--base=--help", success=False)

    def test_html_is_local_and_never_overwrites_source(self):
        self.source("draft.ts", "saveDraft('SOURCE_BODY_MUST_STAY_LOCAL')")
        dst = self.tmp / "output.html"
        cli("first_run", "--project", self.app, "--html", dst)
        content = dst.read_text(encoding="utf-8")
        self.assertIn("draft.ts:1", content)
        self.assertNotIn("SOURCE_BODY_MUST_STAY_LOCAL", content)
        self.assertNotIn("<script src=", content)
        cli("first_run", "--project", self.app, "--html", dst, success=False)
        self.assertEqual(content, dst.read_text(encoding="utf-8"))
        cli("first_run", "--project", self.app, "--html", self.tmp / "source.js", success=False)


class Feedback(Workspace):
    def test_export_counts_distinct_texts_and_reorders_tests(self):
        csv_path = self.source("input.csv", 'body,author\n"로그인이 안 돼요",DO_NOT_PRINT\n"로그인이 안 돼요",Z\n"Cannot log in. App crashes.",Y\n')
        raw = cli("first_run", "--demo", "--reviews", csv_path, "--json")
        result = json.loads(raw)
        self.assertEqual(result["feedback"]["rows"], 3)
        self.assertEqual(result["feedback"]["distinct_texts"], 2)
        self.assertEqual(result["cards"][0]["pattern"], "login-fails")
        self.assertEqual(result["cards"][0]["review_mentions"], 2)
        self.assertEqual(result["unmapped_mentions"], {"crash-freeze": 1})
        self.assertNotIn("DO_NOT_PRINT", raw)
        self.assertNotIn("Cannot log in", raw)

    def test_local_review_summary_reads_naturally_and_keeps_inputs_private(self):
        self.assertEqual(set(review_signals.RULES), set(review_signals.TOPICS))
        sample = SK / "evals/reviews-to-code/files/reviews.txt"
        result = cli("review_signals", sample, "--lang", "ko")
        self.assertIn("30건 중 16건", result)
        self.assertIn("로그인 실패  7건", result)
        self.assertNotIn("DailyBite", result)
        self.assertNotIn("login-fails", result)
        first = cli("first_run", "--demo", "--reviews", sample, "--lang", "ko")
        self.assertLess(first.index("로그인"), first.index("결제"))
        self.assertIn("7건 언급", first)
        self.assertNotIn("crash-freeze", first)

    def test_six_languages_and_multiple_topics(self):
        reviews = ["ログインできません", "로그인 오류", "Impossible de me connecter", "No puedo iniciar sesión",
                   "Não consigo entrar", "I can’t log in. Notifications, notifications!"]
        stats = review_signals.summarize(reviews)
        self.assertEqual(stats["mentions"]["login-fails"], 6)
        self.assertEqual(stats["mentions"]["notifications"], 1)
        self.assertEqual(stats["with_mentions"], 6)
        sample = SK / "evals/reviews-to-code/files/reviews.txt"
        self.assertEqual(len(review_signals.read_reviews(str(sample))), 30)

    def test_pipe_and_bad_export(self):
        result = json.loads(cli("review_signals", "-", "--json", stdin='{"reviews": [{"body":"App crashes", "id":"PRIVATE"}]}'))
        self.assertEqual(result["mentions"], {"crash-freeze": 1})
        for raw in ('[]', '{}', '123', '[{"author":"PRIVATE"}]'):
            error = cli("review_signals", "-", stdin=raw, success=False)
            self.assertNotIn("PRIVATE", error)

    def test_apple_feed_no_reply_is_not_a_zero_rating(self):
        with mock.patch.object(fetch_reviews, "http_json", return_value={}):
            rows, status = fetch_reviews.fetch_country("1", "us", 1, None, sleep=lambda _: None)
        self.assertEqual(rows, [])
        self.assertEqual(status, "no answer")
        entry = {k: {"label": value} for k, value in
                 {"id":"12", "updated":"2026-01-01T00:00:00+00:00", "im:rating":"2", "author":"PERSON"}.items()}
        rows = fetch_reviews.parse_page({"feed":{"entry":[entry]}})
        self.assertNotIn("PERSON", str(rows))
        self.assertEqual(rows[0]["rating"], 2)

    def test_invalid_storefronts_and_limits_fail_before_network_access(self):
        with mock.patch.object(fetch_reviews, "lookup") as lookup, mock.patch.object(sys, "stderr"):
            for option in (["--country", ","], ["--country", "us,us,"], ["--days", "-1"], ["--days", "999999999"],
                           ["--limit", "-1"], ["--max-chars", "0"], ["--pages", "1000"]):
                with mock.patch.object(sys, "argv", ["fetch_reviews", "12345", *option]):
                    self.assertEqual(fetch_reviews.main(), 2)
            lookup.assert_not_called()

    def test_malformed_store_payloads_are_not_counted(self):
        entry = {k: {"label": v} for k, v in (("id", "123"), ("updated", "2026-01-01T00:00:00Z"), ("im:rating", "1"))}
        self.assertEqual(len(fetch_reviews.parse_page({"feed": {"entry": entry}})), 1)
        for value in ([], [1], None, {"feed": 32}, {"feed": {"entry": [None, "no reviews"]}},
                      {"feed": {"entry": {**entry, "im:rating": {"label": "6"}}}}):
            self.assertEqual(fetch_reviews.parse_page(value), [])

    def test_credentials_and_invalid_values_never_reach_timing_code(self):
        with mock.patch.object(measure_latency, "sample") as sample, mock.patch.object(sys, "stderr"):
            for args in (["https://test:secret@example.invalid/health"], ["https://example.invalid/health?token=secret"],
                         ["https://example.invalid/health#data"], ["https://example.invalid:bad/health"],
                         ["https://example.invalid/health", "--samples", "99"],
                         ["https://example.invalid/health", "--interval", "nan"]):
                with mock.patch.object(sys, "argv", ["measure_latency", *args]):
                    self.assertEqual(measure_latency.main(), 2)
            sample.assert_not_called()


class Scoring(Workspace):
    def setUp(self):
        super().setUp()
        self.source("src/sign in.ts", "function login() {\n  return check();\n}\n")
        self.citation = "src/sign in.ts:1-2"
        self.opened = {"id":"login-fails.1", "verdict":"gap", "where": self.citation, "severity":"high",
                       "problem":"Sign-in fails", "cause":"Identifier includes spaces",
                       "fix":"Share one rule", "verify":"Try trailing spaces", "note":"Additional evidence"}
        self.passed = {"id":"login-fails.2", "verdict":"pass", "where":"src/sign in.ts:3", "note":"Working path"}
        self.unknown = {"id":"login-fails.3", "verdict":"unknown", "where":"src/sign in.ts:2", "note":"Need server logs"}
        self.form = self.tmp / "form.json"

    def save(self, checks, success=True, project="Demo", scope="quick"):
        self.form.write_text(json.dumps({"checks": checks, "project": project, "scope": scope}), encoding="utf-8")
        return cli("scorecard", "save", self.form, "--project", self.app, success=success)

    def test_reject_invalid_locations_and_empty_scores(self):
        (self.app / "link.ts").symlink_to(self.app / "src/sign in.ts")
        for where in ("", "missing.ts:1", self.citation + "-8", "src/sign in.ts:4", "src/sign in.ts:0",
                      "src/sign in.ts:2-1", "link.ts:1", "../form.json:1", str(self.form) + ":1"):
            with self.subTest(where=where):
                self.save([{**self.opened, "where":where}], success=False)
        self.save([self.opened], scope="full", success=False)
        for rows in ([], [self.opened, self.opened], [None], [{"id":[]}], [{}], [dict(self.opened, cause="")],
                     [dict(self.opened, verify="")], [dict(self.unknown, note="")]):
            self.save(rows, success=False)
        self.assertFalse((self.app / ".app-pitfalls").exists())

    def test_inline_grade_without_saving_and_optional_details(self):
        self.form.write_text(json.dumps({"checks": [self.opened, self.passed, self.unknown]}), encoding="utf-8")
        text = cli("scorecard", "check", self.form, "--project", self.app, "--lang", "ko")
        self.assertIn("판정 2개 중 1개 통과 (50%)", text)
        self.assertIn("1. [높음 · 미통과] Sign-in fails", text)
        for key in ("where", "cause", "fix", "verify", "note"):
            self.assertIn(self.opened[key], text)
        self.assertIn(self.unknown["note"], text)
        self.assertNotIn(self.passed["note"], text)
        self.assertNotIn("login-fails.1", text)
        self.assertFalse((self.app / ".app-pitfalls").exists())
        full = cli("scorecard", "check", self.form, "--project", self.app, "--details")
        self.assertIn(self.passed["note"], full)
        self.assertIn("login-fails.1", full)
        self.assertFalse((self.app / ".app-pitfalls").exists())

    def test_terminal_report_orders_by_impact_and_never_creates_html(self):
        low = dict(self.opened, id="login-fails.4", severity="low", problem="Minor glitch")
        high = dict(self.opened, note="Contains \x1b[31mcontrol\x1b[0m")
        self.save([low, self.unknown, high, self.passed])
        text = cli("report", "--project", self.app)
        self.assertLess(text.index("Sign-in fails"), text.index("Minor glitch"))
        self.assertIn("Need server logs", text)
        self.assertNotIn(chr(27), text)
        self.assertNotIn(self.passed["note"], text)
        self.assertIn(self.passed["note"], cli("report", "--project", self.app, "--details"))
        self.assertFalse((self.app / ".app-pitfalls/report.html").exists())
        self.save([dict(high, verdict="pass"), dict(low, verdict="gap")])
        change = cli("report", "--project", self.app, "--lang", "ko")
        self.assertIn("공통으로 판정한 2개", change)
        self.assertIn("해결 1", change)
        self.assertNotIn("다시 발생", change)

    def test_no_score_or_false_comparison_without_common_evidence(self):
        self.save([self.opened])
        self.save([self.unknown])
        result = cli("report", "--project", self.app, "--lang", "ko")
        self.assertIn("판정한 항목 없음", result)
        self.assertIn("두 번 모두 판정한 항목이 없어요", result)
        self.assertIn("지난번 문제 중 이번에 확인 못 함 1", result)
        self.assertNotIn("0%", result)
        self.save([dict(self.unknown, where="../bad:3")], success=False)

    def test_coverage_and_recheck_use_the_same_ids(self):
        self.save([self.opened, self.passed, self.unknown])
        runs = scorecard.previous_runs(self.app)
        previous = read(runs[0])
        self.assertEqual(scorecard.judged(previous["counts"]["overall"]), 2)
        form = json.loads(cli("scorecard", "template", "--last", "--project", self.app))
        self.assertEqual({r["id"] for r in form["checks"]}, {self.opened["id"], self.passed["id"], self.unknown["id"]})
        self.assertTrue(all(not r["verdict"] and r["last_time"]["verdict"] for r in form["checks"]))
        self.save([dict(self.passed, id=self.opened["id"]), dict(self.opened, id=self.passed["id"]),
                   dict(self.passed, id=self.unknown["id"])])
        runs = scorecard.previous_runs(self.app)
        self.assertEqual(len(runs), 2)
        self.assertEqual(read(runs[0]), previous)
        change = read(runs[-1])["change"]
        self.assertEqual(change["fixed"], [self.opened["id"]])
        self.assertEqual(change["regressed"], [self.passed["id"]])
        self.assertEqual(change["first_time"], [self.unknown["id"]])
        self.assertEqual(change["judged_both"], 2)
        self.assertEqual(change["passed_then"], change["passed_now"])
        self.assertIn("login-fails", cli("scorecard","show","--project",self.app))

    def test_dropped_checks_are_not_fixes(self):
        prev = {"checks":[self.opened, dict(self.passed,verdict="partial")], "saved_at":"2026-12-14"}
        change = scorecard.compare_runs(prev, [dict(self.passed,verdict="gap"),self.unknown])
        self.assertEqual(change["unverified"],[self.opened["id"]])
        self.assertEqual(change["worsened"],[self.passed["id"]])
        self.assertEqual(change["fixed"],[])

    def test_suggestion_to_blank_form(self):
        dest = self.tmp / "suggestions.json"
        result = cli("first_run", "--demo", "--json")
        dest.write_text(result, encoding="utf-8")
        ids = {k for row in json.loads(result)["cards"] for k in row["checks"]}
        form = json.loads(cli("scorecard","template","--from-preview",dest))
        self.assertEqual(ids,{c["id"] for c in form["checks"]})
        self.assertFalse(any(c["where"] or c["verdict"] for c in form["checks"]))
        self.assertEqual(form["scope"],"focused")
        self.assertEqual(len(json.loads(cli("scorecard","template","--ids","login-fails.1"))["checks"]),1)
        cli("scorecard","template","--ids","made-up.1", success=False)

    def test_symlinked_storage_never_redirects_writes(self):
        outside = self.tmp / "output"
        outside.mkdir()
        (self.app / ".app-pitfalls").symlink_to(outside, target_is_directory=True)
        self.save([self.opened], success=False)
        self.assertFalse(list(outside.iterdir()))

    def test_all_evidence_is_visible_and_escaped(self):
        untrusted = "a</ScRiPt><style>example</style> & data"
        rows = [dict(self.opened, problem=untrusted), self.passed, self.unknown,
                {"id":"login-fails.4", "verdict":"na","note":"No password field"}]
        self.save(rows, project=untrusted)
        for lang in ("ko","en"):
            cli("report","--lang",lang,"--project",self.app,"--html")
            text = (self.app/".app-pitfalls/report.html").read_text(encoding="utf-8")
            self.assertNotIn(untrusted,text)
            self.assertNotIn("<script src=",text)
            visible = html.unescape(text.split("<script")[0])
            self.assertIn(untrusted,visible)
            for r in rows:
                for field in ("id","note","where","verify"):
                    self.assertIn(r.get(field,""),visible)
            if lang == "ko":
                self.assertIn(read(SK/"data/checks.ko.json")[self.unknown["id"]],visible)
        dest = self.tmp / "keep.html"
        dest.write_text("keep", encoding="utf-8")
        cli("report","--out",dest,"--project",self.app,success=False)
        self.assertEqual(dest.read_text(encoding="utf-8"),"keep")

    def test_no_score_is_not_zero_percent(self):
        self.save([self.unknown])
        cli("report","--project",self.app,"--html")
        text = (self.app/".app-pitfalls/report.html").read_text(encoding="utf-8")
        self.assertNotIn("0 / 0",text)
        self.assertNotIn("(0%)",text)
        self.assertNotIn('id="copy"',text)


if __name__ == "__main__":
    unittest.main()

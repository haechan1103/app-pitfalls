#!/usr/bin/env python3
"""Fetch recent public App Store reviews for one app. Standard library only.

    python3 fetch_reviews.py https://apps.apple.com/kr/app/some-app/id123456789
    python3 fetch_reviews.py 123456789 --country kr,us --days 30 --max-rating 3
    python3 fetch_reviews.py 123456789 --new            # only reviews not shown in an earlier --new run

Source: Apple's public customer-reviews feed (no key, no login). It returns at most
the 500 most recent reviews per country and it is unreliable: a request for an app
that has reviews can come back empty. Empty answers are retried, and a country that
stays empty is reported as "no answer", never as "no reviews".

Reviewer names are not read or printed.

Exit codes: 0 reviews printed (or none matched the filters), 2 bad input,
3 the feed gave no answer for any country.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

USER_AGENT = "app-pitfalls-skill/1 (review reader)"
PAGE_SIZE = 50
MAX_PAGES = 10
EMPTY_RETRY_WAITS = (2, 5, 10)   # seconds; the first page is retried when it comes back empty
STATE_DIR = Path.home() / ".app-pitfalls"


def http_json(url: str, timeout: int = 20):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def parse_app(value: str) -> tuple[str, str | None]:
    """Returns (app id, country from the URL if there is one)."""
    value = value.strip()
    if re.fullmatch(r"[0-9]{1,20}", value):
        return value, None
    match = re.search(r"(?:/id|[?&]id=)([0-9]{1,20})(?=[/?&#]|$)", value)
    if not match:
        raise ValueError("Give an App Store link (…/id123456789) or the numeric app id.")
    country = re.search(r"apps\.apple\.com/([a-z]{2})(?:/|$)", value)
    return match.group(1), country.group(1) if country else None


def lookup(app_id: str, country: str) -> dict | None:
    try:
        results = http_json(f"https://itunes.apple.com/lookup?id={app_id}&country={country}").get("results") or []
    except (urllib.error.URLError, TimeoutError, ValueError):
        return None
    return results[0] if results else None


def label(entry: dict, key: str) -> str:
    value = entry.get(key)
    return str(value.get("label", "")).strip() if isinstance(value, dict) else ""


def parse_page(feed) -> list[dict]:
    if not isinstance(feed, dict) or not isinstance(feed.get("feed"), dict):
        return []
    entries = feed["feed"].get("entry") or []
    if isinstance(entries, dict):
        entries = [entries]
    if not isinstance(entries, list):
        return []
    reviews = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        rating, review_id, updated = label(entry, "im:rating"), label(entry, "id"), label(entry, "updated")
        if not re.fullmatch("[1-5]", rating) or not review_id or not updated:
            continue  # the feed sometimes starts with an entry that describes the app
        try:
            posted = datetime.fromisoformat(updated.replace("Z", "+00:00")).astimezone(timezone.utc)
        except ValueError:
            continue
        reviews.append({"id": review_id, "rating": int(rating), "posted": posted, "version": label(entry, "im:version"),
                        "title": label(entry, "title"), "body": label(entry, "content")})
    return reviews


def fetch_country(app_id: str, country: str, pages: int, stop_before: datetime | None, sleep=time.sleep) -> tuple[list[dict], str]:
    """Returns (reviews, status). status: 'ok', 'ok, pages 1, 3 gave no answer', 'no answer', or an error text.

    Each page is its own request and the feed can answer one page and not another, so an empty
    page does not end the run: the remaining pages are still tried."""
    collected: list[dict] = []
    silent: list[int] = []
    for page in range(1, pages + 1):
        url = f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"
        reviews: list[dict] = []
        waits = EMPTY_RETRY_WAITS[:2] if page == 1 else EMPTY_RETRY_WAITS[:1]
        for attempt in range(len(waits) + 1):
            try:
                reviews = parse_page(http_json(url))
            except urllib.error.HTTPError as error:
                if error.code in (400, 404):
                    return collected, "ok" if collected else f"HTTP {error.code} (check the app id and country)"
                reviews = []
            except (urllib.error.URLError, TimeoutError, ValueError) as error:
                if attempt == len(waits) and not collected and page == pages:
                    return collected, f"request failed: {error}"
                reviews = []
            if reviews or attempt == len(waits):
                break
            sleep(waits[attempt])
        if not reviews:
            silent.append(page)
            sleep(1)
            continue
        collected.extend(reviews)
        if len(reviews) < PAGE_SIZE or (stop_before and min(r["posted"] for r in reviews) < stop_before):
            break
        sleep(1)
    if not collected:
        return collected, "no answer"
    return collected, "ok" if not silent else f"ok, pages {', '.join(map(str, silent))} gave no answer"


def one_line(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def load_seen(app_id: str) -> set[str]:
    path = STATE_DIR / f"{app_id}.json"
    try:
        return set(json.loads(path.read_text(encoding="utf-8")).get("seen", []))
    except (OSError, ValueError):
        return set()


def save_seen(app_id: str, seen: set[str]) -> Path:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    path = STATE_DIR / f"{app_id}.json"
    path.write_text(json.dumps({"seen": sorted(seen), "updated": datetime.now(timezone.utc).isoformat(timespec="seconds")}), encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch recent public App Store reviews for one app.")
    parser.add_argument("app", help="App Store link or numeric app id")
    parser.add_argument("--country", help="comma-separated storefront codes, e.g. kr,us (default: the link's country, else us)")
    parser.add_argument("--pages", type=int, default=4, help=f"pages of {PAGE_SIZE} per country, newest first (1-{MAX_PAGES}, default 4)")
    parser.add_argument("--days", type=int, default=0, help="only reviews from the last N days (default: no limit)")
    parser.add_argument("--max-rating", type=int, default=5, help="only reviews with this many stars or fewer (default 5 = all)")
    parser.add_argument("--new", action="store_true", help=f"only reviews not shown by an earlier --new run (state in {STATE_DIR})")
    parser.add_argument("--limit", type=int, default=0, help="print at most N reviews, newest first (default: all that match)")
    parser.add_argument("--max-chars", type=int, default=600, help="cut each review body to this length (default 600)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args()

    try:
        app_id, url_country = parse_app(args.app)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    storefronts = args.country if args.country is not None else (url_country or "us")
    countries = list(dict.fromkeys(c.strip().lower() for c in storefronts.split(",")))
    if (any(not re.fullmatch(r"[a-z]{2}", c) for c in countries)
            or not 1 <= args.pages <= MAX_PAGES or not 1 <= args.max_rating <= 5
            or not 0 <= args.days <= 36500 or args.limit < 0 or args.max_chars < 1):
        print("Check storefront codes, page count, rating, days, limit and maximum text length.", file=sys.stderr)
        return 2

    now = datetime.now(timezone.utc)
    since = now - timedelta(days=args.days) if args.days > 0 else None
    info = lookup(app_id, countries[0])

    everything: dict[str, dict] = {}
    statuses: list[str] = []
    for country in countries:
        reviews, status = fetch_country(app_id, country, args.pages, since)
        statuses.append(f"{country}: {len(reviews)} reviews" + (status[2:] if status != "ok" else "") if status.startswith("ok") else f"{country}: {status}")
        for review in reviews:
            everything.setdefault(f"{country}:{review['id']}", {**review, "country": country})

    by_version: dict[str, list[int]] = defaultdict(list)
    for review in everything.values():
        by_version[review["version"] or "?"].append(review["rating"])

    shown = [(key, r) for key, r in everything.items() if r["rating"] <= args.max_rating and (since is None or r["posted"] >= since)]
    state_note = ""
    seen: set[str] = set()
    if args.new:
        seen = load_seen(app_id)
        shown = [(key, r) for key, r in shown if key not in seen]
    shown.sort(key=lambda item: item[1]["posted"], reverse=True)
    matched = len(shown)
    if args.limit > 0:
        shown = shown[: args.limit]
    if args.new:
        # Only what is printed counts as seen: reviews cut by --limit or a filter show up in a later run.
        path = save_seen(app_id, seen | {key for key, _ in shown})
        state_note = f"only reviews not shown before (state: {path})"

    def version_key(item):
        return [int(part) if re.fullmatch("[0-9]{1,20}", part) else 0 for part in re.split(r"[.\-]", item[0])]
    versions = [{"version": v, "reviews": len(r), "average": round(sum(r) / len(r), 2), "low": sum(1 for x in r if x <= 2)}
                for v, r in sorted(by_version.items(), key=version_key, reverse=True)]
    filters = ", ".join(part for part in [f"{args.max_rating} stars or fewer" if args.max_rating < 5 else "",
                                           f"last {args.days} days" if since else "", state_note] if part) or "none"
    app = {"id": app_id, "name": (info or {}).get("trackName"), "current_version": (info or {}).get("version"),
           "current_version_released": ((info or {}).get("currentVersionReleaseDate") or "")[:10] or None,
           "minimum_os": (info or {}).get("minimumOsVersion"), "genre": (info or {}).get("primaryGenreName"),
           "store_rating": (info or {}).get("averageUserRating"), "store_rating_count": (info or {}).get("userRatingCount")}

    if args.json:
        print(json.dumps({"app": app, "fetched": statuses, "filters": filters, "matched": matched, "versions": versions,
                          "reviews": [{"country": r["country"], "date": r["posted"].date().isoformat(), "rating": r["rating"],
                                       "version": r["version"], "title": r["title"], "body": one_line(r["body"], args.max_chars)}
                                      for _, r in shown]}, ensure_ascii=False, indent=1))
    else:
        rating = f"{app['store_rating']:.2f} from {app['store_rating_count']:,} ratings" if app["store_rating"] else "unknown"
        print(f"# App: {app['name'] or '(lookup failed)'} · id {app_id} · {app['genre'] or '?'}")
        print(f"# Current version: {app['current_version'] or '?'} released {app['current_version_released'] or '?'} · minimum OS {app['minimum_os'] or '?'} · store rating {rating}")
        print(f"# Fetched: {'; '.join(statuses)}")
        print(f"# Filters: {filters}. Showing {len(shown)} of {matched} that match, {len(everything)} fetched.")
        if versions:
            print("# By app version, all fetched reviews (version: reviews, average stars, 1-2 star count):")
            for item in versions[:8]:
                print(f"#   {item['version']}: {item['reviews']}, {item['average']}, {item['low']}")
        print("---")
        for _, review in shown:
            title = one_line(review["title"], 120)
            print(f"[{review['country']} {review['posted'].date().isoformat()} ★{review['rating']} v{review['version'] or '?'}] "
                  f"{title + ' — ' if title else ''}{one_line(review['body'], args.max_chars)}")

    if not everything:
        print("\nThe feed gave no answer. This does not mean the app has no reviews: Apple's public feed often returns "
              "nothing for a while. Try again later or another --country, or paste reviews / an App Store Connect export.", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

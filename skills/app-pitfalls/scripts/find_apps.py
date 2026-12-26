#!/usr/bin/env python3
"""Find App Store apps by search words, to pick apps similar to the one being planned. Standard library only.

    python3 find_apps.py "meditation sleep" --country us
    python3 find_apps.py "명상" "수면" --country kr --limit 6

Source: Apple's public search endpoint (no key, no login). Results come in the store's
own order for each search. The rating count is the best available sign of how many
reviews an app will have.

Exit codes: 0 results printed, 2 bad input, 3 the search failed or found nothing.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "app-pitfalls-skill/1 (app search)"


def search(term: str, country: str, limit: int) -> list[dict]:
    query = urllib.parse.urlencode({"term": term, "entity": "software", "country": country, "limit": limit})
    request = urllib.request.Request(f"https://itunes.apple.com/search?{query}",
                                     headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response).get("results") or []


def main() -> int:
    parser = argparse.ArgumentParser(description="Find App Store apps by search words.")
    parser.add_argument("terms", nargs="+", help="one or more searches; quote a multi-word search")
    parser.add_argument("--country", default="us", help="two-letter storefront code (default us)")
    parser.add_argument("--limit", type=int, default=8, help="results per search, 1-25 (default 8)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args()
    country = args.country.strip().lower()
    if not re.fullmatch(r"[a-z]{2}", country) or not 1 <= args.limit <= 25:
        print("Bad --country or --limit value.", file=sys.stderr)
        return 2

    apps: dict[int, dict] = {}
    failures = []
    for term in args.terms:
        try:
            results = search(term, country, args.limit)
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            failures.append(f"{term}: {error}")
            continue
        for item in results:
            app_id = item.get("trackId")
            if not app_id:
                continue
            entry = apps.setdefault(app_id, {
                "id": str(app_id), "name": item.get("trackName"), "developer": item.get("artistName"),
                "genre": item.get("primaryGenreName"), "ratings": item.get("userRatingCount") or 0,
                "stars": item.get("averageUserRating"), "price": item.get("formattedPrice"),
                "version": item.get("version"), "updated": (item.get("currentVersionReleaseDate") or "")[:10],
                "url": f"https://apps.apple.com/{country}/app/id{app_id}", "found_by": []})
            entry["found_by"].append(term)

    ranked = sorted(apps.values(), key=lambda app: -app["ratings"])
    if args.json:
        print(json.dumps({"country": country, "apps": ranked, "failed": failures}, ensure_ascii=False, indent=1))
    else:
        print(f"# Store: {country} · searches: {', '.join(args.terms)} · {len(ranked)} apps, most-rated first")
        for app in ranked:
            stars = f"{app['stars']:.1f}" if app["stars"] else "?"
            print(f"{app['id']} | {app['name']} | {app['genre']} | {app['ratings']:,} ratings, {stars} stars | "
                  f"{app['developer']} | updated {app['updated'] or '?'} | {app['url']}")
    for failure in failures:
        print(f"search failed — {failure}", file=sys.stderr)
    return 0 if ranked else 3


if __name__ == "__main__":
    raise SystemExit(main())

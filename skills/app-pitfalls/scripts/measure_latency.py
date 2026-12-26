#!/usr/bin/env python3
"""Measure how long a server takes to answer from here, estimate the farthest served region, and derive a timeout.

    python3 measure_latency.py https://api.example.com/health \
        --server-region ap-northeast-2 --user-regions kr,jp,us --current-timeout 15 --attempts 2

What it does:
1. Sends a few plain GET requests (no credentials, no body) to one URL, each on a new connection, and times the
   phases: DNS, TCP connect (about one round trip), TLS handshake, and the wait for the first byte.
2. Splits the wait into network (one round trip) and server time.
3. Decides whether an edge network or CDN answers the connection. Response headers show it, and so does physics:
   a connection that completes faster than the distance to the stated server region allows ends somewhere closer.
4. Without an edge: estimates the round trip from each served region to the server region from distance, rebuilds
   the request for that region, and derives a timeout from the farthest one.
   With an edge: makes no regional estimate. A user elsewhere connects to an edge near them, and the leg from that
   edge to the origin cannot be seen from here. It reports the local measurement only and says so.

Every number is labelled measured, estimated, or assumed. The estimate is a rule of thumb about cable distance,
good to within a factor of about two. Probes from the region or real-user timing replace it when they exist.

Use it only on a service you operate. Standard library only. Exit codes: 0 measured, 2 bad arguments, 3 no answer.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import socket
import ssl
import sys
import time
from urllib.parse import urlsplit

# --- Assumptions. Each one is printed with the result, so a reader can disagree with it. ---
PATH_LOW, PATH_HIGH = 1.5, 2.5      # real routes are longer than the great circle: round trip = distance/100 ms x this
FIXED_LOW, FIXED_HIGH = 5, 15       # ms added to every round trip for the last hops
MOBILE_PER_ROUND_TRIP = 150         # ms added per round trip on a poor mobile connection
MOBILE_DNS = 300                    # ms for a cold DNS lookup on a poor mobile connection
SAFETY = 2.0                        # timeout = slow case x this (slow case is a p95; the factor covers the tail)
SAFETY_EDGE = 3.0                   # wider when other regions could not be estimated
FLOOR = 3.0                         # s, never below: radio wake-up and one lost packet cost about this much
CEILING = 10.0                      # s, an interactive call that needs more is a server or placement problem

CITIES = {  # name: (lat, lon)
    "seoul": (37.57, 126.98), "tokyo": (35.68, 139.69), "osaka": (34.69, 135.50), "hongkong": (22.32, 114.17),
    "singapore": (1.35, 103.82), "jakarta": (-6.21, 106.85), "mumbai": (19.08, 72.88), "sydney": (-33.87, 151.21),
    "dubai": (25.20, 55.27), "frankfurt": (50.11, 8.68), "london": (51.51, -0.13), "paris": (48.86, 2.35),
    "dublin": (53.35, -6.26), "stockholm": (59.33, 18.07), "madrid": (40.42, -3.70), "milan": (45.46, 9.19),
    "capetown": (-33.92, 18.42), "saopaulo": (-23.55, -46.63), "virginia": (38.95, -77.45), "ohio": (40.0, -83.0),
    "oregon": (45.6, -121.2), "california": (37.35, -121.96), "losangeles": (34.05, -118.24), "dallas": (32.78, -96.80),
    "chicago": (41.88, -87.63), "newyork": (40.71, -74.01), "montreal": (45.50, -73.57), "toronto": (43.65, -79.38),
    "mexicocity": (19.43, -99.13), "taipei": (25.03, 121.57), "bangkok": (13.76, 100.50), "hanoi": (21.03, 105.85),
    "manila": (14.60, 120.98), "istanbul": (41.01, 28.98), "lagos": (6.52, 3.38), "buenosaires": (-34.60, -58.38),
}
ALIASES = {  # cloud region codes, country codes, airport codes -> city
    "ap-northeast-2": "seoul", "icn": "seoul", "icn1": "seoul", "kr": "seoul", "korea": "seoul", "asia-northeast3": "seoul",
    "ap-northeast-1": "tokyo", "nrt": "tokyo", "hnd1": "tokyo", "jp": "tokyo", "japan": "tokyo", "asia-northeast1": "tokyo",
    "ap-northeast-3": "osaka", "kix1": "osaka", "ap-east-1": "hongkong", "hkg": "hongkong", "hkg1": "hongkong", "hk": "hongkong",
    "ap-southeast-1": "singapore", "sin": "singapore", "sin1": "singapore", "sg": "singapore", "asia-southeast1": "singapore",
    "ap-southeast-3": "jakarta", "id": "jakarta", "ap-south-1": "mumbai", "bom": "mumbai", "bom1": "mumbai", "in": "mumbai", "india": "mumbai",
    "ap-southeast-2": "sydney", "syd": "sydney", "syd1": "sydney", "au": "sydney", "me-central-1": "dubai", "dxb1": "dubai", "ae": "dubai",
    "eu-central-1": "frankfurt", "fra": "frankfurt", "fra1": "frankfurt", "de": "frankfurt", "eu": "frankfurt", "europe": "frankfurt", "europe-west3": "frankfurt",
    "eu-west-2": "london", "lhr": "london", "lhr1": "london", "gb": "london", "uk": "london", "eu-west-3": "paris", "cdg": "paris", "cdg1": "paris", "fr": "paris",
    "eu-west-1": "dublin", "dub1": "dublin", "ie": "dublin", "eu-north-1": "stockholm", "arn": "stockholm", "arn1": "stockholm", "se": "stockholm",
    "eu-south-2": "madrid", "mad": "madrid", "es": "madrid", "eu-south-1": "milan", "it": "milan", "af-south-1": "capetown", "cpt1": "capetown", "za": "capetown",
    "sa-east-1": "saopaulo", "gru": "saopaulo", "gru1": "saopaulo", "br": "saopaulo", "brazil": "saopaulo",
    "us-east-1": "virginia", "iad": "virginia", "iad1": "virginia", "us-east4": "virginia", "us-east": "virginia", "us-east-2": "ohio", "cle1": "ohio",
    "us-west-2": "oregon", "pdx1": "oregon", "us-west1": "oregon", "us-west-1": "california", "sfo": "california", "sfo1": "california", "sjc": "california",
    "us-west": "california", "lax": "losangeles", "dfw": "dallas", "ord": "chicago", "ewr": "newyork", "us": "virginia", "usa": "virginia",
    "ca-central-1": "montreal", "yul": "montreal", "ca": "toronto", "yyz": "toronto", "mx": "mexicocity", "tw": "taipei", "th": "bangkok", "vn": "hanoi",
    "ph": "manila", "tr": "istanbul", "ng": "lagos", "ar": "buenosaires",
}
TIMEZONES = {"Asia/Seoul": "seoul", "Asia/Tokyo": "tokyo", "Asia/Singapore": "singapore", "Asia/Hong_Kong": "hongkong", "Asia/Taipei": "taipei",
             "Asia/Kolkata": "mumbai", "Australia/Sydney": "sydney", "Europe/London": "london", "Europe/Berlin": "frankfurt", "Europe/Paris": "paris",
             "Europe/Madrid": "madrid", "America/New_York": "newyork", "America/Chicago": "chicago", "America/Los_Angeles": "losangeles",
             "America/Sao_Paulo": "saopaulo", "America/Toronto": "toronto", "America/Mexico_City": "mexicocity"}
EDGE_HEADERS = [  # (header, substring or "", name)
    ("cf-ray", "", "Cloudflare"), ("server", "cloudflare", "Cloudflare"), ("x-amz-cf-pop", "", "CloudFront"), ("via", "cloudfront", "CloudFront"),
    ("x-served-by", "cache-", "Fastly"), ("x-fastly-request-id", "", "Fastly"), ("x-vercel-id", "", "Vercel"), ("fly-request-id", "", "Fly.io proxy"),
    ("x-azure-ref", "", "Azure Front Door"), ("server", "akamai", "Akamai"), ("x-akamai-transformed", "", "Akamai"), ("x-nf-request-id", "", "Netlify"),
    ("via", "google", "Google load balancer"), ("server", "gws", "Google"), ("x-cache", "", "a caching layer"),
]


def place(name: str) -> str:
    key = name.strip().lower().replace(" ", "").replace("_", "-")
    key = ALIASES.get(key, key)
    if key not in CITIES:
        raise SystemExit(f"Unknown place or region \"{name}\". Use a cloud region code, a country code, or one of: {', '.join(sorted(CITIES))}")
    return key


def local_place() -> str | None:
    try:
        zone = os.path.realpath("/etc/localtime").split("zoneinfo/")[-1]
    except OSError:
        return None
    return TIMEZONES.get(zone)


def distance_km(a: str, b: str) -> float:
    (lat1, lon1), (lat2, lon2) = CITIES[a], CITIES[b]
    p1, p2, dl = math.radians(lat1), math.radians(lat2), math.radians(lon2 - lon1)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def round_trip_ms(a: str, b: str) -> tuple[float, float]:
    """Estimated round trip between two places: light in fibre covers about 100 km per ms of round trip."""
    ideal = distance_km(a, b) / 100
    return ideal * PATH_LOW + FIXED_LOW, ideal * PATH_HIGH + FIXED_HIGH


def sample(url, timeout: float) -> dict:
    """One GET on a new connection. Times in ms."""
    host, port = url.hostname, url.port or (443 if url.scheme == "https" else 80)
    path = (url.path or "/") + (f"?{url.query}" if url.query else "")
    t0 = time.perf_counter()
    family, kind, proto, _, address = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)[0]
    t1 = time.perf_counter()
    sock = socket.socket(family, kind, proto)
    sock.settimeout(timeout)
    try:
        sock.connect(address)
        t2 = time.perf_counter()
        tls_version = ""
        if url.scheme == "https":
            sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            tls_version = sock.version() or ""
        t3 = time.perf_counter()
        sock.sendall(f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: latency-check\r\nAccept: */*\r\nConnection: close\r\n\r\n".encode())
        data = sock.recv(65536)
        t4 = time.perf_counter()
        while b"\r\n\r\n" not in data and len(data) < 65536:
            more = sock.recv(65536)
            if not more:
                break
            data += more
    finally:
        sock.close()
    head = data.split(b"\r\n\r\n")[0].decode("latin-1").split("\r\n")
    headers = {}
    for line in head[1:]:
        name, _, value = line.partition(":")
        headers.setdefault(name.strip().lower(), value.strip())
    ms = lambda a, b: (b - a) * 1000
    return {"dns": ms(t0, t1), "connect": ms(t1, t2), "tls": ms(t2, t3), "wait": ms(t3, t4), "total": ms(t0, t4),
            "status": head[0].split(" ")[1] if " " in head[0] else "?", "tls_version": tls_version, "headers": headers}


def percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, math.ceil(share * len(ordered)) - 1))]


def find_edge(headers: dict) -> tuple[str, str] | None:
    for name, needle, label in EDGE_HEADERS:
        value = headers.get(name)
        if value is not None and needle in value.lower():
            return label, f"{name}: {value[:60]}"
    return None


def edge_location(headers: dict) -> str:
    """The edge site's code when a header carries one (cf-ray ...-LAX, x-amz-cf-pop LAX50-C1, x-vercel-id icn1::..., fly-request-id ...-nrt)."""
    ray, pop, vercel, fly = (headers.get(name, "") for name in ("cf-ray", "x-amz-cf-pop", "x-vercel-id", "fly-request-id"))
    code = ray.rpartition("-")[2] if "-" in ray else pop[:3] if pop else vercel.split("::")[0] if vercel else fly.rpartition("-")[2] if "-" in fly else ""
    return code.upper() if code.isalnum() and 2 <= len(code) <= 5 else ""


def round_up(seconds: float) -> float:
    return math.ceil(seconds * 2) / 2


def analyse(args, samples: list[dict]) -> dict:
    stats = {key: {"min": min(v), "p50": percentile(v, 0.5), "p95": percentile(v, 0.95), "max": max(v)}
             for key in ("dns", "connect", "tls", "wait", "total") for v in [[s[key] for s in samples]]}
    rtt_here = stats["connect"]["p50"]
    server = [max(0.0, s["wait"] - s["connect"]) for s in samples]
    server_p50, server_p95 = percentile(server, 0.5), percentile(server, 0.95)
    if args.server_ms is not None:
        server_p95 = float(args.server_ms)
    tls_trips = 0 if not samples[0]["tls_version"] else max(1, min(3, round(stats["tls"]["p50"] / max(rtt_here, 1))))
    trips = 1 + tls_trips + 1  # connect, handshake, request

    here = place(args.origin) if args.origin else local_place()
    server_place = place(args.server_region) if args.server_region else None
    edge = find_edge(samples[0]["headers"])
    edge_reason = f"response header {edge[1]}" if edge else ""
    edge_name = edge[0] if edge else ""
    expected_here = round_trip_ms(here, server_place) if here and server_place else None
    if not edge and expected_here and here != server_place and rtt_here < expected_here[0] * 0.5:
        edge_name = "an edge or proxy"
        edge_reason = (f"connect took {rtt_here:.0f} ms, but {here} to {server_place} needs at least about {expected_here[0]:.0f} ms, "
                       "so the connection ends somewhere closer than the stated server region")

    result = {"url": args.url, "samples": len(samples), "status": samples[0]["status"], "tls": samples[0]["tls_version"],
              "measured_ms": stats, "round_trip_here_ms": rtt_here, "server_ms": {"p50": server_p50, "p95": server_p95,
              "source": "given with --server-ms" if args.server_ms is not None else "measured: wait minus one round trip"},
              "round_trips_per_cold_request": trips, "from": here, "server_region": server_place,
              "edge": {"detected": bool(edge_name), "name": edge_name, "reason": edge_reason}, "regions": [], "notes": []}

    local_cold = stats["dns"]["p95"] + trips * stats["connect"]["p95"] + server_p95
    local_slow = MOBILE_DNS + trips * (stats["connect"]["p95"] + MOBILE_PER_ROUND_TRIP) + server_p95
    if edge_name:
        result["edge"]["location"] = edge_location(samples[0]["headers"])
        if rtt_here > 60:
            where = f" (site {result['edge']['location']})" if result["edge"]["location"] else ""
            result["notes"].append(f"The edge that answered{where} is {rtt_here:.0f} ms away, which is not close. Some networks are routed to a distant edge site. "
                                   "Users on this network pay that distance on every round trip, whatever the timeout is.")
    result["local"] = {"cold_request_p95_ms": stats["total"]["p95"], "rebuilt_cold_ms": local_cold, "slow_mobile_ms": local_slow}

    regions = [place(r) for r in args.user_regions.split(",")] if args.user_regions else []
    if edge_name:
        basis, factor, slow = "local", SAFETY_EDGE, local_slow
        result["notes"].append("Edge in front: no estimate for other regions. A user elsewhere reaches an edge near them, and the edge-to-origin leg "
                               "is not visible from here. The timeout rests on this location only; probes from other regions or real-user "
                               "timing would settle it.")
    elif regions and server_place:
        for region in dict.fromkeys(regions):
            low, high = round_trip_ms(region, server_place)
            result["regions"].append({"region": region, "distance_km": round(distance_km(region, server_place)), "round_trip_ms": [low, high],
                                      "cold_request_ms": [stats["dns"]["p50"] + trips * low + server_p95, stats["dns"]["p95"] + trips * high + server_p95],
                                      "slow_mobile_ms": MOBILE_DNS + trips * (high + MOBILE_PER_ROUND_TRIP) + server_p95})
        farthest = max(result["regions"], key=lambda r: r["slow_mobile_ms"])
        basis, factor, slow = farthest["region"], SAFETY, farthest["slow_mobile_ms"]
        if expected_here and rtt_here > expected_here[1] * 2:
            result["notes"].append(f"Measured round trip from here ({rtt_here:.0f} ms) is well above the estimate for {here} to {server_place} "
                                   f"({expected_here[0]:.0f}-{expected_here[1]:.0f} ms). Check the stated server region, or this network, before trusting the regional figures.")
    else:
        basis, factor, slow = "local", SAFETY_EDGE, local_slow
        result["notes"].append("No --server-region and --user-regions given, so nothing was estimated for other regions. The timeout rests on this location only.")

    raw = slow / 1000 * factor
    timeout = max(FLOOR, round_up(raw))
    result["timeout"] = {"basis": basis, "slow_case_ms": slow, "factor": factor, "raw_s": raw, "recommended_s": min(timeout, CEILING),
                         "floor_s": FLOOR, "ceiling_s": CEILING, "over_ceiling": timeout > CEILING}
    if timeout > CEILING:
        result["notes"].append(f"The slow case needs {raw:.1f} s, above the {CEILING:.0f} s ceiling for an interactive call. Raising the timeout hides it: "
                               "the finding is server time or server placement for the regions served.")
    if server_p95 > 1000:
        result["notes"].append(f"Server time p95 is {server_p95:.0f} ms. Past about 1 s the server, not the network, sets the timeout: look there first.")
    if args.current_timeout:
        ratio = args.current_timeout * 1000 / slow
        verdict = ("below the slow case: users on a poor connection will time out" if ratio < 1 else
                   "tight: little room above the slow case" if ratio < 1.5 else "in range" if ratio <= 4 else
                   "far above anything predicted here: the extra seconds only make a dead connection take longer to notice")
        result["current"] = {"timeout_s": args.current_timeout, "times_slow_case": ratio, "verdict": verdict}
    attempts = max(1, args.attempts)
    result["retry_window_s"] = {"attempts": attempts, "at_least": round_up(result["timeout"]["recommended_s"] * attempts + 5),
                                "rule": "timeout x attempts + 5 s for backoff and clock difference"}
    result["assumptions"] = {"round_trip_ms": f"distance_km/100 x {PATH_LOW}-{PATH_HIGH} + {FIXED_LOW}-{FIXED_HIGH}",
                             "poor_mobile": f"+{MOBILE_PER_ROUND_TRIP} ms per round trip, {MOBILE_DNS} ms DNS", "safety_factor": factor,
                             "floor_s": FLOOR, "ceiling_s": CEILING}
    return result


def render(r: dict) -> str:
    m = r["measured_ms"]
    out = [f"URL: {r['url']}  (status {r['status']}, {r['tls'] or 'no TLS'}, {r['samples']} new connections)", "",
           "MEASURED from here" + (f" ({r['from']})" if r["from"] else "") + ", ms", f"  {'':10}{'min':>7}{'p50':>7}{'p95':>7}{'max':>7}"]
    for key, label in (("dns", "DNS"), ("connect", "connect"), ("tls", "TLS"), ("wait", "wait"), ("total", "total")):
        out.append(f"  {label:10}{m[key]['min']:7.0f}{m[key]['p50']:7.0f}{m[key]['p95']:7.0f}{m[key]['max']:7.0f}")
    out += [f"  round trip to whatever answers: about {r['round_trip_here_ms']:.0f} ms (connect p50)",
            f"  server time: p50 {r['server_ms']['p50']:.0f} ms, p95 {r['server_ms']['p95']:.0f} ms ({r['server_ms']['source']})",
            f"  a cold request costs {r['round_trips_per_cold_request']} round trips plus DNS plus server time",
            f"  with {r['samples']} samples, p95 is close to the slowest one seen", ""]
    edge = r["edge"]
    out.append(f"EDGE: {edge['name']} answers the connection ({edge['reason']})." + (f" Edge site: {edge['location']}." if edge.get("location") else "") if edge["detected"] else "EDGE: none detected; the connection appears to reach the server directly.")
    if r["regions"]:
        out += ["", f"ESTIMATED for served regions, server in {r['server_region']} (rule of thumb, within about 2x)",
                f"  {'region':14}{'km':>7}{'round trip ms':>16}{'cold request ms':>18}{'poor mobile ms':>16}"]
        for row in r["regions"]:
            out.append(f"  {row['region']:14}{row['distance_km']:7d}{row['round_trip_ms'][0]:9.0f}-{row['round_trip_ms'][1]:<6.0f}"
                       f"{row['cold_request_ms'][0]:10.0f}-{row['cold_request_ms'][1]:<7.0f}{row['slow_mobile_ms']:14.0f}")
    out += ["", f"LOCAL slow case (poor mobile, assumed): {r['local']['slow_mobile_ms']:.0f} ms"]
    t = r["timeout"]
    out += ["", f"TIMEOUT: {t['recommended_s']:g} s", f"  basis: slow case at {t['basis']} = {t['slow_case_ms']:.0f} ms, x {t['factor']:g} = {t['raw_s']:.1f} s, "
            f"rounded up, kept between {t['floor_s']:g} and {t['ceiling_s']:g} s"]
    if "current" in r:
        out.append(f"  current {r['current']['timeout_s']:g} s = {r['current']['times_slow_case']:.1f}x the slow case: {r['current']['verdict']}")
    w = r["retry_window_s"]
    out.append(f"  if the server accepts a repeated request for a while (token refresh, idempotency key): at least {w['at_least']:g} s ({w['rule']}, {w['attempts']} attempts)")
    if r["notes"]:
        out += ["", "NOTES"] + [f"  - {note}" for note in r["notes"]]
    a = r["assumptions"]
    out += ["", f"ASSUMED: round trip = {a['round_trip_ms']} ms; poor mobile {a['poor_mobile']}; factor {a['safety_factor']:g}; floor {a['floor_s']:g} s; ceiling {a['ceiling_s']:g} s"]
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure response time from here and derive a timeout for the regions served.")
    parser.add_argument("url", help="a cheap GET endpoint that needs no login, on the same host as the call in question")
    parser.add_argument("--server-region", help="where the server runs: cloud region code (ap-northeast-2, iad1) or city")
    parser.add_argument("--user-regions", help="where the users are, comma-separated: country codes or cities (kr,jp,us)")
    parser.add_argument("--from", dest="origin", help="where this machine is (default: from the system time zone)")
    parser.add_argument("--samples", type=int, default=12, help="number of requests, 3 to 30 (default 12)")
    parser.add_argument("--interval", type=float, default=0.4, help="seconds between requests (default 0.4)")
    parser.add_argument("--server-ms", type=float, help="p95 server time of the real endpoint from your logs, when the measured URL is cheaper than it")
    parser.add_argument("--current-timeout", type=float, help="the timeout in the code now, in seconds, to judge it")
    parser.add_argument("--attempts", type=int, default=2, help="tries the client makes in total (default 2)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        url = urlsplit(args.url)
        if not url.hostname or url.scheme not in ("http", "https") or url.port == 0 or not args.url.isprintable():
            raise ValueError
    except ValueError:
        print("Give a full http(s) URL with a valid host and port.", file=sys.stderr)
        return 2
    if url.username is not None or url.password is not None or url.query or url.fragment:
        print("Use a public test path without credentials, query parameters or fragments.", file=sys.stderr)
        return 2
    values = (args.interval, args.current_timeout, args.server_ms)
    if (not 3 <= args.samples <= 30 or args.attempts < 1 or
            any(v is not None and (not math.isfinite(v) or v < 0) for v in values)):
        print("Use 3 to 30 samples, positive attempts and finite non-negative timings.", file=sys.stderr)
        return 2
    for name in [args.origin, args.server_region, *(args.user_regions.split(",") if args.user_regions else [])]:
        if name:
            try:
                place(name)  # an unknown place stops here, before any request is sent
            except SystemExit as error:
                print(error, file=sys.stderr)
                return 2
    count = args.samples
    samples, failures = [], []
    for index in range(count):
        try:
            samples.append(sample(url, timeout=20))
        except (OSError, ssl.SSLError) as error:
            failures.append(str(error))
        if index < count - 1:
            time.sleep(max(0.1, args.interval))
    if len(samples) < 3:
        print(f"No usable answer from {url.hostname} ({len(failures)} of {count} requests failed: {failures[-1] if failures else 'unknown'}).", file=sys.stderr)
        return 3
    result = analyse(args, samples)
    if failures:
        result["notes"].append(f"{len(failures)} of {count} requests failed ({failures[-1]}). Failed requests are not in the timings.")
    print(json.dumps(result, ensure_ascii=False, indent=1) if args.json else render(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Setting a timeout from measurement

A method, not a pattern. Read it when a timeout, a retry count, or a "how long should the app wait" question comes up, in a checkup or on its own. It is engineering guidance written by the maintainers; the numbers in it are conventions, stated so they can be argued with.

## Why a timeout needs a basis

A timeout answers one question: after how long is waiting pointless? Two ways to get it wrong.

- **Too short.** Users far from the server, or on a poor mobile connection, time out on requests that were about to succeed. With retries this multiplies load, and with rotating tokens it can end sessions.
- **Too long.** Nothing breaks, so it looks safe. But a dead connection now takes that long to notice, every request queued behind it waits too, and a slow server stays hidden.

Raising a timeout to make an error go away is the second kind. If a request really needs 15 seconds, the finding is the server or where it runs, not the number.

## What the time is made of

One request on a new connection:

```
DNS lookup  +  round trips × (connect 1 + TLS 1–2 + request 1)  +  server time
```

- **Round trip** depends on distance between the user and whatever answers the connection, and on the user's network.
- **Server time** is the same for everyone.
- A request on an already open connection costs one round trip plus server time. Budget for the new-connection case: that is what a user gets after the app was in the background.

## Inputs to collect first

| Input | Where to find it | If not found |
|---|---|---|
| Timeouts in the code now | HTTP client setup, per-call overrides, SDK options | Say "no timeout set": the platform default applies, often 60 s or none |
| Where the server runs | `wrangler.toml`, `fly.toml`, `vercel.json`, region variables, the database or backend project URL, infrastructure files | Ask. Do not guess from the company's country |
| Where the users are | Store countries, locales shipped, product documents | Ask. Otherwise assume the home market only and say so |
| An edge or CDN in front | The script detects it | — |
| Server time of the call in question | Server logs or monitoring (p95) | Measure a cheap endpoint and say the real call may be slower |

## Measuring

`scripts/measure_latency.py <url> --server-region <region> --user-regions <list> --current-timeout <s> --attempts <n>`

- Use a cheap health or version path on the same host. Get permission for that specific endpoint before making requests. The script sends up to 30 plain GET requests, 12 by default. Omit credentials, query parameters and fragments. Never measure a login, refresh or payment endpoint directly.
- It is a request to the user's production server. Ask before running it, and say what it sends.
- When the real endpoint is heavier than the measured one, pass its p95 from the server logs with `--server-ms`.
- The script labels each figure **measured**, **estimated**, or **assumed**. Keep the labels in the report.

## Two cases

**The server answers directly (no edge).** Distance to the server decides the round trip, so other regions can be estimated from here:

```
round trip (ms) ≈ distance (km) / 100 × 1.5 to 2.5  +  5 to 15
```

Light in fibre covers about 100 km per millisecond of round trip; real routes are longer than the straight line. The estimate is good to within a factor of about two, which is enough to choose between 3 seconds and 15. The script rebuilds the request for each served region, takes the farthest one on a poor mobile connection as the slow case, and derives the timeout from it.

**An edge network or CDN answers (Cloudflare, CloudFront, Fastly, Vercel, a global load balancer).** A user elsewhere connects to an edge site near them, and the leg from that edge to the origin runs on the provider's network, which cannot be measured from one place. So no regional estimate is made. The script reports what it measured here, uses a wider safety factor, and says the result holds for this location only. Probes from other regions or real-user timing are the only things that settle it. The script also detects an edge by physics: a connection that completes faster than the distance to the stated server region allows must end somewhere closer.

An edge is not always near. Some networks are routed to an edge site in another country; the script reports the measured round trip and the edge site code when the response carries one.

## From the slow case to a number

```
slow case = DNS on poor mobile + round trips × (round trip at the farthest region + mobile penalty) + server time p95
timeout   = slow case × 2          (× 3 when other regions could not be estimated)
            rounded up to 0.5 s, never below 3 s, never above 10 s for an interactive call
```

- **× 2** because the slow case is built from a p95: the factor leaves room for the tail without doubling it again and again.
- **Floor 3 s.** Waking a mobile radio and losing one packet cost about that much on their own.
- **Ceiling 10 s** for calls a person is waiting on. When the formula asks for more, report that as the finding: server time, or a server too far from the users. Do not recommend the larger number.
- Server time p95 above about 1 second means the server sets the timeout, not the network. Say so.

## Kinds of call

| Kind | Timeout | Retry |
|---|---|---|
| Interactive read, sign-in, token refresh | The formula above | Once or twice, with backoff. A timeout is "try again", never "signed out" |
| Write, payment, order | The formula above | Only with an idempotency key, otherwise ask the user |
| Upload, download | No total limit; a limit on silence (no bytes for N seconds) | Resume where possible |
| Calls before the first screen | Short (the floor), with a cached or default fallback | In the background, after the screen is up |

## Related numbers must agree

- **Total wait** a user can face is `timeout × attempts + backoff`. Two attempts at 15 s is half a minute of spinner.
- **A server that accepts a repeated request for a while** (a reused refresh token, an idempotency key) needs a window of at least `timeout × attempts + 5 s`. Shorter, and a legitimate retry is treated as an attack or a duplicate. Much longer buys nothing and, for refresh tokens, widens the time a stolen token works.
- **Server-side limits** (gateway, function, database statement timeouts) should sit below the client's timeout, so the server gives up and answers before the client stops listening.

## What this cannot tell

- One location, one network, a dozen requests, one moment in the day. A quiet evening is not a peak hour.
- A desk connection is not a phone on a train. The mobile penalty is an assumption.
- A health endpoint is not the real call.

The measurement is good enough to reject a number that is off by several times. To tune within a second, record request duration and timeouts in the app or on the server and read the real distribution.

# Stability and speed

Launch, crashes, slowness, outages, and the main flow. Frequencies are in [index.md](index.md).
The causes and checks below are engineering guidance. They were not derived from the reviews, which only show the symptom.

Contents: [wont-open](#wont-open) · [crash-freeze](#crash-freeze) · [slow-heavy](#slow-heavy) · [server-network](#server-network) · [core-task-blocked](#core-task-blocked) · [vague-not-working](#vague-not-working)

## wont-open

**App will not open.** Closes at launch, stays on the splash screen, or shows a blank page.

Usual causes
- Launch waits for a network call (config, session check, feature flags) with no timeout. A slow or failing server leaves the splash screen up forever.
- Stored data from an earlier version or a corrupted cache crashes the first read.
- A third-party SDK (ads, analytics, attribution) fails or blocks during startup.
- The app assumes a server response shape and crashes on anything else.
- A pinned certificate was rotated, or a certificate expired.
- Launch takes so long the OS kills the app.

Decide before you build
- The app shows something useful with no network and with the server down.
- The list of things that must finish before the first screen. Keep it close to empty.

Check in the code
- `wont-open.1` Everything awaited before the first render has a timeout and a cached or default fallback.
- `wont-open.2` Reading local data at launch is wrapped: unreadable data is discarded, not fatal.
- `wont-open.3` SDK initialization does not block the first screen.
- `wont-open.4` Certificate pinning has a backup pin and a tracked expiry date.
- `wont-open.5` The first screen has an offline state.
- `wont-open.6` Startup does not chain several network calls one after another before rendering.
- `wont-open.7` (minor) A startup failure is reported with the step that failed.
- `wont-open.8` (minor) No permission prompt appears before the first screen is visible.
- `wont-open.9` Startup imports are supplied by the application manifest, a linked workspace package or the runtime for the release target.

Try it
- Launch in airplane mode.
- Launch with the API returning 500, then with it hanging.
- Launch with an ad-blocking DNS that blocks SDK hosts.
- Launch over data left by an older version.

## crash-freeze

**Crashes or freezes during use.**

Usual causes
- The server returns null, an empty list, or a new field value the client did not expect.
- Heavy work runs on the UI thread: large JSON, image decoding, synchronous storage.
- Long lists or large images exhaust memory.
- The app returns from the background with state that is gone (the OS reclaimed the process).
- A request fails and no code path ends the loading state, so the screen looks frozen.
- A double tap runs the same action twice.

Decide before you build
- Crash and error reporting from the first release, with an alert.
- Every request has a timeout and an error screen with a retry.

Check in the code
- `crash-freeze.1` Every network call has a timeout, an error state, and a retry.
- `crash-freeze.2` Lists are paginated or virtualized. Images are requested at display size.
- `crash-freeze.3` Submit buttons disable while pending.
- `crash-freeze.4` A global error handler or error boundary exists and reports.
- `crash-freeze.5` State is restored or reloaded after returning from the background.
- `crash-freeze.6` Response parsing tolerates missing and extra fields.
- `crash-freeze.7` Work started by a screen is cancelled or ignored once the screen is gone.
- `crash-freeze.8` Long operations show progress and can be cancelled.
- `crash-freeze.9` (minor) Data from outside is not force-unwrapped, asserted non-null, or cast without a check.
- `crash-freeze.10` (minor) Images have a placeholder and a failed state.

Try it
- An account with a thousand items.
- Background the app for thirty minutes in the middle of a flow, then return.
- Double-tap every submit button.
- A slow network profile.

## slow-heavy

**Slow, heavy, drains the phone.**

Usual causes
- A screen makes its requests one after another instead of together.
- Nothing is cached, so every visit refetches everything.
- Full-size images, unpaginated lists.
- Timers, polling, or precise location keep running in the background.
- Many SDKs initialize at startup.
- A serverless backend cold-starts on the first request.

Decide before you build
- A budget: time to first screen, time from tap to response. A skeleton screen within about 300 ms keeps people from tapping again.
- What is cached and for how long.

Check in the code
- `slow-heavy.1` A screen sends its independent requests in parallel, not one after another.
- `slow-heavy.2` A cache layer exists (query cache, HTTP cache).
- `slow-heavy.3` Timers, listeners, and location updates stop when the screen or app goes away.
- `slow-heavy.4` Location accuracy is no higher than the feature needs.
- `slow-heavy.5` Search and filter inputs debounce their requests.
- `slow-heavy.6` Images are requested close to display size, in a compressed modern format.
- `slow-heavy.7` (minor) List rows do no heavy work on each scroll frame.
- `slow-heavy.8` (minor) Debug logging and development tools are off in release builds.
- `slow-heavy.9` (minor) Bundle or binary size is tracked or checked in CI.

Try it
- A four- or five-year-old low-end phone.
- Throttled network.
- Ten minutes idle in the foreground and ten in the background while watching energy use.

## server-network

**Server errors, outages, and peak-time collapse.**

Usual causes
- No capacity plan for the predictable peak: a sale, ticket opening, payday, the morning commute.
- A hosted backend's quota runs out (requests, database reads, connections) and every screen fails at once.
- A third-party dependency is down and the whole app goes with it.
- Clients retry at once without backoff and keep the server down.
- Every failure shows the same "network error", including when the user's network is fine.
- A timeout chosen by feel: too short for users far from the server or on a poor connection, or so long that a dead connection freezes the screen.
- Maintenance with no notice inside the app.
- A domain or certificate expires.

Decide before you build
- The expected peak and a load test at several times that.
- A maintenance or degraded-mode banner the team can switch on without a release.
- For timed events: a queue or waiting room.
- Which regions are served and where the server runs. Timeouts follow from that distance: see [timeouts.md](timeouts.md).

Check in the code
- `server-network.1` Retries use backoff with jitter. Writes that may be retried carry an idempotency key.
- `server-network.2` Error mapping separates device offline, server unreachable, server error, and maintenance.
- `server-network.3` The plan limits of the backend, database, and auth provider have been compared with expected traffic, and the numbers are written down.
- `server-network.4` Uptime monitoring and alerts exist. Domain and certificate expiry dates are tracked.
- `server-network.5` 401, 403, 404, 429, and 5xx responses each have their own handling.
- `server-network.6` An identical request already in flight is reused, not sent again.
- `server-network.7` A rate-limit response makes the client wait before retrying.
- `server-network.8` (minor) Being offline shows one banner, not a stream of error messages.
- `server-network.9` (minor) API addresses and keys come from environment configuration, with no development address in release code.
- `server-network.10` Timeouts are defined once per kind of call (interactive, write, upload, startup), not as separate numbers at each call site.
- `server-network.11` Each timeout value has its basis written next to it or in the docs: the response time measured or estimated for the farthest region served, and the multiplier applied.
- `server-network.12` The longest wait a user can face (timeout times attempts, plus backoff) is under 30 seconds for anything a person is waiting on.
- `server-network.13` (minor) Request duration and timeouts are recorded (logs, analytics, or monitoring), so a timeout can be checked against real response times.

Try it
- Load-test the main flow at ten times normal traffic.
- Block one third-party host and use the app.
- Turn maintenance mode on and read what users see.
- Measure the real response time and compare it with the timeout in the code: `scripts/measure_latency.py`, method in [timeouts.md](timeouts.md).

Maintainer note
- An AI coding assistant, asked to stop unwanted sign-outs, raised a refresh timeout from 5 to 15 seconds with no measurement behind the number. A longer timeout makes the error rarer and the wait longer, and hides a slow server. Ask what the number rests on.

## core-task-blocked

**The one job the app has does not complete.** Ordering, booking, checking in, sending.

Usual causes
- The main flow is a chain (sign in, pick, address, pay, confirm) and any link can break it.
- Real-world cases the form rejects: bookings made by someone else, several passengers, unusual but valid names and dates.
- The session expires midway and the flow restarts.
- A button is disabled with no explanation.
- Time rules: a window that opens or closes at a certain hour, time zones, daylight saving.
- Two people take the same seat or item at once.

Decide before you build
- Name the one or two flows the product exists for.
- Those flows get an end-to-end test, a completion-rate metric with an alert, and a fallback route (a web link, a phone number, an offline code).

Check in the code
- `core-task-blocked.1` An automated end-to-end test covers the main flow.
- `core-task-blocked.2` Every disabled control says why.
- `core-task-blocked.3` The flow keeps its progress through backgrounding and token refresh.
- `core-task-blocked.4` Dates are stored in UTC with an explicit zone for display and rules.
- `core-task-blocked.5` Server rejections reach the user as something they can act on.
- `core-task-blocked.6` The main flow resumes where it was after the app is killed.
- `core-task-blocked.7` Stock, seats, or slots are reserved on the server in one atomic step.
- `core-task-blocked.8` (minor) Each step of the main flow is logged, so drop-off between steps is visible.
- `core-task-blocked.9` (minor) The final confirmation is a registered screen that shows a reference the user can keep.
- `core-task-blocked.10` A user can reach the primary action from a real entry screen with the necessary data, including on a brand-new account.

Try it
- Run the whole flow on a real device with realistic data, on a schedule.
- Background the app at each step.
- Unusual but valid input.

## vague-not-working

**"It just doesn't work."** The reviewer gave no detail.

This is not a bug to fix. It measures how much you cannot learn from reviews. For these users the only source of truth is your own telemetry.

Decide before you build
- Crash and error reporting with app version, OS, and device on every event.
- An in-app "report a problem" that attaches diagnostics, so the user does not have to describe anything.
- Replying to reviews to ask for details and point to that channel.

Check in the code
- `vague-not-working.1` A crash reporter is installed and receiving events from release builds.
- `vague-not-working.2` Handled errors are logged, not swallowed.
- `vague-not-working.3` Support requests carry version, OS, device, and the last error.
- `vague-not-working.4` Errors shown to users carry a short code or reference that support can look up.
- `vague-not-working.5` Error reports carry a user or device identifier, without personal data.
- `vague-not-working.6` (minor) The settings or about screen shows version and build number.
- `vague-not-working.7` (minor) Source maps or symbol files are uploaded, so crash reports are readable.

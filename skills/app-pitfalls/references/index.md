# Catalog index

<!-- Generated file. Do not edit by hand; counts are overwritten on every refresh. -->

**53 patterns, 440 code checks** (107 of them marked minor). Each check has a permanent id, so a checkup can be scored and compared with a later one.

The broader survey screened **46,387 distinct 1–3 star reviews** across 3,058 apps. [Phrase counts](#review-phrases) cover that set. The table below uses a smaller, separately classified subset and public issue trackers.

- **User reviews** cover 1,688 App Store reviews classified as malfunctions, from 440 apps in 6 countries (BR, ES, FR, JP, KR, US), posted 2026-11-02 to 2026-11-30. This subset overlaps the broader survey.
- **Developer bug reports** cover 10,700 bug-labelled issues closed as completed across 34 public repositories from 2013-09-22 to 2026-12-25. 4,009 link to a merged pull request. A completed issue alone cannot establish that a fix shipped.

Each cell gives a share, item count and number of distinct apps or repositories. A row can match multiple patterns. Use the two columns separately to choose tests. They do not estimate the risk in any particular app.

Automatic rules on summaries and issue titles left 334 classified reviews and 4,129 issues unmatched. Both denominators keep these items. The charts favor large iOS apps and public trackers favor open-source clients. A dash means no detected matches. The two rankings can miss different things.

## All patterns

Ordered by the larger of the two shares.

| # | Pattern | User reviews | Developer bug reports | Checks | What it looks like | Details |
|---|---|---|---|---|---|---|
| 1 | `crash-freeze` Crashes or freezes during use | 8% (143, 99 apps) | 10% (1108, 34 repos) | 10 | Dies or locks up mid-task: at checkout, when opening one tab, with long lists, on return from background. | [Stability and speed](stability.md#crash-freeze) |
| 2 | `login-fails` Login fails with correct credentials | 9% (155, 75 apps) | 3% (321, 31 repos) | 9 | "I can't log in" — right password, still rejected, or the login screen never finishes. | [Getting in](access.md#login-fails) |
| 3 | `media-playback` Playback, streaming, and calls break | 3% (53, 21 apps) | 7% (771, 27 repos) | 9 | Video buffers or stops, audio dies in the background, offline downloads will not play, calls drop. | [Connected devices and media](connected.md#media-playback) |
| 4 | `upload-download` Uploads and downloads fail or stall | <1% (16, 14 apps) | 7% (715, 31 repos) | 9 | A photo or video upload stops when the screen locks, large files time out, the file arrives renamed, downscaled, or not at all. | [Data people trust the app with](data.md#upload-download) |
| 5 | `layout-input` Broken layout and input fields | 3% (55, 43 apps) | 6% (669, 33 repos) | 10 | Button off-screen, keyboard covers the field, paste blocked, date picker unusable, large-text or screen-reader users stuck. | [Interface and interruptions](interface.md#layout-input) |
| 6 | `device-compat` Dropped or unsupported devices | 2% (40, 29 apps) | 6% (630, 34 repos) | 7 | New version stops working on older phones, or the app ignores tablets, foldables, new models, or car displays. | [Updates and devices](updates.md#device-compat) |
| 7 | `wont-open` App will not open | 6% (97, 52 apps) | <1% (86, 26 repos) | 9 | Closes at launch, sits on the splash screen, or shows a blank page. | [Stability and speed](stability.md#wont-open) |
| 8 | `stale-wrong-data` Shows stale or wrong information | 6% (93, 59 apps) | 4% (459, 34 repos) | 10 | Balance, order status, tracking, or device state does not match reality or lags behind it. | [Data people trust the app with](data.md#stale-wrong-data) |
| 9 | `broke-after-update` Broke right after an update | 5% (91, 58 apps) | <1% (19, 11 repos) | 8 | "It worked until the update." Crash, lost login, or a dead feature that appears with a new version. | [Updates and devices](updates.md#broke-after-update) |
| 10 | `slow-heavy` Slow, heavy, drains the phone | 5% (84, 60 apps) | 1% (151, 31 repos) | 9 | Every tap waits. Phone heats up or the battery drops. | [Stability and speed](stability.md#slow-heavy) |
| 11 | `os-integrations` Widgets, share sheet, shortcuts, autofill, car and watch | <1% (7, 7 apps) | 5% (510, 34 repos) | 8 | The parts of the app that live outside the app stop working: home-screen widget, share target, Siri or app shortcuts, autofill, quick-settings tile, car or watch screen. | [The platform around the app](platform.md#os-integrations) |
| 12 | `notifications` Notifications missing, late, repeated, or stuck | 3% (51, 38 apps) | 4% (453, 31 repos) | 9 | Alerts stop after an update, arrive twice or late, will not clear, or cannot be turned off. | [Data people trust the app with](data.md#notifications) |
| 13 | `rewards-coupons` Coupons, points, and rewards do not apply | 4% (67, 47 apps) | <1% (42, 13 repos) | 9 | Discount code refused, points not credited, gift card will not load, promised reward missing. | [Money](money.md#rewards-coupons) |
| 14 | `device-connection` Paired device will not connect or respond | 4% (65, 27 apps) | 1% (102, 22 repos) | 9 | Camera, car, lock, watch, or appliance shows offline, pairs and drops, or acts on a delay. | [Connected devices and media](connected.md#device-connection) |
| 15 | `server-network` Server errors, outages, and peak-time collapse | 4% (62, 42 apps) | 3% (346, 31 repos) | 13 | "Network error" while other apps work. Down for maintenance. Falls over when everyone arrives at once. | [Stability and speed](stability.md#server-network) |
| 16 | `ads-interruptions` Ads and prompts that block the app | 4% (62, 42 apps) | <1% (63, 21 repos) | 7 | Ad with no close button, ads in a paid tier, or repeated "rate us" and "enable notifications" pop-ups. | [Interface and interruptions](interface.md#ads-interruptions) |
| 17 | `redesign-regression` Update removed or buried something people used | 4% (61, 37 apps) | <1% (7, 6 repos) | 6 | "Bring back the old version." A redesign hides a daily action or drops a feature. | [Interface and interruptions](interface.md#redesign-regression) |
| 18 | `payment-fails` Payment fails | 3% (56, 38 apps) | <1% (9, 3 repos) | 10 | Card rejected, wallet will not add, checkout errors, top-up or withdrawal does nothing. | [Money](money.md#payment-fails) |
| 19 | `support-unreachable` No way to reach a human | 3% (51, 42 apps) | 1% (127, 30 repos) | 6 | Something broke and there is no chat, no reply, or only a bot. Often the second half of another complaint. | [Not a code bug, still your rating](beyond.md#support-unreachable) |
| 20 | `service-ops` The service failed and the app took the blame | 3% (50, 25 apps) | <1% (23, 14 repos) | 8 | Order never arrived, wrong item, cold food. The one-star review still lands on the app. | [Not a code bug, still your rating](beyond.md#service-ops) |
| 21 | `location-address` Address, map, and location errors | 3% (48, 29 apps) | 3% (318, 29 repos) | 8 | Pin lands in the wrong place, address cannot be edited, nearby results are not nearby. | [Data people trust the app with](data.md#location-address) |
| 22 | `vague-not-working` "It just doesn't work" | 3% (49, 34 apps) | <1% (2, 1 repo) | 7 | No detail at all. The reviewer could not say what failed, which means you cannot tell either without your own logs. | [Stability and speed](stability.md#vague-not-working) |
| 23 | `cancel-refund` Cannot cancel, refund, or leave | 2% (43, 32 apps) | <1% (67, 20 repos) | 11 | No cancel button, refund stuck, account or data deletion needs a phone call. | [Money](money.md#cancel-refund) |
| 24 | `core-task-blocked` The one job the app has does not complete | 2% (43, 22 apps) | <1% (3, 2 repos) | 10 | Cannot place the order, book the seat, check in, or send the message. Everything else works, the main action does not. | [Stability and speed](stability.md#core-task-blocked) |
| 25 | `data-lost` Saved things disappear | 2% (41, 33 apps) | 2% (200, 32 repos) | 9 | Favorites, tickets, playlists, drafts, or history gone after an update, reinstall, or account switch. | [Data people trust the app with](data.md#data-lost) |
| 26 | `logged-out` Keeps logging people out | 2% (41, 30 apps) | <1% (46, 20 repos) | 9 | "I have to log in every time." Sessions drop on open, on update, or in the middle of a purchase. | [Getting in](access.md#logged-out) |
| 27 | `i18n-rtl-ime` Breaks in other languages | <1% (10, 7 apps) | 2% (235, 31 repos) | 10 | Right-to-left text misplaced, untranslated or mixed strings, wrong plurals and dates, text cut off in longer languages, Japanese or Korean input confirming the wrong thing. | [The platform around the app](platform.md#i18n-rtl-ime) |
| 28 | `forced-update-loop` Forced-update wall with no way through | 2% (36, 12 apps) | <1% (9, 7 repos) | 9 | App demands an update, the store has none (or the phone cannot install it), and the app will not open. | [Updates and devices](updates.md#forced-update-loop) |
| 29 | `signup-blocked` Cannot sign up | 2% (34, 32 apps) | <1% (49, 18 repos) | 7 | Registration never completes, rejects valid details, or says the account already exists. | [Getting in](access.md#signup-blocked) |
| 30 | `sync-fails` Sync between devices or servers breaks | <1% (8, 7 apps) | 2% (204, 28 repos) | 8 | Changes do not reach the other device, a sync creates conflicts or wipes one side, background sync silently stops. | [Data people trust the app with](data.md#sync-fails) |
| 31 | `confusing-ui` Confusing or cluttered interface | 2% (30, 27 apps) | <1% (15, 9 repos) | 8 | People cannot find the basic action, or a confusing screen makes them do the wrong thing. | [Interface and interruptions](interface.md#confusing-ui) |
| 32 | `paid-not-delivered` Paid, but nothing to show for it | 2% (29, 25 apps) | <1% (8, 6 repos) | 10 | Charged and no order, no premium, no balance change. Or charged twice. | [Money](money.md#paid-not-delivered) |
| 33 | `identity-check` Identity or biometric check fails | 2% (26, 18 apps) | <1% (41, 7 repos) | 6 | ID photo, face scan, or passkey step fails with valid documents and blocks everything behind it. | [Getting in](access.md#identity-check) |
| 34 | `verification-code` Verification code never arrives or is rejected | 1% (23, 16 apps) | <1% (16, 9 repos) | 8 | SMS or email code does not come, expires at once, or is refused; two-factor prompts repeat. | [Getting in](access.md#verification-code) |
| 35 | `search-results` Search returns the wrong set | <1% (13, 9 apps) | 1% (136, 29 repos) | 7 | A slow response replaces newer results, or filters from the old search hide the right items. | [State that should hold](state.md#search-results) |
| 36 | `accessibility` Accessibility failures | <1% (8, 8 apps) | 1% (139, 22 repos) | 10 | Screen reader cannot reach or announce a control, focus is invisible, touch targets are too small, system text size is ignored. | [The platform around the app](platform.md#accessibility) |
| 37 | `dark-mode` Dark mode and theme mistakes | <1% (1, 1 app) | 1% (141, 31 repos) | 8 | Dark text on a dark background, an icon that stays black, a status bar that does not follow the theme. | [The platform around the app](platform.md#dark-mode) |
| 38 | `duplicate-actions` Things happen twice | <1% (10, 9 apps) | 1% (119, 27 repos) | 8 | One tap sends two messages, a sync creates two copies, an item shows up twice in a list. | [State that should hold](state.md#duplicate-actions) |
| 39 | `links-navigation` Links and back navigation go to the wrong place | <1% (6, 6 apps) | 1% (121, 30 repos) | 10 | Shared link opens "not found", back button jumps home, a link forces the in-app browser. | [Interface and interruptions](interface.md#links-navigation) |
| 40 | `account-blocked` Account blocked with no explanation | <1% (16, 15 apps) | <1% (2, 2 repos) | 5 | Account restricted or locked, no reason shown, no working way to appeal. | [Getting in](access.md#account-blocked) |
| 41 | `password-reset` Password reset does not work | <1% (16, 12 apps) | <1% (1, 1 repo) | 6 | Reset link or code fails, so a locked-out user stays locked out. | [Getting in](access.md#password-reset) |
| 42 | `privacy-permission-leaks` Shows or keeps what it should not | <1% (4, 4 apps) | <1% (99, 23 repos) | 10 | A new member sees old messages, a hidden field reveals its length, "clear data" leaves data behind, a blocked or filtered item still appears, a role can do what it should not. | [Rules the app must enforce](rules.md#privacy-permission-leaks) |
| 43 | `empty-loading-states` Wrong empty, loading, and error states | <1% (4, 4 apps) | <1% (94, 24 repos) | 8 | "Nothing here" flashes before the content, a spinner and an empty message show together, "load more" stays after the end, a raw technical error appears. | [State that should hold](state.md#empty-loading-states) |
| 44 | `login-loop` Login loop | <1% (13, 8 apps) | <1% (4, 3 repos) | 6 | Signs in, gets sent back to the sign-in screen, again and again. Often after an external or government login redirect. | [Getting in](access.md#login-loop) |
| 45 | `settings-not-kept` A setting is ignored or switches itself back | <1% (12, 11 apps) | <1% (54, 23 repos) | 8 | The user turns something off and it comes back on, or the option is saved and the app behaves as if it was not. | [State that should hold](state.md#settings-not-kept) |
| 46 | `input-validation` Limits and validation are off by one or missing | <1% (6, 5 apps) | <1% (58, 20 repos) | 10 | A valid value is rejected, an invalid one is accepted, a limit from the server is ignored, a leading zero disappears. | [Rules the app must enforce](rules.md#input-validation) |
| 47 | `time-zone` Appointments shift to another day | <1% (4, 4 apps) | <1% (49, 15 repos) | 7 | A reminder arrives twice, an all-day event moves, or a booking changes time after travel. | [Rules the app must enforce](rules.md#time-zone) |
| 48 | `scroll-state-lost` Scroll position, filter, or typed text resets | <1% (3, 3 apps) | <1% (39, 17 repos) | 7 | Open a photo or a detail, rotate the phone, or get a background refresh, and the list jumps to the top or the search and filter are gone. | [State that should hold](state.md#scroll-state-lost) |
| 49 | `bars-wrong-screen` Bottom bar, toolbar, or floating button on the wrong screen | <1% (3, 3 apps) | <1% (21, 17 repos) | 8 | The tab bar stays on a detail or full-screen page, vanishes from a main one, covers the last row or a button, or rides up over the keyboard. | [Interface and interruptions](interface.md#bars-wrong-screen) |
| 50 | `platform-parity` Works on one platform, not the other | <1% (3, 2 apps) | <1% (20, 8 repos) | 6 | The web shows it and the app does not, iOS can and Android cannot, two clients disagree about the same data. | [The platform around the app](platform.md#platform-parity) |
| 51 | `account-switch` The previous account is still on screen | <1% (2, 2 apps) | <1% (25, 13 repos) | 7 | A delayed response, widget, or notification crosses accounts on a shared device. | [Getting in](access.md#account-switch) |
| 52 | `permission-denied` The app gets stuck after a permission changes | <1% (1, 1 app) | <1% (22, 14 repos) | 7 | Declining camera, location, file or photo access blocks the task even after a new choice. | [The platform around the app](platform.md#permission-denied) |
| 53 | `draft-recovery` An unfinished edit disappears or returns after sending | – | <1% (23, 8 repos) | 7 | The app loses work when interrupted or restores a draft that was already sent. | [State that should hold](state.md#draft-recovery) |

## Review phrases

An independent phrase pass covered 46,387 low-rated reviews from 3,058 apps between 2026-10-29 and 2026-12-24. Rules for 6 languages found at least one phrase in 4,546 reviews. A mention can be neutral, negated or unrelated. One text can mention several topics. Never add this count to the classified review subset.

| Topic | Reviews with a phrase | Distinct apps |
|---|---:|---:|
| `crash-freeze` | 1,115 | 532 |
| `notifications` | 932 | 482 |
| `broke-after-update` | 912 | 404 |
| `login-fails` | 659 | 382 |
| `wont-open` | 474 | 226 |
| `slow-heavy` | 362 | 241 |
| `logged-out` | 143 | 103 |
| `verification-code` | 94 | 78 |
| `empty-loading-states` | 90 | 65 |
| `sync-fails` | 72 | 47 |
| `data-lost` | 62 | 48 |
| `paid-not-delivered` | 52 | 50 |

## By app type (user reviews only)

Top patterns among the malfunction reviews of each kind of app. Use this to order a checklist for a specific product.

**Shopping and commerce** (162 reviews): `rewards-coupons` 33 (20%), `service-ops` 20 (12%), `cancel-refund` 14 (9%), `crash-freeze` 10 (6%), `broke-after-update` 10 (6%), `slow-heavy` 10 (6%)

**Banking, payments, and fintech** (178 reviews): `payment-fails` 36 (20%), `login-fails` 26 (15%), `rewards-coupons` 14 (8%), `paid-not-delivered` 12 (7%), `slow-heavy` 12 (7%), `stale-wrong-data` 11 (6%)

**Travel, transport, and vehicles** (134 reviews): `location-address` 22 (16%), `device-connection` 16 (12%), `core-task-blocked` 11 (8%), `stale-wrong-data` 9 (7%), `login-fails` 7 (5%), `support-unreachable` 7 (5%)

**Food and delivery** (90 reviews): `service-ops` 25 (28%), `stale-wrong-data` 16 (18%), `location-address` 11 (12%), `cancel-refund` 8 (9%), `core-task-blocked` 8 (9%), `rewards-coupons` 8 (9%)

**Media, streaming, and games** (149 reviews): `media-playback` 36 (24%), `ads-interruptions` 17 (11%), `crash-freeze` 12 (8%), `broke-after-update` 8 (5%), `server-network` 7 (5%), `wont-open` 4 (3%)

**Health and fitness** (51 reviews): `stale-wrong-data` 9 (18%), `data-lost` 8 (16%), `crash-freeze` 5 (10%), `sync-fails` 4 (8%), `ads-interruptions` 3 (6%), `notifications` 3 (6%)

**Smart home, cameras, and security** (76 reviews): `device-connection` 33 (43%), `server-network` 10 (13%), `crash-freeze` 9 (12%), `slow-heavy` 8 (10%), `login-fails` 5 (7%), `notifications` 4 (5%)

Too few reviews to rank separately: Government and public services (28), Telecom and carriers (36). Use the overall order for these.

## Where the bug reports come from

Public issue trackers on GitHub, read through the GitHub API: `AntennaPod/AntennaPod`, `Automattic/pocket-casts-android`, `Automattic/pocket-casts-ios`, `Expensify/App`, `FossifyOrg/Calendar`, `FossifyOrg/Gallery`, `ReadYouApp/ReadYou`, `RocketChat/Rocket.Chat.ReactNative`, `ankidroid/Anki-Android`, `bitwarden/android`, `bitwarden/ios`, `bluesky-social/social-app`, `duckduckgo/Android`, `element-hq/element-x-android`, `element-hq/element-x-ios`, `home-assistant/android`, `home-assistant/iOS`, `jellyfin/Swiftfin`, `jellyfin/jellyfin-android`, `mastodon/mastodon-ios`, `mozilla-mobile/firefox-ios`, `nextcloud/android`, `nextcloud/ios`, `nextcloud/talk-ios`, `openhab/openhab-android`, `organicmaps/organicmaps`, `owncloud/android`, `streetcomplete/StreetComplete`, `tutao/tutanota`, `woocommerce/woocommerce-android`, `woocommerce/woocommerce-ios`, `wordpress-mobile/WordPress-Android`, `wordpress-mobile/WordPress-iOS`, `zotero/zotero-ios`.
The survey sampled up to 500 recently updated, closed bug reports per repository. Only those marked completed entered the sample. Title filters excluded 225 items (broken-website reports, build problems, feature requests).

## How the catalog has grown

| Date | Patterns | Checks | User reviews | Developer bug reports |
|---|---|---|---|---|
| 2026-11-22 | 47 | 199 | 1,020 | 1,248 |
| 2026-11-23 | 48 | 403 | 1,360 | 1,248 |
| 2026-12-26 | 53 | 440 | 1,688 | 10,700 |

## Files

- [access.md](access.md): Getting in. `login-fails`, `login-loop`, `logged-out`, `verification-code`, `password-reset`, `signup-blocked`, `identity-check`, `account-blocked`, `account-switch`
- [updates.md](updates.md): Updates and devices. `forced-update-loop`, `broke-after-update`, `device-compat`
- [stability.md](stability.md): Stability and speed. `wont-open`, `crash-freeze`, `slow-heavy`, `server-network`, `core-task-blocked`, `vague-not-working`
- [money.md](money.md): Money. `payment-fails`, `paid-not-delivered`, `rewards-coupons`, `cancel-refund`
- [data.md](data.md): Data people trust the app with. `data-lost`, `stale-wrong-data`, `location-address`, `notifications`, `upload-download`, `sync-fails`
- [interface.md](interface.md): Interface and interruptions. `redesign-regression`, `confusing-ui`, `layout-input`, `ads-interruptions`, `links-navigation`, `bars-wrong-screen`
- [connected.md](connected.md): Connected devices and media. `device-connection`, `media-playback`
- [beyond.md](beyond.md): Not a code bug, still your rating. `service-ops`, `support-unreachable`
- [state.md](state.md): State that should hold. `scroll-state-lost`, `duplicate-actions`, `empty-loading-states`, `settings-not-kept`, `search-results`, `draft-recovery`
- [platform.md](platform.md): The platform around the app. `i18n-rtl-ime`, `dark-mode`, `accessibility`, `os-integrations`, `platform-parity`, `permission-denied`
- [rules.md](rules.md): Rules the app must enforce. `input-validation`, `privacy-permission-leaks`, `time-zone`
- [timeouts.md](timeouts.md): a method, not a pattern file. How to set a timeout from measured response time and the regions served.

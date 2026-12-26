# Data people trust the app with

Saved content, freshness, location, notifications. Frequencies are in [index.md](index.md).
The causes and checks below are engineering guidance. They were not derived from the reviews, which only show the symptom.

Contents: [data-lost](#data-lost) · [stale-wrong-data](#stale-wrong-data) · [location-address](#location-address) · [notifications](#notifications) · [upload-download](#upload-download) · [sync-fails](#sync-fails)

## data-lost

**Saved things disappear.** Favorites, tickets, playlists, drafts, history.

Usual causes
- The data lives on the device only and is wiped by reinstall, sign-out, an update, or OS storage cleanup (anything in a cache directory can vanish).
- A migration drops or fails to carry a table or field.
- Two devices sync and the older copy overwrites the newer.
- A draft exists only in memory. A dropped connection or a background kill erases it.
- The screen says "saved" before the server confirmed, and the request then failed.
- Data is stored without the user ID, so switching accounts shows or loses the wrong set.

Decide before you build
- For each thing a user creates: device-only or synced. If device-only, say so in the product.
- The rule when two edits conflict.
- Drafts save as the user types.

Check in the code
- `data-lost.1` Each user-created item is written to durable storage (documents or the server), never only to a cache directory or memory.
- `data-lost.2` A failed save is visible and retried, not dropped.
- `data-lost.3` Form drafts persist on change and are restored on return.
- `data-lost.4` Local data is keyed by user.
- `data-lost.5` Sync compares versions or timestamps before overwriting.
- `data-lost.6` Destructive actions confirm and name what will be lost.
- `data-lost.7` Sign-out warns when there are local changes that have not reached the server.
- `data-lost.8` (minor) Deleted items are recoverable for a period, where the product allows.
- `data-lost.9` (minor) Autosave shows when the last save happened.

Try it
- Create something offline and kill the app.
- Edit the same item on two devices.
- Type a long message, background the app for ten minutes, return.
- Sign out and in. Update over the previous version.

## stale-wrong-data

**Shows stale or wrong information.** Balances, order status, tracking, device state.

Usual causes
- Nothing refetches after a change, or after the app returns from the background.
- A cache or CDN serves an old API response.
- A read right after a write hits a replica that has not caught up.
- Live updates were missed while the app was in the background and nothing resyncs.
- The client computes a total the server computes differently.
- Dates and numbers are formatted or compared in the wrong time zone or locale.
- Third-party data (opening hours, stock, arrival times) is out of date and shown as fact.

Decide before you build
- For each screen: how fresh the data must be. Where it is not live, show when it was updated.
- Money figures always come from the server.

Check in the code
- `stale-wrong-data.1` Refetch when the app comes to the foreground and after each mutation.
- `stale-wrong-data.2` Cache lifetimes. Personal API responses are not cached by shared caches.
- `stale-wrong-data.3` A live connection resyncs after reconnecting.
- `stale-wrong-data.4` Timestamps are stored in UTC and converted for display.
- `stale-wrong-data.5` Estimates are shown as estimates, with a range.
- `stale-wrong-data.6` An optimistic update is rolled back visibly when the server rejects it.
- `stale-wrong-data.7` Lists use stable ids as keys, so a refresh cannot show one item's content in another row.
- `stale-wrong-data.8` Paging copes with items added or removed between pages.
- `stale-wrong-data.9` (minor) Counts and badges come from the same source as the lists they describe.
- `stale-wrong-data.10` (minor) Relative times ("5 minutes ago") update while the screen stays open.

Try it
- Change data on another device, then bring the app back from the background.
- Pay, then look at the balance at once.
- Change the phone's time zone.
- Leave the app open overnight and look at the first screen.

## location-address

**Address, map, and location errors.** Mostly a delivery and transport problem.

Usual causes
- Geocoding picks the wrong match: new buildings, unit numbers, similar street names.
- The pin and the written address disagree, and the courier follows the pin.
- Autofill overwrites what the user typed, or the field cannot be edited afterwards.
- Location is approximate (the user chose that), indoors, or a stale last-known fix.
- The delivery zone is a circle when the real boundary is not.
- Latitude and longitude are swapped somewhere.

Decide before you build
- The written address is the truth. The pin is adjustable and confirmed by the user.
- What the app does with approximate or denied location.
- Who keeps zone and address data current.

Check in the code
- `location-address.1` The user can edit an autofilled address and move the pin, and both are saved together.
- `location-address.2` Denied and approximate permission states have their own handling.
- `location-address.3` "Nearby" sorts by a fresh location.
- `location-address.4` The delivery-area check runs on the server.
- `location-address.5` Location is requested when the feature is used, and there is a path forward when it is refused.
- `location-address.6` A stored address keeps the user's own text next to any normalized form.
- `location-address.7` (minor) Distances and units follow the user's locale.
- `location-address.8` (minor) The permission text names the feature it is for.

Try it
- Deny location. Grant approximate only.
- An address in a new development and one with a unit number.
- Move the pin, then edit the text.
- Search for another city than the one you are in.

## notifications

**Notifications missing, late, repeated, or stuck.**

Usual causes
- The push token is not re-registered after an update, reinstall, or device restore.
- One token column per user, so only the last device receives.
- The token is not removed at sign-out, so notifications keep arriving for the previous account.
- A send is retried without deduplication and arrives twice.
- Signing keys or certificates expire, or production points at the sandbox service.
- The badge count is never reset.
- Permission is asked at first launch, declined, and never offered again in context.
- All or nothing: with no per-category setting, people turn everything off.
- Tapping a notification opens the app but the content is not loaded.

Decide before you build
- Categories with separate switches.
- When to ask for permission: after the user has seen why.
- Which messages are transactional and which are marketing. Marketing needs consent in many places.

Check in the code
- `notifications.1` Token registration on each launch and on token refresh, stored per device.
- `notifications.2` The push token is removed from the server at sign-out.
- `notifications.3` An idempotency key on sends.
- `notifications.4` The tap handler loads its content from a cold start.
- `notifications.5` Notification categories have separate switches, and the badge count resets when items are read.
- `notifications.6` Opening a notification about something deleted or no longer accessible leads to a sensible screen.
- `notifications.7` Marketing notifications check consent on the server before sending.
- `notifications.8` (minor) Scheduled notifications respect the user's time zone and quiet hours.
- `notifications.9` (minor) The app's own explanation comes before the system permission prompt.

Try it
- Sign out, then send a push.
- Two devices on one account.
- Update the app, then send a push.
- Tap a notification with the app killed.
- Decline permission, then look for the way to turn it on later.

## upload-download

**Uploads and downloads fail or stall.** Common in developer bug reports for any app that handles photos, video, or files.

Usual causes
- The transfer runs in the foreground only, so locking the screen or switching apps stops it.
- Large files are sent in one request and hit a timeout or a memory limit.
- A failed transfer is dropped instead of queued, and the item disappears from the list.
- The file is changed on the way without telling the user: renamed, downscaled, stripped of metadata, converted.
- Temporary copies are never deleted and fill the device.
- The picker returns several files, a paired file (photo plus video), or a cloud file that is not on the device yet, and the code expects one local file.

Decide before you build
- Background transfer from the start for anything larger than a photo.
- Resumable or chunked upload above a size you choose.
- What the user sees for each item: queued, sending, failed with retry, done.
- Whether the original is kept as is, and if not, the user is told.

Check in the code
- `upload-download.1` Uploads use the platform's background transfer facility and survive the app being suspended.
- `upload-download.2` A failed item stays in a visible queue with a retry.
- `upload-download.3` File name, type, dates, and size after upload match the source, or the change is deliberate.
- `upload-download.4` Temporary files are removed on success and on failure.
- `upload-download.5` The picker result handles multiple files and files that must be downloaded first.
- `upload-download.6` File type and size are validated on the server, not only in the picker.
- `upload-download.7` A cancelled upload leaves no partial record or orphan file on the server.
- `upload-download.8` (minor) Progress is shown per file.
- `upload-download.9` (minor) Images are resized or compressed to a stated maximum before upload.

Try it
- Start a large upload, lock the phone for five minutes.
- Upload on a weak connection and switch from Wi-Fi to mobile data midway.
- Upload ten files at once, including a video and a photo taken in the last minute.
- Fail an upload, then find it and retry it.
- Check storage use before and after fifty uploads.

Seen in real fixes
- The upload sheet stayed open after the upload finished: [nextcloud/ios#4043](https://github.com/nextcloud/ios/issues/4043).
- A file chooser kept only one file when several were selected: [home-assistant/android#7548](https://github.com/home-assistant/android/issues/7548).

## sync-fails

**Sync between devices or servers breaks.**

Usual causes
- A change made and undone before the next sync is sent as two conflicting operations.
- Two devices edit the same thing and the merge keeps the older one, or both.
- Data synced to a second device depends on something local to the first (a server choice, a key, a file path).
- Sync fails against an unreachable or self-hosted server and reports nothing.
- Encryption keys or backups are created twice during sign-in and one overwrites the other.

Decide before you build
- What is synced and what stays on the device, said plainly in the product.
- The merge rule for each kind of data.
- How the user learns that sync is failing, and since when.

Check in the code
- `sync-fails.1` The queue of pending changes collapses opposite operations on the same item.
- `sync-fails.2` Each synced record carries what another device needs to use it.
- `sync-fails.3` Sync errors reach a visible status with the time of the last success.
- `sync-fails.4` Key and backup creation is guarded against running twice.
- `sync-fails.5` Each synced record has a version or updated-at value the merge compares.
- `sync-fails.6` Deletions are synced as deletions, so a deleted item does not come back from another device.
- `sync-fails.7` (minor) A manual "sync now" control exists and reports its result.
- `sync-fails.8` (minor) Large syncs wait for an unmetered connection unless the user allowed otherwise.

Try it
- Add and remove the same item offline, then sync.
- Edit the same item on two devices while both are offline, then bring both online.
- Set up a second device from sync alone and use every synced item.
- Point the app at an unreachable server and read what it says.

Seen in real fixes
- An item both added and removed before a sync left the queue in a wrong state: [AntennaPod#7570](https://github.com/AntennaPod/AntennaPod/issues/7570).
- A shortcut synced to a second device failed because it referred to a server only the first device knew: [home-assistant/iOS#5504](https://github.com/home-assistant/iOS/issues/5504).

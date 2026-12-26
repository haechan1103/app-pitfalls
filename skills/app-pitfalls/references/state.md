# State that should hold

What the screen should remember and what should happen exactly once. Frequencies are in [index.md](index.md).
These patterns come mostly from developer bug reports: users rarely write a review about them, and they notice every one.
The causes and checks below are engineering guidance. "Seen in real fixes" links to public issues where a project found and fixed the problem.

Contents: [scroll-state-lost](#scroll-state-lost) · [duplicate-actions](#duplicate-actions) · [settings-not-kept](#settings-not-kept) · [empty-loading-states](#empty-loading-states) · [search-results](#search-results) · [draft-recovery](#draft-recovery)

## scroll-state-lost

**Scroll position, filter, or typed text resets.** Open a photo or a detail, rotate the phone, or get a background refresh, and the list is back at the top.

Usual causes
- A data refresh replaces the whole list, so the view rebuilds from row one.
- Returning from a detail screen recreates the list screen and nothing saved its position, filter, or search text.
- A background event (download finished, new items arrived) re-renders the screen the user is in the middle of.
- Rotation or a theme change recreates the screen and local state was never saved.
- New items are inserted above what the user is reading and push it away.

Decide before you build
- For each list: what survives leaving and coming back (position, filter, sort, search text, selection).
- Where new items go while the user is reading: a "new items" marker, not a jump.

Check in the code
- `scroll-state-lost.1` List updates are applied as changes to existing rows (stable keys or ids), not as a full replacement.
- `scroll-state-lost.2` Scroll position and filter state live outside the screen component, or are saved and restored.
- `scroll-state-lost.3` Background refresh does not reset a screen the user is interacting with.
- `scroll-state-lost.4` State survives rotation and process death.
- `scroll-state-lost.5` Returning to an endless list restores the pages that were loaded, not only the scroll offset.
- `scroll-state-lost.6` (minor) Each tab remembers its own scroll position.
- `scroll-state-lost.7` (minor) Long lists offer a way back to the top or to new items.

Try it
- Scroll far down, open an item, go back.
- Scroll far down, rotate, then background and reopen the app.
- Type a search, tap a result, go back.
- Leave a list open while new data arrives.

Seen in real fixes
- A list jumped to the top on every data update: [home-assistant/iOS#701](https://github.com/home-assistant/iOS/issues/701).
- Image zoom reset when a background download finished: [nextcloud/ios#4251](https://github.com/nextcloud/ios/issues/4251).
- Expanding one card scrolled the page to the top: [WordPress-Android#20523](https://github.com/wordpress-mobile/WordPress-Android/issues/20523).

## duplicate-actions

**Things happen twice.** One tap sends two messages, a sync makes two copies, an item is listed twice.

Usual causes
- The button stays active while the request is in flight, and a second tap sends it again.
- A retry after a timeout repeats a request the server already processed.
- Sync or pagination merges lists without a stable unique id, so the same item arrives by two routes.
- Reinstalling or signing in again registers the device or account a second time.
- An event handler is attached twice.

Decide before you build
- Every create action carries an id generated on the client, and the server treats a repeat as the same action.
- The unique key for each kind of item, written down, including what to do when the source has no id.

Check in the code
- `duplicate-actions.1` Submit controls disable while pending.
- `duplicate-actions.2` Create requests include an idempotency key or client-generated id.
- `duplicate-actions.3` Merging pages or sync results dedupes on that key.
- `duplicate-actions.4` Device registration updates an existing record.
- `duplicate-actions.5` Unique constraints in the database back up the guards in the client.
- `duplicate-actions.6` Webhooks and background jobs give the same result when they run twice.
- `duplicate-actions.7` (minor) Analytics and log events fire once per action.
- `duplicate-actions.8` (minor) One event produces one push or email, deduplicated by event id.

Try it
- Tap send or save five times quickly.
- Cut the network right after tapping, then retry.
- Reinstall the app and sign in again, then look for a second device or account record.
- Sync the same account from two devices at once.

Seen in real fixes
- Fast taps on send produced duplicate messages: [bluesky-social/social-app#11501](https://github.com/bluesky-social/social-app/issues/11501).
- The same episode appeared twice until items were matched on id, media URL, or title: [AntennaPod#3275](https://github.com/AntennaPod/AntennaPod/issues/3275).
- Deleting and reinstalling the app created a second device entry: [home-assistant/iOS#819](https://github.com/home-assistant/iOS/issues/819).

## settings-not-kept

**A setting is ignored or switches itself back.**

Usual causes
- The setting is saved, and one code path reads a default or a cached copy.
- The write is asynchronous and the screen closes first.
- A sync or migration overwrites the local choice with an older value.
- Code turns a feature off on an error and never tells the user or turns it back on.
- A second, platform-level switch (system permission, battery saver) overrides the in-app one and the app shows only its own.

Decide before you build
- One place that owns each setting, and every reader goes through it.
- When the app changes a setting by itself, it says so.

Check in the code
- `settings-not-kept.1` Settings are read from a single source, not copied into several components at start.
- `settings-not-kept.2` The settings screen confirms the write before it shows the new value as saved.
- `settings-not-kept.3` Sync merges settings per field with timestamps.
- `settings-not-kept.4` No code changes a user's setting without telling the user.
- `settings-not-kept.5` Each setting is stored per account or per device on purpose, matching whether it should follow the user.
- `settings-not-kept.6` Default values are defined in one place.
- `settings-not-kept.7` (minor) A setting shows its effective value when a system setting overrides it.
- `settings-not-kept.8` (minor) Resetting to defaults asks first.

Try it
- Change each setting, kill the app at once, reopen.
- Change a setting on one device and open another.
- Change a setting, update the app, check it again.
- Deny the matching system permission and see what the in-app switch shows.

Seen in real fixes
- Sensors were being disabled without any user input: [home-assistant/iOS#5261](https://github.com/home-assistant/iOS/issues/5261).
- Connection URL fields did not store what the user typed: [home-assistant/iOS#717](https://github.com/home-assistant/iOS/issues/717).

## empty-loading-states

**Wrong empty, loading, and error states.** "Nothing here" flashes before the content, a spinner and an empty message show together, "load more" stays after the end.

Usual causes
- "Loading" and "loaded with zero items" are the same state in the code.
- Paging does not know it reached the end.
- An error is shown as raw technical text, or replaces the whole screen for a failure in one part.
- A cached result and a fresh request disagree for a moment and both render.

Decide before you build
- Four states for every list and detail: loading, loaded, empty, failed. Each has its own design.
- What an empty state tells the user to do next.

Check in the code
- `empty-loading-states.1` State is a single value with those cases, not a set of booleans that can combine.
- `empty-loading-states.2` The empty message renders only after a completed load.
- `empty-loading-states.3` The paging control hides when the server says there is no more.
- `empty-loading-states.4` A failed part of a screen fails by itself, with a retry.
- `empty-loading-states.5` Content already on screen stays visible while refreshing, with an indicator, instead of going blank.
- `empty-loading-states.6` (minor) Placeholders have the size of the content they stand for, so the layout does not jump.
- `empty-loading-states.7` (minor) An empty search result suggests a next step.
- `empty-loading-states.8` (minor) Every error state has a retry control.

Try it
- A new account with no data, on every tab.
- A slow network: watch what appears in the first two seconds.
- Scroll to the true end of a list.
- Fail one request on a screen that makes several.

Seen in real fixes
- "No shares yet" appeared for a moment before the shares loaded: [nextcloud/ios#3924](https://github.com/nextcloud/ios/issues/3924).
- "Load more results" stayed visible after results ran out: [nextcloud/ios#4454](https://github.com/nextcloud/ios/issues/4454).
- "Load missing posts" appeared when nothing was missing: [mastodon/mastodon-ios#1288](https://github.com/mastodon/mastodon-ios/issues/1288).

## search-results

**The screen answers the previous search.** A quick edit brings old suggestions back, a filter hides every match, or loading continues beyond the last page.

Usual causes
- A slow request completes after its replacement. Debouncing changes when requests start and offers no guarantee about when they finish.
- Pagination remembers an old cursor across a change to a filter or sort order.

Decide before you build
- Define the full identity of a search, including account, phrase, filters, sort order and locale.
- Decide how an empty query, an empty result and a connection error should look.

Check in the code
- `search-results.1` The response handler checks the active search identity before writing rows, loading state or errors.
- `search-results.2` Changing a query or filter resets the page cursor and cancels or ignores earlier page requests.
- `search-results.3` The end of the results removes further paging controls and prevents repeated automatic loads.
- `search-results.4` Clearing the input invalidates pending suggestions and clears the selected suggestion.
- `search-results.5` A failed search can be retried with its original query and filters intact.
- `search-results.6` Composing a character with an input method leaves the unfinished query and selection intact.
- `search-results.7` (minor) The empty screen names the current filters and offers a way to clear them.

Try it
- Delay the response to “tea” by two seconds. Enter “team”, then clear the field before the first reply. Neither stale rows nor an old error should reappear.
- Scroll to the last page, then change one filter. Check the first page and the next-page control.

Cases include [delayed suggestions in Bluesky](https://github.com/bluesky-social/social-app/issues/10296) and [an extra page offered by Nextcloud](https://github.com/nextcloud/ios/issues/4454).

## draft-recovery

**A draft vanishes while the user switches apps.** An interrupted save, a failed upload or an old background task can lose work or restore a message that was already sent.

Usual causes
- The editor clears its state when a request starts. A failure then leaves no copy.
- The last autosave can finish after a send or a deliberate discard.

Decide before you build
- Define what content may be kept, how long it survives, and who can recover it on a shared device.
- Choose a visible place to retry unfinished work and a conflict rule for simultaneous edits.

Check in the code
- `draft-recovery.1` Each recoverable draft has an owner, destination and stable local identifier.
- `draft-recovery.2` Save completion checks the draft revision before overwriting a newer edit or marking it saved.
- `draft-recovery.3` A failed send or upload preserves recoverable text and references to accessible attachments.
- `draft-recovery.4` Successful send and explicit discard invalidate any still-running save for that draft.
- `draft-recovery.5` A restored draft is checked against current attachment, permission and text limits before resubmission.
- `draft-recovery.6` A retry of an uncertain send reuses its operation identity and reconciles the previous outcome.
- `draft-recovery.7` (minor) The editor distinguishes changes held locally from changes accepted by the server.

Try it
- Type two paragraphs, attach a file, disable connectivity, submit, then relaunch. Recover the draft, reconnect and retry once. Verify exactly one result.
- Delay autosave until after discard. Reopening the editor should keep it empty.

[WordPress for Android tracked a case where an upload failure hid a draft](https://github.com/wordpress-mobile/WordPress-Android/issues/23505).

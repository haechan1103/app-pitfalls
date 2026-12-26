# Rules the app must enforce

Limits, validation, and who may see or do what. Frequencies are in [index.md](index.md).
These patterns come mostly from developer bug reports. They are quiet: nothing crashes, and the wrong thing is allowed or shown.
The causes and checks below are engineering guidance. "Seen in real fixes" links to public issues where a project found and fixed the problem.

Contents: [input-validation](#input-validation) · [privacy-permission-leaks](#privacy-permission-leaks) · [time-zone](#time-zone)

## input-validation

**Limits and validation are off by one or missing.** A valid value is rejected, an invalid one is accepted, a limit from the server is ignored.

Usual causes
- The client hardcodes a limit the server defines, and they drift apart.
- Length is counted differently in two places: characters, bytes, or code units; before or after trimming.
- A pattern for links, emails, or names rejects real ones (brackets, parentheses, newer domains, other scripts).
- A value is parsed as a number and loses a leading zero or a plus sign.
- Nothing stops an action that makes no sense: acting on yourself, an empty submission, a negative amount.
- Copied text carries invisible characters.

Decide before you build
- Limits come from the server, and the client asks for them.
- One definition of length, used by both sides.
- For each form: what is the smallest and largest valid input, and what happens just outside.

Check in the code
- `input-validation.1` Limits and patterns are not hardcoded on the client where the server also defines them.
- `input-validation.2` Identifiers and codes are kept as strings.
- `input-validation.3` Each field handles empty, whitespace-only, and maximum-length input.
- `input-validation.4` Actions are hidden or disabled when their target is invalid (yourself, a deleted item).
- `input-validation.5` Text is normalized and stripped of control characters before it is compared or stored.
- `input-validation.6` The server validates every field it stores, whatever the client did.
- `input-validation.7` Rich text, links, and file names from users are sanitized before display.
- `input-validation.8` (minor) Numeric fields handle the locale's decimal separator.
- `input-validation.9` (minor) Error messages appear next to the field they concern.
- `input-validation.10` (minor) Date ranges that cross midnight or a time-zone change are handled.

Try it
- Enter exactly the maximum length, then one more.
- Paste text with leading and trailing spaces and with an emoji.
- A link that ends with a parenthesis. A code that starts with zero.
- Try every action on your own account or your own item.

Seen in real fixes
- Links ending with a closing parenthesis were cut short: [element-hq/element-x-android#8068](https://github.com/element-hq/element-x-android/issues/8068).
- Users could block, mute, and report themselves: [mastodon/mastodon-ios#519](https://github.com/mastodon/mastodon-ios/issues/519).

## privacy-permission-leaks

**Shows or keeps what it should not.** No review reports these, because the person affected usually cannot see it.

Usual causes
- Visibility rules are applied on one screen and forgotten on another: search, notifications, widgets, exports, a second client.
- A new member of a group receives content from before they joined.
- "Clear", "delete", or "sign out" removes the visible data and leaves caches, temporary files, tokens, or the clipboard.
- A masked field reveals its real length, or a hidden field is plain in another view.
- Role checks exist in the interface only. The API accepts the action.
- A reply, share, or copy has wider visibility than the original.

Decide before you build
- A table of who can see and do what, enforced on the server.
- What "delete" and "sign out" remove, item by item.
- Hidden, blocked, and muted content: the list of every place it must not appear.

Check in the code
- `privacy-permission-leaks.1` Each API route checks the caller's role, independent of the interface.
- `privacy-permission-leaks.2` Blocked and hidden filters are applied in search, notifications, counts, and widgets, not only in the main list.
- `privacy-permission-leaks.3` Sign-out clears tokens, caches, downloaded files, push registration, and extension storage.
- `privacy-permission-leaks.4` Sensitive fields use a fixed-length mask and are excluded from logs and screenshots where the platform allows.
- `privacy-permission-leaks.5` Derived content inherits the visibility of its source.
- `privacy-permission-leaks.6` Ids in URLs and API calls are checked against what the caller owns or may access.
- `privacy-permission-leaks.7` Secrets and service keys are absent from client code and from the repository.
- `privacy-permission-leaks.8` List endpoints return only the fields the caller may see, not whole records filtered on the client.
- `privacy-permission-leaks.9` (minor) Personal data stays out of logs and analytics events.
- `privacy-permission-leaks.10` (minor) Screens with sensitive data are hidden in the app switcher where the platform allows.

Try it
- Join a group with a new account and look for older content.
- Block or hide something, then search for it and check notifications and the widget.
- Sign out, then inspect what remains: recent files, the share sheet, the widget, the clipboard.
- Call a restricted API route directly with a low-privilege account.

Seen in real fixes
- A password mask showed the real number of characters: [bitwarden/android#7290](https://github.com/bitwarden/android/issues/7290).
- A reply could be more public than the post it answered: [mastodon/mastodon-ios#242](https://github.com/mastodon/mastodon-ios/issues/242).

## time-zone

**A booking, daily summary or reminder moves to the wrong day.** A date in a calendar, a precise instant, and a recurring local time each need a different representation.

Usual causes
- The client subtracts a UTC offset already applied by the server.
- A local day is advanced by adding 24 hours, including days with a clock change.

Decide before you build
- For each event, choose whose local time matters when its creator travels.
- Define what happens during a skipped or repeated hour and which day owns a boundary event.

Check in the code
- `time-zone.1` A date-only value keeps its calendar date when serialized and rendered in another zone.
- `time-zone.2` Instants have an explicit offset or UTC in transit and convert exactly once for display.
- `time-zone.3` Local recurring events retain the intended time zone and follow a defined clock-change policy.
- `time-zone.4` Day and week filters build the start and the next boundary in the intended zone and include each instant once.
- `time-zone.5` When the system zone changes, the app refreshes affected reminders and cached day labels.
- `time-zone.6` Invalid or ambiguous wall-clock times have an explicit resolution at booking and at edit time.
- `time-zone.7` (minor) Confirmation and reminder screens identify the relevant time zone when it can differ from the device.

Try it
- Create an all-day birthday and a timed call. Change the simulated device zone from Seoul to Los Angeles and reopen both. Only the timed call should move with local time.
- Schedule a repeating local reminder over a clock change and check delivery and the next occurrence.

[Home Assistant tracked a reminder offset after sync](https://github.com/home-assistant/iOS/issues/5527).

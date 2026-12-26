# The platform around the app

Languages, themes, assistive settings, other platforms, and the parts of the app that live outside the app. Frequencies are in [index.md](index.md).
These patterns come mostly from developer bug reports. The people they hurt are often a minority of users, which is why reviews under-count them.
The causes and checks below are engineering guidance. "Seen in real fixes" links to public issues where a project found and fixed the problem.

Contents: [os-integrations](#os-integrations) · [i18n-rtl-ime](#i18n-rtl-ime) · [dark-mode](#dark-mode) · [accessibility](#accessibility) · [platform-parity](#platform-parity) · [permission-denied](#permission-denied)

## os-integrations

**Widgets, share sheet, shortcuts, autofill, car and watch.** The parts of the app that run outside its own screens stop working.

Usual causes
- Each extension is a separate process with its own storage, sign-in state, and memory limit, and it is tested less than the app.
- A new OS version changes a permission or an API the integration depends on, and the integration fails silently.
- The extension reads data the app has not shared with it (app group, keychain group).
- The widget or tile shows a cached state and never refreshes.
- A shortcut or share target opens the app at the wrong screen, or does nothing when the app was not running.

Decide before you build
- Which integrations you ship. Each one is a small second app to maintain and test on every OS release.
- How each one gets sign-in state and data.

Check in the code
- `os-integrations.1` The app and each extension share storage and credentials through the platform's group mechanism.
- `os-integrations.2` Each extension has a defined screen for signed-out and for missing data.
- `os-integrations.3` Entry points from shortcuts, share targets, and widgets handle a cold start.
- `os-integrations.4` Widgets and tiles refresh on a schedule and when the app changes their data.
- `os-integrations.5` Each extension target uses the same environment configuration as the app.
- `os-integrations.6` App-link and universal-link association files are served with the right content type and without redirects.
- `os-integrations.7` (minor) Icon, name, and launch screen are set for every target and build variant.
- `os-integrations.8` (minor) The share target declares the content types it accepts.

Try it
- Use each integration with the app killed, then signed out.
- Share into the app from three different apps.
- Update the OS on a test device and run every integration again.
- Add the widget, change the data in the app, and look at the widget.

Seen in real fixes
- A "clear clipboard" option stopped clearing on a newer OS version: [bitwarden/android#7069](https://github.com/bitwarden/android/issues/7069).
- Autofill detection broke after an OS release changed how the service state is reported: [bitwarden/android#6267](https://github.com/bitwarden/android/issues/6267).

## i18n-rtl-ime

**Breaks in other languages.**

Usual causes
- Layout assumes left-to-right: fixed left and right instead of start and end, icons that do not mirror.
- Numbers, codes, and URLs get reversed inside right-to-left text, or the reverse: they should stay left-to-right and do not.
- Strings are hardcoded, built by joining pieces, or pluralized with "one" and "other" only.
- Longer translations are cut off where the English fit.
- Dates, decimals, and sorting use the developer's locale.
- With Japanese, Korean, or Chinese input, the Enter that confirms a word is treated as "submit".
- Search and matching are case- or accent-sensitive in ways that fail outside English.

Decide before you build
- The launch languages, including whether any is right-to-left.
- All text goes through the translation system from the first screen, with full sentences as units.
- Who checks each language on a device before release.

Check in the code
- `i18n-rtl-ime.1` No user-facing string literals in components.
- `i18n-rtl-ime.2` Layout uses start and end. Text containers grow or wrap.
- `i18n-rtl-ime.3` Plurals and dates use the platform's localization APIs.
- `i18n-rtl-ime.4` Input handlers check composition state before treating Enter as submit.
- `i18n-rtl-ime.5` Search normalizes case and accents for the languages you ship.
- `i18n-rtl-ime.6` The language list matches the translation files that exist, and a missing key falls back to a default language.
- `i18n-rtl-ime.7` Currency and time zone are explicit, not inferred from the device language.
- `i18n-rtl-ime.8` (minor) Fonts cover every script the app ships in.
- `i18n-rtl-ime.9` (minor) Names are not forced into first and last, or the order follows the locale.
- `i18n-rtl-ime.10` (minor) Server error messages reach the user in their language.

Try it
- Switch the device to a right-to-left language and walk the main flow.
- Switch to the language with the longest words you support and look for cut-off text.
- Type with a Japanese or Korean keyboard in every search and chat field, confirming words with Enter.
- Look at dates, prices, and counts of 0, 1, 2, and 5 in each language.

Seen in real fixes
- One-time codes had to be forced left-to-right inside a right-to-left interface: [bitwarden/android#7150](https://github.com/bitwarden/android/issues/7150).
- Negative numbers showed with the sign on the wrong side in Arabic: [WordPress-Android#17447](https://github.com/wordpress-mobile/WordPress-Android/issues/17447).
- A label was hardcoded and never reached the translators: [bitwarden/android#6824](https://github.com/bitwarden/android/issues/6824).

## dark-mode

**Dark mode and theme mistakes.**

Usual causes
- Colors are written as literal values in components instead of theme tokens.
- An image, icon, or third-party view has one variant only.
- System bars are colored separately from the app and get missed.
- Theme changes apply only after a restart.
- Colors arrive from a server or user setting in a format the code does not parse.

Decide before you build
- Light only, or both. Supporting both means every color is a token with two values.

Check in the code
- `dark-mode.1` No literal colors outside the token file.
- `dark-mode.2` Status bar and navigation bar follow the theme.
- `dark-mode.3` Icons and images have a dark variant or are tinted.
- `dark-mode.4` The app reacts to a theme change while running.
- `dark-mode.5` Text and background token pairs meet the minimum contrast in both themes.
- `dark-mode.6` (minor) Shadows, borders, and dividers have dark-theme values.
- `dark-mode.7` (minor) Charts, maps, and embedded web content follow the theme.
- `dark-mode.8` (minor) The launch screen matches the theme.

Try it
- Walk every screen in dark mode, including error states, pickers, and web views.
- Switch the system theme while the app is open.
- Check text over images in both themes.

Seen in real fixes
- A white cursor on a white field: [home-assistant/iOS#402](https://github.com/home-assistant/iOS/issues/402).
- The status bar ignored the theme when a color was given as `rgb()` instead of hex: [home-assistant/iOS#412](https://github.com/home-assistant/iOS/issues/412).

## accessibility

**Accessibility failures.**

Usual causes
- Icon buttons with no label. Custom controls that are just styled containers.
- State changes (checked, expanded, error) are shown visually and never announced.
- Text sizes are fixed, so the system's larger-text setting does nothing or breaks the layout.
- Touch targets smaller than the platform minimum.
- Focus order follows the code, not the screen. Focus is invisible on the web.

Decide before you build
- The level you commit to, and that the main flow is tested with a screen reader before each release.
- Platform controls unless a custom one is necessary.

Check in the code
- `accessibility.1` Every icon-only control has a label.
- `accessibility.2` Custom controls expose their role and state.
- `accessibility.3` Text uses scalable units and containers that grow.
- `accessibility.4` Touch targets meet the platform's minimum size.
- `accessibility.5` Errors and status messages are announced.
- `accessibility.6` Form fields have visible labels, not only placeholders.
- `accessibility.7` Meaningful images have alternative text, and decorative ones are hidden from assistive technology.
- `accessibility.8` (minor) Color is never the only signal for error, selection, or required.
- `accessibility.9` (minor) Animations respect the reduced-motion setting.
- `accessibility.10` (minor) Headings and landmarks are marked up.

Try it
- Complete the main flow with VoiceOver or TalkBack and the screen off.
- Set the largest system text size and open every screen.
- On the web, complete the main flow with the keyboard only.

Seen in real fixes
- A screen reader did not announce a row's changed state: [element-hq/element-x-android#6407](https://github.com/element-hq/element-x-android/issues/6407).
- The system text-size setting was not applied in the app: [nextcloud/ios#3991](https://github.com/nextcloud/ios/issues/3991).

## platform-parity

**Works on one platform, not the other.** The web shows it and the app does not, iOS can and Android cannot.

Usual causes
- Each client implements the same rule separately: validation, formatting, matching, what counts as empty.
- A feature ships on one platform first and the other is never finished.
- The server sends a field one client understands and the other ignores.
- Platform libraries differ in what they support (file types, link formats, login methods).

Decide before you build
- Rules that must match (prices, limits, permissions) live on the server.
- A feature list per platform that is kept current, so gaps are decisions.

Check in the code
- `platform-parity.1` Validation patterns, text limits, and date and number formatting are not written separately in each client.
- `platform-parity.2` Unknown fields and new enum values from the server are handled, not dropped.
- `platform-parity.3` The login methods and file types offered are the same on each platform, or the difference is deliberate and documented.
- `platform-parity.4` API types or schemas for all clients are generated from one definition.
- `platform-parity.5` (minor) Feature flags are evaluated the same way on each platform.
- `platform-parity.6` (minor) Wording and terms match between platforms.

Try it
- Do the same task on each platform with the same account and compare the result screen by screen.
- Create content on one platform and open it on the other.

Seen in real fixes
- The same empty statistics were displayed differently on the two mobile platforms: [WordPress-Android#20423](https://github.com/wordpress-mobile/WordPress-Android/issues/20423).

## permission-denied

**An ordinary permission choice leaves the app stuck.** One-time access expires, the user selects a few photos, or a camera permission changes in Settings.

Usual causes
- The app stores a permanent boolean for a grant that can change while it is away.
- The picker assumes full access or waits indefinitely for a second prompt the system will never show.

Decide before you build
- Identify the smallest scope each action needs and a way to finish with less access, where possible.
- Choose a safe way back to the current task after a denial or a round trip to Settings.

Check in the code
- `permission-denied.1` An optional permission is requested in context and its denial leaves unrelated work available.
- `permission-denied.2` Every permission outcome ends the pending state, including cancel, restricted and permanently denied.
- `permission-denied.3` Resuming the app rechecks the relevant permission before continuing an interrupted action.
- `permission-denied.4` The app handles partial photo or coarse location grants when the platform offers them.
- `permission-denied.5` A revoked grant during an operation produces a recoverable error and preserves unrelated input.
- `permission-denied.6` A denial that cannot prompt again offers a user-initiated route to Settings or another input method.
- `permission-denied.7` (minor) A permission explanation describes the immediate benefit of granting access to this feature.

Try it
- Deny the camera, enter a value manually, then return from Settings with access enabled. The current form should survive both paths.
- Choose just one image and verify that the picker can complete without asking for the entire library.

[Element tracked what happened when location access was requested each time](https://github.com/element-hq/element-x-android/issues/6850).

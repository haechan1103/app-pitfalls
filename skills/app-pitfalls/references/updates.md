# Updates and devices

What goes wrong when a new version ships. Frequencies are in [index.md](index.md).
The causes and checks below are engineering guidance. They were not derived from the reviews, which only show the symptom.

Contents: [forced-update-loop](#forced-update-loop) · [broke-after-update](#broke-after-update) · [device-compat](#device-compat)

## forced-update-loop

**Forced-update wall with no way through.** The app demands an update, the store offers none, and nothing opens. Few apps do this, but when one does, every user is locked out at once.

Usual causes
- The minimum version is raised before the new build is available to everyone: store propagation takes hours, phased release reaches 1% on day one.
- The new build needs a newer OS. Phones that cannot install that OS can never pass the gate.
- Versions are compared as text, so "1.10" counts as older than "1.9".
- The "Update" button opens the wrong store page, another country's storefront, or a page that only shows "Open".
- The version check itself fails (timeout, bad response) and the app treats failure as "blocked".
- Version name and build number are mixed up, so the prompt returns after updating.

Decide before you build
- Whether a hard gate is needed at all. A dismissible prompt covers most cases.
- If there is a gate: who may raise the minimum, and only after the new version is fully released everywhere.
- What a phone that cannot update sees. Either the last compatible version keeps working, or the message says plainly that the device is no longer supported.

Check in the code
- `forced-update-loop.1` Version comparison is numeric, segment by segment.
- `forced-update-loop.2` When the gate's request fails, the app opens normally.
- `forced-update-loop.3` The gate knows the new build's minimum OS and does not block devices below it.
- `forced-update-loop.4` The store link is built from the right app ID.
- `forced-update-loop.5` The backend still answers the previous two or three app versions.
- `forced-update-loop.6` The gate can be turned off remotely without shipping a build.
- `forced-update-loop.7` Builds from test channels and store review are not blocked by the gate.
- `forced-update-loop.8` (minor) The update screen has a retry control and a way to reach support.
- `forced-update-loop.9` (minor) A dismissed optional update prompt stays dismissed for a set period.

Try it
- Set the remote minimum above the installed version. Read the message, tap the button, see where it lands.
- Make the version endpoint time out and launch.
- Launch on the oldest OS the previous release supported.

## broke-after-update

**Broke right after an update.** "It worked until the update."

Usual causes
- Stored data from the old version does not load in the new one: a database migration, a renamed preference, cached JSON missing a field the new code requires.
- Testing covered fresh installs only. Real users upgrade over existing data.
- The server changed for the new client and the old client was still in use, or the other way round.
- A remote config default, feature flag, or third-party SDK version changed with the release.
- Tokens or push registration did not carry over.
- The release went to 100% at once, so there was no early signal.

Decide before you build
- Phased rollout with crash monitoring, and what number pauses the rollout.
- How many old versions the backend supports.
- "Upgrade from the last store version" as a fixed step in the release checklist.

Check in the code
- `broke-after-update.1` Every change to stored data has a migration, and a failed migration resets safely rather than crashing.
- `broke-after-update.2` Persisted data is decoded tolerantly: optional fields, defaults, a catch that discards unreadable cache.
- `broke-after-update.3` API changes are additive, or versioned.
- `broke-after-update.4` Crash reports carry the app version and build.
- `broke-after-update.5` A new feature can be switched off by remote configuration without a release.
- `broke-after-update.6` Local caches carry a version, and a mismatch clears them.
- `broke-after-update.7` (minor) Version and build number are bumped together and shown somewhere in the app.
- `broke-after-update.8` (minor) A changelog or release note is updated in the same change as the release.

Try it
- Install the previous store version, sign in, create data, change settings. Install the new build on top and open every main screen.
- Repeat from two or three versions back.

## device-compat

**Dropped or unsupported devices.**

Usual causes
- The minimum OS is raised and a share of users is cut off without notice.
- A new phone size, notch, or OS version changes layout or permissions, and nobody tested before launch day.
- Tablets, foldables, landscape, and car displays were never part of the design.
- Low-memory devices kill the app during heavy screens.

Decide before you build
- The supported OS range and device classes, written down.
- The policy for dropping an OS: check the share of active users first, announce it, keep the last compatible version working with the backend.
- Tablet: supported, scaled phone layout, or not offered.

Check in the code
- `device-compat.1` The minimum OS version is chosen from the versions real users run, and the reasoning is recorded.
- `device-compat.2` Layout uses safe areas and flexible sizes, not fixed pixel positions.
- `device-compat.3` Orientation settings match what was designed.
- `device-compat.4` Calls to APIs newer than the minimum OS are guarded.
- `device-compat.5` The smallest and largest supported screen sizes are covered by a test, a preview, or a written release check.
- `device-compat.6` (minor) Declared orientations and device families match what was designed.
- `device-compat.7` (minor) Deprecation warnings in the build output are tracked, not ignored.

Try it
- Smallest supported phone on the oldest supported OS.
- Largest system text size.
- A tablet or foldable, both orientations.
- The next OS beta before it ships to the public.

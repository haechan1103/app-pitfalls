# Interface and interruptions

Redesigns, clarity, layout, ads, links. Frequencies are in [index.md](index.md).
The causes and checks below are engineering guidance. They were not derived from the reviews, which only show the symptom.

Contents: [redesign-regression](#redesign-regression) · [confusing-ui](#confusing-ui) · [layout-input](#layout-input) · [ads-interruptions](#ads-interruptions) · [links-navigation](#links-navigation) · [bars-wrong-screen](#bars-wrong-screen)

## redesign-regression

**Update removed or buried something people used.** "Bring back the old version."

Usual causes
- A feature judged minor was someone's daily action.
- The main action moved one or two taps deeper.
- Larger cards or thumbnails show fewer items per screen.
- Everything changed in one release with no way back.

Decide before you build
- Before removing or moving anything, look at how often it is used and by whom.
- Roll a redesign out in stages, with a switch to turn it off.
- Release notes say where moved things went.
- The top tasks take no more taps than before.

Check in the code
- `redesign-regression.1` A planned redesign comes with a list of the screens and actions that disappear or move.
- `redesign-regression.2` Usage events exist for the features being changed.
- `redesign-regression.3` A flag can restore the previous behaviour.
- `redesign-regression.4` The previous flow stays reachable behind a flag during the rollout.
- `redesign-regression.5` (minor) Saved preferences from the old design (sort order, default tab) are migrated.
- `redesign-regression.6` (minor) Shortcuts and links to moved screens still resolve.

Try it
- Give the new build to five current users and watch them do their usual tasks without help.

## confusing-ui

**Confusing or cluttered interface.**

Usual causes
- Too many things on the first screen.
- Internal names where users expect their own words. One concept with different labels on different screens.
- It is unclear which account, address, or item is selected, so the wrong one is ordered.
- An irreversible or costly action has no confirmation. Or a harmless one has too many.
- A product that needs setup offers no guidance.

Decide before you build
- One primary action per screen.
- The vocabulary, taken from how users talk.

Check in the code
- `confusing-ui.1` The same concept uses the same label everywhere.
- `confusing-ui.2` Destructive and paid actions confirm, or can be undone.
- `confusing-ui.3` A summary of what, where, and how much appears before payment.
- `confusing-ui.4` Empty states say what to do next.
- `confusing-ui.5` Disabled controls say why they are disabled.
- `confusing-ui.6` Primary and destructive actions look different and are not placed side by side without separation.
- `confusing-ui.7` (minor) Buttons are labelled with what they do ("Delete review"), not "OK".
- `confusing-ui.8` (minor) Icons without text have a label for assistive technology, and a tooltip on the web.

Try it
- A first-time user completes the main task with no help.
- Read every error message as if you had never seen the app.

## layout-input

**Broken layout and input fields.** Usually hits people with a smaller phone, larger text, or an assistive setting.

Usual causes
- Fixed heights and absolute positions. Content that does not scroll when it does not fit.
- The keyboard covers the field or the submit button.
- Larger system text or display zoom pushes controls off-screen.
- An overlay (banner, chat bubble, tutorial, cookie bar) sits on top of a button.
- Custom inputs that block paste and password managers.
- A birth-date picker that starts today and scrolls year by year.
- Icon buttons with no accessibility label. Touch targets too small.
- Colors hardcoded for light mode.

Decide before you build
- The text sizes and orientations you support.
- Platform input controls unless there is a strong reason.

Check in the code
- `layout-input.1` Every form screen scrolls and avoids the keyboard.
- `layout-input.2` No paste prevention on inputs. Inputs declare type, keyboard, and autofill hints.
- `layout-input.3` Icon-only buttons have labels.
- `layout-input.4` Dates of birth can be typed.
- `layout-input.5` Overlays can be dismissed and do not cover primary actions.
- `layout-input.6` Text fields set the keyboard type and the return-key action that fit their content.
- `layout-input.7` Fixed-height containers do not hold user-written or translated text.
- `layout-input.8` (minor) Long words, names, and numbers wrap or end in an ellipsis instead of overflowing.
- `layout-input.9` (minor) Forms move focus to the next field and can be submitted from the keyboard.
- `layout-input.10` (minor) Pull-to-refresh, swipe actions, and system gestures do not fight each other.

Try it
- Smallest phone, largest text, keyboard open, on every form.
- Go through the main flow with VoiceOver or TalkBack.
- Dark mode. Rotation.
- Fill every field from a password manager.

## ads-interruptions

**Ads and prompts that block the app.**

Usual causes
- A full-screen ad has no close button or never finishes loading, and the app waits for it.
- Paying users still get ads because the entitlement check is missing or stale.
- "Rate us", "enable notifications", and "set as default" appear on every launch.
- An ad plays in the middle of saving or paying.

Decide before you build
- Flows where no ad or prompt may appear.
- A cap on how often each prompt shows.
- The rating prompt uses the system API and follows a good moment.

Check in the code
- `ads-interruptions.1` The ad call has a timeout, and the flow continues on failure or no fill.
- `ads-interruptions.2` Entitlement is checked before any ad request.
- `ads-interruptions.3` Prompt state (last shown, times shown, declined) is stored.
- `ads-interruptions.4` A close control is always present.
- `ads-interruptions.5` Consent and tracking prompts appear once, and the answer is stored.
- `ads-interruptions.6` (minor) Promotional banners can be dismissed and stay dismissed.
- `ads-interruptions.7` (minor) No interstitial appears during the first session.

Try it
- Block ad hosts at DNS level and use the app.
- Go through everything on a paid account.
- Launch five times and count the prompts.

## links-navigation

**Links and back navigation go to the wrong place.** Rare in reviews and clearly more common in developer bug reports: users hit it, are confused, and do not write about it.

Usual causes
- App-link files do not cover every path, so links open the website or nothing.
- A link arrives before the app has finished starting or signing in, and is dropped.
- Routes were renamed and old shared links now 404.
- After opening from a link, "back" exits or jumps to home.
- Going back to a list loses the scroll position and filters.
- "Back" returns to a different list than the one the user came from: a detail screen reached from a reports list goes back to the general list.
- A screen opened from a link or notification renders before its data is saved or loaded, and shows empty.
- The app's own "can go back" state is stale, so the back button does nothing or closes too much.

Decide before you build
- Shared URLs are a public contract. Old ones keep working.
- What a person without the app sees.

Check in the code
- `links-navigation.1` The paths in the app-link association files match the routes the app handles.
- `links-navigation.2` The link handler waits until the app is ready and the user is signed in, then routes.
- `links-navigation.3` A detail screen returns to wherever it was opened from. It does not assume one parent.
- `links-navigation.4` Lists restore position and filters on return.
- `links-navigation.5` A screen opened by a link waits for its data, and works when the app was not running.
- `links-navigation.6` The not-found screen offers a way forward.
- `links-navigation.7` A route opened while signed out comes back to that route after sign-in.
- `links-navigation.8` Every route can be built from its path and parameters alone, without state held in memory by the previous screen.
- `links-navigation.9` (minor) The page or screen title reflects the item being shown.
- `links-navigation.10` (minor) External links open in the system browser or an in-app browser by one stated rule.

Try it
- Open a shared link with the app killed, signed out, and not installed.
- Press back from a screen opened by a link.
- Reach the same detail screen from every list that links to it, and press back from each.
- Press back from a screen with unsaved changes.

Seen in real fixes
- A post opened from a link was empty because the "ready" callback ran before the post had been saved: [WordPress-Android#20754](https://github.com/wordpress-mobile/WordPress-Android/issues/20754).
- The back button ignored navigation that happened inside an embedded page, because the stored "can go back" state was not updated: [home-assistant/android#7524](https://github.com/home-assistant/android/issues/7524).
- A link that started the app from a stopped state was ignored: [element-hq/element-x-android#7482](https://github.com/element-hq/element-x-android/issues/7482).
- A settings screen did not respond to the back button until a navigation library was updated: [AntennaPod#7934](https://github.com/AntennaPod/AntennaPod/issues/7934).

## bars-wrong-screen

**Bottom bar, toolbar, or floating button on the wrong screen.** The tab bar is still there on a detail page where it has no business, or it covers the last row of a list.

Usual causes
- Every screen is registered inside the tab container, because that is the shortest structure that works. Detail, compose, and full-screen pages then inherit the bar.
- The bar is hidden screen by screen with a visibility switch. The switch is easy to forget on a new screen, flickers during the transition, and can leave the bar missing after going back.
- Content is not padded for the bar or the safe area, so the last row or the main button sits underneath it.
- The keyboard pushes the bar or a floating button up over the form, or hides a button the user needs.
- A system bar or display cutout overlaps the app's own bar.

Decide before you build
- A table of every screen: bar shown or hidden. Main destinations show it. Detail, compose, checkout, chat, and full-screen media are the usual candidates for hiding. Platforms differ in convention, so choose deliberately and write it down.
- Let structure follow the table: screens without the bar live outside the tab container, above it. Hiding the bar from inside is the fragile way.

Check in the code
- `bars-wrong-screen.1` Detail and compose routes are registered above the tab container, not inside it, wherever the bar should be hidden. Frameworks name this differently (a root stack that contains the tabs, a route outside the shell, a "hide bottom bar when pushed" flag), so confirm the mechanism in the framework's documentation.
- `bars-wrong-screen.2` The bar is not hidden by per-screen show and hide calls. Where it is, each hide has a matching restore.
- `bars-wrong-screen.3` Lists and forms add bottom padding for the bar and the safe area.
- `bars-wrong-screen.4` With the keyboard open, the bar and any floating button neither cover the form nor hide a control the user needs.
- `bars-wrong-screen.5` Modals and full-screen flows are presented above the tab container.
- `bars-wrong-screen.6` Badge counts on the bar come from live data and clear when read.
- `bars-wrong-screen.7` (minor) The selected tab is restored after returning from a pushed or modal screen.
- `bars-wrong-screen.8` (minor) Tapping the active tab scrolls to top or returns to that tab's first screen, by one stated rule.

Try it
- From every tab, open every detail screen: is the bar where the table says? Go back: did it return without a flicker?
- Scroll each list to its last row with the bar visible and tap that row.
- Open the keyboard on a screen that has the bar or a floating button.
- Open full-screen media, rotate, and go back.

Maintainer note
- Seen repeatedly when building with AI coding assistants: asked for "a detail page", they add it inside the tab layout, so the bottom bar shows on it. State the bar rule for the screen in the request, or check the route's place afterwards.

Seen in real fixes
- The tab bar disappeared during a multi-step flow and did not come back: [nextcloud/ios#3909](https://github.com/nextcloud/ios/issues/3909).
- The bottom navigation bar overlapped content: [element-hq/element-x-android#7327](https://github.com/element-hq/element-x-android/issues/7327).
- The system navigation bar covered a call button in a modal: [RocketChat/Rocket.Chat.ReactNative#5029](https://github.com/RocketChat/Rocket.Chat.ReactNative/issues/5029).

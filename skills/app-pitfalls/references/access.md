# Getting in

Login, sessions, verification, sign-up. Frequencies are in [index.md](index.md).
The causes and checks below are engineering guidance. They were not derived from the reviews, which only show the symptom.

Contents: [login-fails](#login-fails) · [login-loop](#login-loop) · [logged-out](#logged-out) · [verification-code](#verification-code) · [password-reset](#password-reset) · [signup-blocked](#signup-blocked) · [identity-check](#identity-check) · [account-blocked](#account-blocked) · [account-switch](#account-switch)

## login-fails

**Login fails with correct credentials.**

Usual causes
- The identifier is not normalized the same way at sign-up and login: trailing space from autofill, capital letters in an email, a phone number with or without country code.
- Password rules differ between the two forms. Sign-up silently trims or truncates, login does not.
- A server error or timeout is reported as "wrong password", so people reset a password that was fine.
- Social login configuration expires or differs per environment: redirect URL, bundle ID, a client secret with an expiry date (Sign in with Apple secrets last at most six months).
- Login depends on device state nobody tested: another system language, another region, a VPN, a clock that is off.
- The request never ends. No timeout, so the spinner stays forever.

Decide before you build
- Which login methods exist. Each one added is another thing that expires or breaks.
- The messages for four different situations: wrong credentials, no network, server problem, account not usable.
- Who is told when login success rate drops, and from what number.

Check in the code
- `login-fails.1` Sign-up and login pass the identifier through the same trim and lowercase function.
- `login-fails.2` Login failures are told apart: wrong credentials, no network, and server error each get their own message.
- `login-fails.3` The auth request has a timeout, and the loading state ends on every path.
- `login-fails.4` Password fields allow paste and declare their type (`textContentType`, `autocomplete`, `autofillHints`) so password managers work.
- `login-fails.5` Expiry dates of social-login secrets and certificates are written down somewhere a person will see.
- `login-fails.6` The login provider's "user cancelled" result returns quietly to the login screen, with no error shown.
- `login-fails.7` The email or username field turns off auto-capitalization and auto-correct.
- `login-fails.8` (minor) A rate-limited or locked account gets its own message, different from wrong credentials.
- `login-fails.9` (minor) The login button shows progress and cannot be tapped twice.

Try it
- Log in with a trailing space and with a capitalized email.
- Turn on airplane mode after tapping "log in".
- Make the auth endpoint return 500 and read the message.
- Switch the phone to another language and region, then log in.

## login-loop

**Login loop.** Sign-in succeeds and the app shows the sign-in screen again.

Usual causes
- Navigation runs before the token is saved, so the route guard still sees "signed out".
- An external login (government ID, bank, social) opens in an embedded web view that does not keep cookies, or the return link does not reopen the app.
- A required step after login (terms, profile, verification) fails without a message and sends the user back.
- Refresh fails, the app signs out, the user signs in, refresh fails again.

Decide before you build
- External login runs in the system auth session (`ASWebAuthenticationSession`, Custom Tabs), not an embedded web view.
- One place in the code decides "signed in". Every screen asks that place.

Check in the code
- `login-loop.1` At login the token is stored first, then the signed-in state is updated, then navigation happens.
- `login-loop.2` The callback handler for OAuth redirects and universal links, including the cold-start case.
- `login-loop.3` Required steps after login (terms, profile) are tracked on the server, so a half-finished one resumes instead of restarting.
- `login-loop.4` The auth callback (URL scheme or app link) is registered for every build variant and environment.
- `login-loop.5` A failed step after login shows an error with a retry. It does not send the user back to sign-in silently.
- `login-loop.6` (minor) Opening the login screen while already signed in moves the user forward.

Try it
- Log in on a fresh install over a slow network.
- Log in through every external provider, cancel halfway once, then retry.

## logged-out

**Keeps logging people out.** "I have to log in every time."

Usual causes
- Two requests refresh the token at the same moment. Rotation invalidates one, the app treats that as "session ended".
- Any 401, or any failed refresh including a network blip, signs the user out.
- A slow answer to a refresh makes the app send the old token again. With rotating tokens the server sees a reused token and ends the session.
- The token lives somewhere that gets cleared: plain preferences instead of Keychain or Keystore, a cache directory, storage that an update or OS cleanup wipes.
- An app update changes the storage key, keychain group, or token format without migrating.
- Sessions are short and nothing refreshes them silently. Or the server drops all sessions on deploy.

Decide before you build
- How long a session lasts and what "stay signed in" means.
- Whether one account can be signed in on several devices.

Check in the code
- `logged-out.1` Token refresh is single-flight: one refresh runs and other requests wait for it.
- `logged-out.2` Sign-out happens only on a definite "refresh token rejected", not on timeouts or 5xx.
- `logged-out.3` Tokens are kept in the platform's secure storage, and only sign-out and a confirmed rejection delete them.
- `logged-out.4` Stored credentials survive an update from the previous released version.
- `logged-out.5` A new token pair is saved before the old one is discarded, so a crash in between cannot lose both.
- `logged-out.6` Expiry is decided by the server's answer, not by comparing the device clock alone.
- `logged-out.7` (minor) The user's place (route, draft, cart) survives a forced re-login.
- `logged-out.8` (minor) Signing out on one device leaves other devices signed in, unless the product says otherwise.
- `logged-out.9` If the server accepts a just-used refresh token again for a grace period, that period is at least the client's refresh timeout times its attempts, and not many times longer.

Try it
- Leave the app longer than the access-token lifetime, then open a screen that fires several requests.
- Cut the network during a refresh.
- Delay the refresh response past the client's timeout, let the app retry, and see whether the session survives.
- Install the last store version, sign in, install the new build over it.

## verification-code

**Verification code never arrives or is rejected.**

Usual causes
- SMS delivery fails for some carriers or countries, or the provider rate-limits. The app shows nothing.
- The code expires faster than SMS arrives. Requesting a new code cancels the old one, and the old one arrives first.
- The code is handled as a number, so a leading zero is lost.
- The app loses the "waiting for code" state when the user switches to Messages or Mail.
- There is no second channel.

Decide before you build
- A fallback: email, voice call, or authenticator app.
- Code lifetime (five minutes or more) and what "resend" does to earlier codes.
- Which countries get SMS at all.

Check in the code
- `verification-code.1` Codes are stored and compared as strings.
- `verification-code.2` The verification screen survives backgrounding and a cold restart.
- `verification-code.3` Provider errors and rate limits reach the user as a message with a next step.
- `verification-code.4` One-time-code autofill is declared (`oneTimeCode`, SMS Retriever / `autocomplete="one-time-code"`).
- `verification-code.5` The server limits wrong attempts per code.
- `verification-code.6` Resend has a visible countdown, and the server enforces the same interval.
- `verification-code.7` (minor) The input accepts a pasted code with spaces, dashes, or full-width digits.
- `verification-code.8` (minor) The screen says where the code was sent, partly masked.

Try it
- Request a code twice and enter the first one.
- Background the app for two minutes while waiting.
- Use a code that starts with zero.

## password-reset

**Password reset does not work.** A locked-out user stays locked out.

Usual causes
- The reset link opens in an in-app browser or on another device and loses context.
- Mail security scanners open the link first and use up a single-use token.
- The reset form accepts a password the login form later rejects.
- The endpoint reports success when it failed.

Decide before you build
- Link or typed code. A code avoids deep-link problems.
- Token lifetime, and whether a reset signs out other devices.

Check in the code
- `password-reset.1` The reset flow exists and works in production configuration, not only in development.
- `password-reset.2` Password validation is one shared function for sign-up, reset, and change.
- `password-reset.3` Reset tokens survive a link preview (confirm on a button press, not on page load).
- `password-reset.4` The reset request answers the same way for known and unknown addresses.
- `password-reset.5` After a reset the user is signed in, or lands on login with the identifier filled in.
- `password-reset.6` (minor) Reset messages go out through a transactional mail service with a verified sending domain.

Try it
- Run the whole reset on a second device, then log in at once with the new password.
- Open the link twice.

## signup-blocked

**Cannot sign up.**

Usual causes
- Validation rejects real data: non-Latin names, hyphens and apostrophes, plus-addresses, newer email domains, birth dates.
- Sign-up fails halfway and leaves a half-made account. A retry says "already exists" and login says "no such account".
- A required step fails silently (terms, email confirmation), or the keyboard covers the submit button.
- A phone number or ID is unique in the database but reused in real life.

Decide before you build
- The minimum fields. Everything else can come later.
- How an interrupted sign-up resumes.
- What "this email is taken" offers next: log in or recover.

Check in the code
- `signup-blocked.1` Account creation is one transaction, or safely repeatable.
- `signup-blocked.2` The duplicate-identifier branch leads somewhere useful.
- `signup-blocked.3` Error messages name the field and the rule.
- `signup-blocked.4` The server validates sign-up fields with the same rules as the client.
- `signup-blocked.5` A third-party sign-up that returns no email or no name still produces a usable account.
- `signup-blocked.6` (minor) The form keeps what was typed when a server error comes back.
- `signup-blocked.7` (minor) Password rules are visible before the first failed submit.

Try it
- Submit, kill the app at once, sign up again with the same email.
- Use a name in another script and an email with a plus sign.

## identity-check

**Identity or biometric check fails.** Common in finance, telecom, and government apps.

Usual causes
- The vendor SDK fails on some cameras or lighting, and there is no manual path.
- Name matching is stricter than real documents: order, accents, middle names.
- Re-enrolling Face ID or a fingerprint invalidates the stored key, and the app has no fallback.
- A passkey or biometric is required with no alternative.

Decide before you build
- A manual review path and how many automatic retries come before it.
- What the user can still do while a check is pending.

Check in the code
- `identity-check.1` Every failure state shows a next step: retry, another document, contact.
- `identity-check.2` Biometric failure falls back to password or PIN.
- `identity-check.3` Key invalidation after biometric change is handled (`biometryCurrentSet` items, `KeyPermanentlyInvalidatedException`).
- `identity-check.4` The verification result reaches the app from the server. The app does not assume success because the vendor screen closed.
- `identity-check.5` (minor) The camera permission text says what it is for.
- `identity-check.6` (minor) A pending check shows its state and an expected wait.

Try it
- Deny camera permission, then continue.
- Fail the check three times.
- Change the device's enrolled face or fingerprint and open the app.

## account-blocked

**Account blocked with no explanation.**

Usual causes
- Automatic fraud or abuse rules with false positives.
- The app shows a generic error for a restricted account, so the user thinks it is a bug.
- The appeal route needs a login the user no longer has.

Decide before you build
- A screen for each restricted state: what happened in general terms, what the user can do, how long it takes.
- Who reviews appeals.

Check in the code
- `account-blocked.1` The server returns distinct statuses for suspended, restricted, and pending review, and the client has a screen for each.
- `account-blocked.2` Support can be reached without signing in.
- `account-blocked.3` The server checks account status on each request, so a blocked account cannot keep acting on cached tokens.
- `account-blocked.4` A restricted account can still read its data and delete the account.
- `account-blocked.5` (minor) The block screen shows a reference the user can quote to support.

Try it
- Put a test account into each restricted state and open the app.

## account-switch

**The previous account comes back after switching.** The header shows a new identity while an older response, queued edit or notification still belongs to the last one.

Usual causes
- An in-flight request survives the account change and writes into shared screen state.
- The queue stores an operation but takes its identity from the current session at replay time.

Decide before you build
- List which state belongs to the device, the user and the workspace. Decide what happens to unsent work on a switch.
- Decide how the app handles an old link or notification while a different account is active.

Check in the code
- `account-switch.1` Cache keys include the account and, where relevant, the workspace that owns the data.
- `account-switch.2` An old response is discarded or stored only under its original account before the active view can change.
- `account-switch.3` Pending writes retain their original owner and pause until that owner is active or reauthorized.
- `account-switch.4` Switching removes old lists, previews and selection state before the next account renders.
- `account-switch.5` A notification or link checks the active account before opening its destination.
- `account-switch.6` A failed account change restores a consistent prior session or a signed-out view.
- `account-switch.7` (minor) The active account is recognizable before a send, publish or other consequential action.

Try it
- In a test environment, use two test accounts with different item names. Delay the first account's list request, switch to the second, and release the delayed response. Only the second list should be visible.
- Queue an edit offline, switch accounts, then reconnect. Inspect which test account owns the edit.

[Element tracked a profile-switching case](https://github.com/element-hq/element-x-android/issues/8153).

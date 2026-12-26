# Money

Payments, purchases, coupons, cancellation. Frequencies are in [index.md](index.md).
The causes and checks below are engineering guidance. They were not derived from the reviews, which only show the symptom.

Contents: [payment-fails](#payment-fails) · [paid-not-delivered](#paid-not-delivered) · [rewards-coupons](#rewards-coupons) · [cancel-refund](#cancel-refund)

## payment-fails

**Payment fails.**

Usual causes
- Bank authentication (3-D Secure, a banking app hand-off) opens outside the app and the return does not land back in the right place.
- The client treats every non-success result the same, so a declined card, a cancelled dialog, and a gateway outage all show one message.
- Production keys, webhook secrets, or wallet merchant settings differ from the test setup.
- Amount or currency formatting: decimals, currencies with no minor unit.
- The session expires before the user finishes entering card details.
- One payment method only, and it is down.
- In-app purchase products are not approved or not configured for the storefront.

Decide before you build
- At least two ways to pay.
- What the user sees on a decline: the kind of reason and what to try next.
- A payment success-rate metric and who is alerted when it drops.
- Store rules: digital goods on iOS go through in-app purchase.

Check in the code
- `payment-fails.1` Each gateway result code maps to a specific outcome.
- `payment-fails.2` After external authentication the app comes back to the payment through a return URL or deep link, including when the app was killed meanwhile.
- `payment-fails.3` One idempotency key per order, so a retry cannot charge twice.
- `payment-fails.4` The pay button disables while a payment is pending.
- `payment-fails.5` Keys and secrets are set for each environment.
- `payment-fails.6` Amount and currency come from the server's order, not from a value computed on the device.
- `payment-fails.7` A cancelled payment returns quietly, with no error message.
- `payment-fails.8` Test-mode keys cannot ship in a release build: a build-time check or separate configuration prevents it.
- `payment-fails.9` (minor) The amount and what is being bought are stated next to the pay button.
- `payment-fails.10` (minor) Card and address fields declare autofill hints.

Try it
- The gateway's test cards for decline and for bank authentication.
- Cancel in the middle. Kill the app during bank authentication and reopen.
- Pay on a slow network. Pay with each method.

## paid-not-delivered

**Paid, but nothing to show for it.** Rare next to other patterns, and the one users forgive least.

Usual causes
- The order is marked paid by the app after it returns from the gateway. If the app is closed first, the money moved and the order did not.
- The webhook is missing, unverified, or not retried, and nothing reconciles afterwards.
- In-app purchase entitlement lives on the device only, so reinstalling or changing phones loses it.
- No "restore purchases".
- Two simultaneous requests create two subscriptions or two charges.
- A cached entitlement is stale, so a paying user still sees ads or the paywall.
- A balance and its transaction record are updated separately and drift apart.

Decide before you build
- The server is the source of truth for "paid".
- A reconciliation job that compares the gateway's records with yours, and what happens to a mismatch.
- The automatic remedy when you took money and delivered nothing.

Check in the code
- `paid-not-delivered.1` A webhook handler that verifies the signature, is safe to receive twice, and is retried on failure.
- `paid-not-delivered.2` Orders move through explicit states (pending, paid, fulfilled, failed, refunded), enforced in one place.
- `paid-not-delivered.3` Server-side receipt validation or store server notifications for in-app purchases.
- `paid-not-delivered.4` A restore-purchases control. Entitlement refreshes when the app opens.
- `paid-not-delivered.5` Balance changes happen in one database transaction with their ledger entry.
- `paid-not-delivered.6` Double charges belong here too: one idempotency key per order and a pay button that disables while pending (see `payment-fails`).
- `paid-not-delivered.7` A paid order with no fulfilment after a set time raises an alert.
- `paid-not-delivered.8` Refunds go through the payment provider and are recorded in the same order states.
- `paid-not-delivered.9` (minor) The order screen shows payment state and fulfilment state separately.
- `paid-not-delivered.10` (minor) Receipts are sent by the server, not triggered by the app.

Try it
- Pay, then kill the app before it returns.
- Send the same webhook twice. Make the webhook fail once.
- Buy, reinstall, check the purchase. Buy on one device, open another.

## rewards-coupons

**Coupons, points, and rewards do not apply.** Business rules, not crashes, and people review them as bugs all the same.

Usual causes
- The rules are complicated (stacking, minimum spend, exclusions, per-user limits) and the app and server compute them differently.
- A coupon is accepted in the cart and rejected at payment, or the reverse.
- Points are credited by a background job that fails silently.
- Cancelling or refunding does not return the coupon or points.
- Expiry is compared in the wrong time zone.
- An in-store barcode or QR needs a connection the shop floor does not have.
- The promo field is missing on one platform, or the code is case- and space-sensitive.

Decide before you build
- The server computes the price. The app displays it.
- Stacking rules as a table: which combinations are allowed.
- What cancellation, refund, and partial refund do to coupons and points.
- A message for each rejection reason.

Check in the code
- `rewards-coupons.1` No price or discount arithmetic on the client that the server does not repeat.
- `rewards-coupons.2` Rejection reasons from the server reach the user.
- `rewards-coupons.3` Points are an append-only ledger of transactions, not one editable number.
- `rewards-coupons.4` A reversal path exists for cancel and refund.
- `rewards-coupons.5` Codes are trimmed and case-normalized. The barcode screen works offline.
- `rewards-coupons.6` Two simultaneous requests cannot use the same single-use coupon.
- `rewards-coupons.7` Every point and coupon change records the order that caused it.
- `rewards-coupons.8` (minor) The discount line names the coupon and the amount it took off.
- `rewards-coupons.9` (minor) Used and expired coupons stay visible in the user's list, marked as such.

Try it
- A coupon in its last hour. Two coupons. Coupon plus points.
- Cancel an order that used a coupon and points, then look at both balances.
- Open the barcode in airplane mode.

## cancel-refund

**Cannot cancel, refund, or leave.**

Usual causes
- No self-service cancellation, by choice.
- Cancellation is allowed only in some order states and the app does not say which.
- Refunds are processed out of sight, with no status.
- Subscriptions bought through the store are managed in store settings and the app does not link there.
- No account deletion. Both app stores require an in-app way to delete an account when the app lets people create one.
- Deletion removes the app's own rows and leaves the link at the login provider. The provider still lists the app as connected, and signing in again silently restores access instead of starting fresh.
- The token needed to disconnect at the provider was never stored, so deletion cannot do it.

Decide before you build
- A table: for each order state, can the user cancel, and what is refunded.
- Where the user sees refund progress.
- The account deletion flow and what data it removes.
- For each login provider: what deletion does on the provider's side, and what must be stored at sign-in to make that possible.

Check in the code
- `cancel-refund.1` A cancel action per state, and a reason shown when it is unavailable.
- `cancel-refund.2` The order screen shows refund status and expected timing.
- `cancel-refund.3` Settings has an account deletion entry that completes without contacting support.
- `cancel-refund.4` A link to manage the store subscription.
- `cancel-refund.5` Deleting an account also removes or anonymizes its content, files, and push registration, as the policy states.
- `cancel-refund.6` Cancelling states what will happen before the user confirms.
- `cancel-refund.7` (minor) Cancel and delete are reachable from settings in three taps or fewer.
- `cancel-refund.8` (minor) A subscription shows its next charge date and price where it can be cancelled.
- `cancel-refund.9` Deleting an account also disconnects the app at each login provider it used (revoking or unlinking the provider's tokens), not only in the app's own database.
- `cancel-refund.10` Whatever the provider needs for that disconnect (a refresh token, an access token, or a server key) is kept from sign-in and is still usable when the account is deleted.
- `cancel-refund.11` (minor) A provider's own "user removed this app" or "account deleted" notice is received and handled on the server.

Try it
- Cancel in every state. Request a refund and look for its status.
- Delete a test account from start to finish.
- Delete an account made with each social login, then check the provider's "connected apps" list and sign in again with the same provider.

Maintainer note
- Apple's account-deletion guidance says apps that use Sign in with Apple should revoke the user's tokens through its REST API when the account is deleted. Other providers have a matching call (an unlink or a token revoke). Names, inputs, and whether it is required differ per provider and change over time: confirm each in the provider's documentation.

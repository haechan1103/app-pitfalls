# Not a code bug, still your rating

Operations and support. Frequencies are in [index.md](index.md).
The causes and checks below are product and engineering guidance. They were not derived from the reviews, which only show the symptom.

Contents: [service-ops](#service-ops) · [support-unreachable](#support-unreachable)

## service-ops

**The service failed and the app took the blame.** The order never came, the item was wrong, the food was cold. For delivery and shopping apps these sit near the top of the "malfunction" reviews.

No code change makes a late courier on time. What the app controls is how the failure is experienced.

Usual causes of the one-star review
- The app said "delivered" and nothing arrived.
- A delay or cancellation happened and the user found out by waiting.
- Reporting the problem takes a search through menus, then a form, then silence.
- Arrival times are shown as a single confident number.
- Store hours and stock in the app do not match the shop.

Decide before you build
- List the five most likely operational failures for your service. Design the in-app path for each one.
- Which cases get an automatic refund or credit with no human involved.
- What counts as proof of delivery.

Check in the code
- `service-ops.1` The order screen has a "something is wrong" entry for every state.
- `service-ops.2` A cancellation or delay triggers a notification that says why.
- `service-ops.3` Refund or credit status is visible on the order.
- `service-ops.4` "Delivered" requires evidence (photo, code, signature).
- `service-ops.5` Arrival estimates are a range and update.
- `service-ops.6` Each status shown to users maps to a state the operations side actually sets.
- `service-ops.7` (minor) The order or request screen shows a timeline with times.
- `service-ops.8` (minor) The provider's or venue's contact details are on the order screen.

Try it
- Play the user whose order never arrived. Count the taps to a resolution.

## support-unreachable

**No way to reach a human.** Spread thinly across many different apps, usually as the second half of another complaint.

Usual causes
- Support sits behind login, so a locked-out user cannot reach it.
- A chatbot with no exit.
- A contact form that silently fails, or an address nobody reads.
- No context arrives with the request, so support's first reply is a list of questions.

Decide before you build
- One channel that works without signing in.
- A stated response time.
- Diagnostics attached automatically: app version, OS, device, account ID, last error.

Check in the code
- `support-unreachable.1` The login screen and error screens have a support entry.
- `support-unreachable.2` The contact form works in production and someone receives it.
- `support-unreachable.3` The support URL in the store listing is live.
- `support-unreachable.4` A bug or problem can be reported from inside the app, with a screenshot.
- `support-unreachable.5` (minor) A support request gives the user a reference, on screen or by email.
- `support-unreachable.6` (minor) The help page is reachable without signing in.

Try it
- Lock yourself out and try to get help.
- Submit the production contact form and see where it lands.

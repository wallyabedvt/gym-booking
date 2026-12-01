# Decisions (overrides)

Evidence: [`grill-transcript.md`](grill-transcript.md) (committed in `bfd1977`), generated from the raw export [`chat-history/02-grill.json`](../chat-history/02-grill.json). Line links open the transcript in plain view.

## Overrides (my answer differs from the agent's recommendation)

| Transcript line | Agent's recommendation | My decision | Reason |
|---|---|---|---|
| [L222](grill-transcript.md?plain=1#L222) | No waitlist; once a session reaches capacity, further bookings are rejected. | Staff can override capacity for a specific booking after an explicit confirmation (later limited to one extra booking, visibly marked on the roster). Normal bookings are still rejected when full. | Real front-desk need: staff sometimes squeeze in a regular member. A confirmed, capped override covers that without building a waitlist. |
| [L234](grill-transcript.md?plain=1#L234), [L324](grill-transcript.md?plain=1#L324) | Simple member record only: no membership plans, dues, payment status, or eligibility rules. | Members get an active/inactive status. Inactive members can't be booked into new sessions; their existing bookings stay. | Staff shouldn't be able to book someone whose membership has lapsed. A status flag gives that eligibility rule without plans, dues, or payments, which are out of scope. |
| [L336](grill-transcript.md?plain=1#L336) | Reject a booking that overlaps another active booking for the same member. | No member overlap check; one active booking per session is enough. | Scope/testing trade-off: staff book members in person and double-booking is rare, so time-range logic and its edge-case tests (e.g. back-to-back classes) aren't worth the extra scope. |
| [L386](grill-transcript.md?plain=1#L386) | Each scheduled class has its own free-text title; no reusable class catalog. | Add a class type list (name, description); each session picks a type. Still no recurring series. | Data consistency: prevents "Yoga" vs "yoga" duplicates, lets staff see all sessions of one type, and gives a clean join for reporting. |
| [L398](grill-transcript.md?plain=1#L398) | Sessions are canceled (kept, with active bookings marked canceled) rather than removed. | A session with no bookings can be truly deleted; a session with bookings can't be deleted and is canceled instead. | Staff need to fix mistakes (e.g. a session created on the wrong date), and the project requires real delete operations, while booking history is still preserved. |
| [L410](grill-transcript.md?plain=1#L410) | One staff account/role (staff sign-in). | No login at all. | The app runs locally on the front-desk computer and deployment is out of scope, so authentication adds password handling and route protection without a real need. It would be the first thing to add if deployed. |

## Accepted recommendations with a documented alternative

| Transcript line | Agent's recommendation | My decision | Alternative weighed and why rejected |
|---|---|---|---|
| [L179](grill-transcript.md?plain=1#L179) | Staff-only app, no member self-service accounts. | Accepted. | Member logins: rejected because login, passwords, and permissions would add several issues and push past the 6–12 issue scope. |
| [L307](grill-transcript.md?plain=1#L307) | At most one booking beyond stated capacity. | Accepted. | Unlimited staff overbooking: rejected because a hard cap of one is safer and easy to test. |
| [L330](grill-transcript.md?plain=1#L330) | Keep canceled bookings as history; member can rebook if there is room. | Accepted, with the one-active-booking rule counting only non-canceled bookings. | Deleting the booking row on cancel (simpler unique key): rejected because staff would lose cancellation history. |
| [L342](grill-transcript.md?plain=1#L342) | No new bookings or cancellations after session start. | Accepted. | A late walk-in grace period: rejected because it adds a setting and "nothing after start time" is clearer and easier to test. |

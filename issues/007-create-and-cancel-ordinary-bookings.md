## What to build

Give staff a complete ordinary booking workflow that creates active bookings only for eligible members and records individual cancellations and rebooking history without ever erasing attribution.

## Acceptance criteria

- [ ] Staff can create a booking for an active member in a class session before the session starts.
- [ ] Booking an inactive member or booking twice with the same active member/session pair is rejected with clear feedback.
- [ ] Ordinary booking is rejected when active bookings have reached session capacity.
- [ ] The database prevents duplicate active bookings even through concurrent or alternate requests while still permitting canceled history and later rebooking.
- [ ] Canceling an active booking at least once before session start records cancellation time and an individual-cancellation source.
- [ ] Canceling a booking frees one spot and the member can be booked again if the session still has capacity.
- [ ] Booking and cancellation are prohibited at or after session start.
- [ ] Canceled bookings remain in roster history and active and canceled status are clearly distinguished.
- [ ] Application-level MySQL tests cover duplicate active bookings, canceled-history rebooking, capacity, inactive members, and start-time boundaries.

## Blocked by

- [Issue 004: Manage members](004-manage-members.md)
- [Issue 005: Schedule class sessions and view rosters](005-schedule-sessions-and-view-rosters.md)

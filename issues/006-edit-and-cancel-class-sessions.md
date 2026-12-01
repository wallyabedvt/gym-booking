## What to build

Complete the class session lifecycle by allowing staff to correct session details before start, permanently delete unbooked session mistakes, and cancel sessions that have booking history while retaining the schedule and roster history.

## Acceptance criteria

- [ ] Staff can edit a session’s class type, instructor, start/end times, and capacity before it starts.
- [ ] Session edits revalidate end-after-start, active instructor availability, and instructor overlap rules.
- [ ] Capacity edits preserve active bookings and do not silently create an implicit over-capacity booking.
- [ ] A class session with no booking history can be permanently deleted.
- [ ] A class session with booking history cannot be permanently deleted and shows a clear cancellation/deletion explanation.
- [ ] Canceling a session with history retains the session and marks every active booking canceled with the session-cancellation source.
- [ ] Editing or canceling is prohibited at or after the session start time.
- [ ] Application-level MySQL tests cover just-before, exactly-at, and after-start boundaries plus deletion and history preservation.

## Blocked by

- [Issue 005: Schedule class sessions and view rosters](005-schedule-sessions-and-view-rosters.md)

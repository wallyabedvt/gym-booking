## What to build

Complete the bounded exceptional booking workflow. When ordinary capacity is full, staff must explicitly confirm exactly one additional booking; the roster must identify it clearly, and later capacity changes must never create an exception implicitly (an existing explicitly confirmed exception may remain).

## Acceptance criteria

- [ ] Staff receive an explicit confirmation step before creating an over-capacity booking for a full session.
- [ ] The exception creates at most one visibly marked active over-capacity booking per session.
- [ ] A second over-capacity request is rejected even if staff confirms it.
- [ ] Ordinary bookings stay rejected while active bookings are at or above capacity, including when the one explicit exception exists.
- [ ] A capacity edit is rejected or adjusted with clear feedback if it would lower capacity below the active booking count, except the existing explicit extra booking may permit capacity to be active-bookings-minus-one.
- [ ] A capacity edit never converts an ordinary session into an implicit over-capacity booking or creates a second exception.
- [ ] Application-level MySQL tests cover first override, second override rejection, cancellation of the override, rebooking, and capacity-edit guards.

## Blocked by

- [Issue 006: Edit and cancel class sessions](006-edit-and-cancel-class-sessions.md)
- [Issue 007: Create and cancel ordinary bookings](007-create-and-cancel-ordinary-bookings.md)

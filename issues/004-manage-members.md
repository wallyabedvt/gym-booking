## What to build

Give staff an end-to-end member workflow for creating, editing, deactivating, and guarded-deleting members. Member names and contact details may be duplicated, and historical bookings must remain attributable.

## Acceptance criteria

- [ ] Staff can create and update a member with a required trimmed name and optional phone or email.
- [ ] Duplicate names and duplicate or shared contact details are allowed.
- [ ] Malformed email addresses are rejected on the form and produce no database change.
- [ ] Staff can deactivate a member; the member remains in history but cannot receive new bookings.
- [ ] Staff can delete a member with no booking history.
- [ ] Deletion of a member referenced by any booking is blocked with a clear message.
- [ ] Creation, edit, deactivate, and delete operations use POST forms and application-level MySQL tests cover the workflows.

## Blocked by

- [Issue 001: Create the MySQL application foundation](001-mysql-application-foundation.md)

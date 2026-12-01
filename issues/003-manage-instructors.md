## What to build

Give staff an end-to-end instructor workflow for creating, editing, deactivating, and guarded-deleting instructors. Instructor data must preserve existing session history while preventing inactive instructors from new assignments.

## Acceptance criteria

- [ ] Staff can create and update an instructor with a required trimmed name and optional phone or email.
- [ ] Malformed email addresses are rejected on the form and do not change the database.
- [ ] Staff can deactivate an instructor; the instructor is unavailable for new or changed sessions but remains associated with existing sessions.
- [ ] Staff can delete an instructor who is not referenced by any class session.
- [ ] Deletion of a referenced instructor is blocked with a clear message that preserves session history.
- [ ] Creation, edit, deactivate, and delete operations use POST forms and application-level MySQL tests cover the workflows.

## Blocked by

- [Issue 001: Create the MySQL application foundation](001-mysql-application-foundation.md)

## What to build

Give staff an end-to-end class type workflow for creating, editing, deactivating, and guarded-deleting reusable class types. Staff should receive clear form and action feedback for validation, duplicate names, inactive options, and referenced records.

## Acceptance criteria

- [ ] Staff can create a class type with a required trimmed name and optional description.
- [ ] Names are unique after trimming and case-insensitive comparison, so names such as `Yoga` and ` yoga ` are rejected.
- [ ] Staff can rename a class type and the current name appears wherever existing or historical sessions display it.
- [ ] Staff can deactivate a class type; it is unavailable for new sessions but existing sessions remain visible and bookable.
- [ ] Staff can delete an unreferenced class type and receive a clear block message when a session references it.
- [ ] Creation, rename, deactivate, and delete operations use POST forms and invalid input produces no database change.
- [ ] Application-level MySQL tests cover the observable class type workflows and validation rules.

## Blocked by

- [Issue 001: Create the MySQL application foundation](001-mysql-application-foundation.md)

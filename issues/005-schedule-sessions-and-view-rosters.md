## What to build

Provide the staff-facing class schedule and a complete session-scheduling workflow. Staff must be able to create one-off class sessions from active class types and instructors, see current booking counts, and open each session’s roster.

## Acceptance criteria

- [ ] Staff can view upcoming class sessions with each session’s current class type, instructor, start time, end time, capacity, and active booking count.
- [ ] Staff can open a session’s roster and see its active and canceled booking history clearly.
- [ ] Staff can create a class session with one class type, one instructor, valid local start/end times, and a capacity of at least 1.
- [ ] End-before-start, equal-time, missing-time, and unparseable-time input are rejected with clear form feedback.
- [ ] Inactive class types and instructors are unavailable for new sessions.
- [ ] Existing sessions remain displayed and bookable after their class type or instructor is deactivated.
- [ ] Creating a session for an instructor who overlaps another session is rejected; exact back-to-back sessions are allowed.
- [ ] Member schedule overlaps are not checked.
- [ ] Scheduling operations use POST forms and application-level MySQL tests cover these workflows.

## Blocked by

- [Issue 002: Manage class types](002-manage-class-types.md)
- [Issue 003: Manage instructors](003-manage-instructors.md)

## Problem Statement

The front-desk staff at a small gym need a reliable way to manage instructors, members, class types, and the class schedule. Without a shared booking workflow, staff can lose track of who is signed up, duplicate a member’s booking, or exceed a session’s capacity without an explicit decision. They also need to preserve booking history when a member cancels or a session is canceled.

The current repository is a generic Flask template and does not yet implement the gym’s domain workflows or MySQL persistence.

## Solution

Build a simple browser-based, staff-operated class booking app using Flask and the gym’s local MySQL database through PyMySQL. Staff can manage members, instructors, class types, and one-off class sessions; book eligible members into sessions; view rosters; and cancel bookings or sessions.

The app enforces the agreed scheduling and capacity rules, preserves relevant history, and gives staff clear feedback when an operation is not allowed. The app runs locally on the front-desk computer and has no login or member-facing portal.

## User Stories

1. As front-desk staff, I want to see scheduled class sessions and their current booking counts, so that I can understand the gym’s upcoming schedule at a glance.
2. As front-desk staff, I want to open a class session’s roster, so that I can see which members are signed up.
3. As front-desk staff, I want to create a class type with a name and description, so that sessions can use consistent class names.
4. As front-desk staff, I want duplicate class-type names to be rejected after trimming whitespace and ignoring case, so that “Yoga” and “ yoga ” cannot become separate types.
5. As front-desk staff, I want to rename a class type, so that its current name is consistent wherever that type is shown, including historical sessions.
6. As front-desk staff, I want to deactivate a class type, so that it cannot be selected for new sessions while existing sessions remain available.
7. As front-desk staff, I want to delete a class type that no session references, so that I can remove unused setup data.
8. As front-desk staff, I want deletion of a referenced class type to be blocked with a clear message, so that historical and scheduled sessions remain intact.
9. As front-desk staff, I want to create and update instructor records with a required name and optional phone or email, so that I can manage who teaches sessions.
10. As front-desk staff, I want to deactivate an instructor, so that they cannot be assigned to new or changed sessions while existing sessions remain bookable.
11. As front-desk staff, I want to delete an instructor who is not referenced by any session, so that unused records can be removed.
12. As front-desk staff, I want deletion of an instructor assigned to any session to be blocked with a clear message, so that session history is preserved.
13. As front-desk staff, I want the app to reject overlapping sessions assigned to the same instructor, so that an instructor is not scheduled to teach two sessions at once.
14. As front-desk staff, I want back-to-back sessions for the same instructor to be allowed when one ends as the next begins, so that a valid sequential schedule is possible.
15. As front-desk staff, I want to create and update member records with a required name and optional phone or email, so that I can identify members when booking them.
16. As front-desk staff, I want duplicate member names and shared contact details to be allowed, so that families or members with shared contact information can be represented.
17. As front-desk staff, I want to deactivate a member, so that they cannot receive new bookings while their existing bookings and history remain.
18. As front-desk staff, I want to delete a member who has no bookings, so that unused records can be removed.
19. As front-desk staff, I want deletion of a member referenced by any booking to be blocked with a clear message, so that booking history remains attributable.
20. As front-desk staff, I want to schedule a one-off class session by choosing a class type and instructor and entering its local start time, end time, and capacity, so that each scheduled occurrence has a clear roster and limit.
21. As front-desk staff, I want invalid session times to be rejected when the end is not after the start, so that the schedule represents a valid time interval.
22. As front-desk staff, I want each session to have exactly one instructor, so that responsibility for teaching the session is clear.
23. As front-desk staff, I want inactive class types and instructors to be unavailable for new sessions and new assignments, so that retired options are not accidentally scheduled.
24. As front-desk staff, I want sessions using a subsequently deactivated class type or instructor to remain visible and bookable, so that deactivation does not silently disrupt existing sessions.
25. As front-desk staff, I want to edit a session’s type, time, instructor, or capacity before it starts, so that I can correct schedule changes.
26. As front-desk staff, I want time and instructor edits to be revalidated, so that edits cannot create an invalid time interval or an instructor overlap.
27. As front-desk staff, I want a class-type change on a session to be reflected wherever that session is displayed, so that the roster and schedule use the current session details.
28. As front-desk staff, I want capacity edits to preserve all active bookings and the one explicitly approved extra booking at most, so that changing capacity cannot silently create an over-capacity session.
29. As front-desk staff, I want to permanently delete a session that has never had a booking, so that schedule-entry mistakes can be removed.
30. As front-desk staff, I want deletion of a session with any booking history to be blocked, so that booking history is not erased.
31. As front-desk staff, I want to cancel a session that has booking history, so that the schedule records that it will not take place.
32. As front-desk staff, I want canceling a session to mark its active bookings as canceled while retaining the session and booking records, so that the reason for the empty roster is clear.
33. As front-desk staff, I want to create a booking for an active member in a class session, so that the member appears on that session’s roster.
34. As front-desk staff, I want bookings for inactive members to be rejected, so that only eligible members can join new sessions.
35. As front-desk staff, I want the app to reject a second active booking for the same member in the same session, so that one member cannot consume multiple spots in that session.
36. As front-desk staff, I want the one-active-booking rule enforced by the database as well as the application, so that duplicate active bookings cannot be created through concurrent or alternate requests.
37. As front-desk staff, I want ordinary bookings to be rejected when a session has reached capacity, so that the stated capacity remains meaningful.
38. As front-desk staff, I want to explicitly confirm one additional booking when a session is full, so that I can accommodate an exceptional member when needed.
39. As front-desk staff, I want the permitted extra booking to be visibly marked and limited to one active extra booking per session, so that the roster makes the exception clear and bounded.
40. As front-desk staff, I want changing a session’s capacity never to create an over-capacity booking implicitly, so that only an explicitly confirmed booking can use the exception.
41. As front-desk staff, I want canceled bookings to remain in history with a cancellation time and source, so that I can distinguish an individual booking cancellation from a session cancellation.
42. As front-desk staff, I want canceling a booking to free its spot, so that another eligible member can book it.
43. As front-desk staff, I want a member to be bookable again after a prior booking was canceled, so that a cancellation does not permanently prevent rebooking.
44. As front-desk staff, I want booking and cancellation changes to stop when a session starts, so that the roster is stable once the session begins.
45. As front-desk staff, I want overlapping bookings for the same member to be allowed, so that the app does not add member time-conflict checks to this project.
46. As front-desk staff, I want clear explanations when booking, editing, cancellation, or deletion is rejected, so that I know what needs to change.
47. As front-desk staff, I want invalid form input (a blank name, a capacity that is not a whole number of at least 1, a malformed email, or a missing or unparseable date/time) rejected with a clear message on the form, so that bad data never reaches the database.

## Implementation Decisions

- Use the existing Flask application and server-rendered browser UI; add the domain and persistence behavior needed for class types, instructors, members, class sessions, and bookings.
- Persist domain records in the local MySQL database through PyMySQL. Do not substitute SQLite for the application database.
- Declare the full database schema in `db/schema.sql` (all tables with primary keys, foreign keys, and the constraints described here) and provide `db/seed.sql` with demo data similar in style to a SQL dump: several class types, instructors, and members (including an inactive one), upcoming sessions, and bookings that include at least one canceled booking and one staff-confirmed over-capacity booking. A fresh clone must run by loading these two files into MySQL and starting the app with one command documented in the README.
- A class type is a reusable named category with a description. Its name is unique after trimming and case-insensitive comparison. Sessions refer to the shared class type, so renaming it changes the displayed name for historical sessions as well.
- A class session is one dated occurrence, not a recurring series. It references one class type and one instructor and has local start/end times and a capacity. The end must be after the start.
- Class types, instructors, and members have active/inactive status. Inactive class types cannot be selected for new sessions, inactive instructors cannot be newly assigned, and inactive members cannot receive new bookings. Existing sessions and booking history remain available where specified.
- Members and instructors require a name and may have phone and email contact details. Names and contact details are not unique.
- Validate every form on the server, not only in the browser. Names (member, instructor, class type) are required and must not be blank after trimming; capacity must be a whole number of at least 1; an email, when provided, must be a valid email format; start and end must be valid date-times. Invalid input is rejected without changing the database, and the form is shown again with a clear message.
- A class type, instructor, or member may be hard-deleted only when no session or booking references it. Otherwise, block deletion with a clear message and allow staff to deactivate it instead.
- A session with no booking history may be hard-deleted. A session with any booking history cannot be hard-deleted; it can be canceled and retained. Canceling a session marks its active bookings canceled.
- Session time, type, instructor, and capacity may be edited before the session starts. Time edits must have an end after the start; instructor changes must use an active instructor and must not overlap another session assigned to that instructor. Back-to-back sessions are allowed. Member schedule overlaps are not checked.
- Capacity represents ordinary spots. Normal bookings are rejected when active bookings reach capacity. Staff may explicitly confirm and visibly mark one additional active booking per session. A capacity edit cannot create an implicit override; absent an existing explicitly marked extra booking, capacity must be at least the active-booking count. If one explicit extra booking already exists, capacity may be no lower than active bookings minus one.
- A booking links one member to one class session. Only active members may receive new bookings, and each member may have at most one active booking per session. Canceled bookings remain as history and do not count toward capacity or the active-booking uniqueness rule. Rebooking creates a new active booking.
- Enforce the one-active-booking invariant at the database level using a MySQL-compatible constraint strategy that still permits canceled history and subsequent rebooking.
- Canceled booking history includes the cancellation time and a source distinguishing an individual booking cancellation from cancellation caused by canceling the session. Staff identity is not recorded because the app has no sign-in.
- No booking or cancellation changes are allowed at or after the session start time.
- The app has no authentication or authorization roles. It is intended to run locally on the front-desk computer; adding access control is a prerequisite if the app is later deployed.
- Security baseline: every SQL statement uses parameterized queries, never string formatting or concatenation of user input; database credentials come from environment variables or a git-ignored `.env` file and are never hard-coded or committed; every action that changes data (create, edit, delete, deactivate, book, cancel) is a POST form submission, never a GET link.
- There is no waitlist, attendance/check-in/no-show workflow, member portal, recurring schedule, payment flow, or member schedule-conflict check.

## Testing Decisions

- Test observable application behavior, not internal helper calls or implementation-specific structure. Assert user-visible responses and the resulting MySQL state.
- Use Flask’s test client against an isolated MySQL test database to exercise staff workflows at the application boundary. Do not run destructive tests against the local application database.
- Time-dependent rules (no booking or cancellation at or after session start; editing only before start) must read the current time from a single replaceable source rather than calling the system clock inside the logic, so tests can set "now" explicitly. Tests cover a moment just before, exactly at, and after a session’s start time.
- Cover record creation, edits, deactivation, guarded deletion, session scheduling, rosters, booking and cancellation, session cancellation, and history preservation.
- Exercise the key rules through application workflows: case-insensitive class-type uniqueness; end-after-start validation; instructor overlap rejection and exact back-to-back acceptance; member overlaps allowed; inactive-member booking rejection; duplicate active-booking rejection with canceled-history rebooking; normal capacity rejection; one explicit extra booking and rejection of a second; capacity-edit guards; and the start-time boundary for booking/cancellation; and server-side rejection of invalid form input (blank names, zero or non-numeric capacity, malformed email or dates) with no database change.
- Verify that inactive types and instructors do not invalidate existing sessions, and that deleting referenced records is blocked while unreferenced records can be removed.
- No automated test suite or comparable route/database test prior art currently exists; the tests directory contains only a placeholder. Establish the first application-level integration tests for these workflows.

## Out of Scope

- Payments, dues, membership plans, and payment-status or plan-based eligibility rules.
- Paid external APIs and deployment.
- Member self-service, member accounts, staff sign-in, passwords, and granular permissions.
- Recurring class series, waitlists, attendance, check-in, and no-show tracking.
- Member booking-overlap detection.
- More than one active over-capacity booking per session or unbounded overbooking.

## Further Notes

- This PRD describes intended product behavior; the current repository is still a generic Flask template and does not yet implement the domain or MySQL workflows.
- The project scope should remain approximately 6–12 issues, sequenced by dependency in the local Markdown issue tracker.
- The app is intentionally unauthenticated only because it is local and deployment is out of scope. If that boundary changes, access control must be addressed before deployment.

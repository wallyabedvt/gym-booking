## What to build

Replace the generic template setup with a runnable Flask gym booking application backed by local MySQL through PyMySQL. A fresh clone must be able to load the declared schema and demo data, start the app, and run an isolated application-level test suite using one documented setup flow.

## Acceptance criteria

- [ ] The app loads database credentials from environment variables or a git-ignored `.env` file and never contains hard-coded credentials.
- [ ] `db/schema.sql` declares the complete gym domain schema with primary keys, foreign keys, status fields, constraints, and database-level duplicate-active-booking protection.
- [ ] `db/seed.sql` provides demo class types, instructors, members (including at least one inactive member), upcoming sessions, active and canceled bookings, and at least one staff-confirmed over-capacity booking.
- [ ] The README documents loading the schema and seed into MySQL and starting the app with one documented command.
- [ ] Flask’s test client uses an isolated MySQL test database and never destructive-tests the application database.
- [ ] Time-based rules read the current time from one replaceable source so tests can set "now"; application logic never calls the system clock directly.
- [ ] Data-changing routes use POST form submissions and every SQL statement uses parameterized queries.

## Blocked by

- None - can start immediately

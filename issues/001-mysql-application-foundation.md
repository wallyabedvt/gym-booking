## What to build

Replace the generic template setup with a runnable Flask gym booking application backed by local MySQL through PyMySQL. A fresh clone must be able to load the declared schema and demo data, start the app, and run an isolated application-level test suite using one documented setup flow.

## Acceptance criteria

- [ ] The app loads database credentials from environment variables or a git-ignored `.env` file and never contains hard-coded credentials.
- [ ] `db/schema.sql` declares the complete gym domain schema with primary keys, foreign keys, status fields, constraints, and database-level duplicate-active-booking protection.
- [ ] `db/seed.sql` provides demo class types, instructors, members, upcoming sessions, active and canceled bookings, and at least one staff-confirmed over-capacity booking.
- [ ] The README documents loading MySQL, starting the app, and accessing it locally with the fewest practical commands.
- [ ] Flask’s test client uses an isolated MySQL test database and never destructive-tests the application database.
- [ ] Data-changing routes use POST form submissions and every SQL statement uses parameterized queries.

## Blocked by

- None - can start immediately

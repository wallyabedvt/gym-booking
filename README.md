# Gym Booking

A local Flask and MySQL staff app for managing gym class types, instructors,
members, class sessions, and bookings.

## Setup

1. Install Python dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set the local MySQL credentials.
   `.env` is git-ignored.

3. Create the application database, load the schema, and load demo data:

   ```powershell
   py scripts/setup_mysql.py --with-seed
   ```

4. Start the app:

   ```powershell
   py run.py
   ```

Open `http://127.0.0.1:5000`.

## Direct MySQL loading

```sql
CREATE DATABASE gym_booking CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE gym_booking;
SOURCE db/schema.sql;
SOURCE db/seed.sql;
```

## Tests

Tests use an isolated MySQL database named by `TEST_MYSQL_DATABASE`
(default `gym_booking_test`), which they create, load from `db/schema.sql`
and `db/seed.sql`, and drop. Run:

```powershell
py -m pytest
```

The test configuration refuses to use a database name that does not contain
`test`. Destructive test setup is limited to that isolated database.

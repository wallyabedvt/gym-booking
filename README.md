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

Set `TEST_MYSQL_DATABASE` to an isolated database name containing `test`, then
run:

```powershell
$env:TEST_MYSQL_DATABASE="gym_booking_test"
py -m pytest
```

The test configuration refuses to use a database name that does not contain
`test`. Destructive test setup is limited to that isolated database.

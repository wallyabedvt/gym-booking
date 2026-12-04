# Gym Booking

**Video demonstration:** [Watch the gym booking demo](https://youtu.be/dsInQeDHGW0)

The video shows the original repository URL. The same [D6 fix commit](https://github.com/wallyabedvt/gym-booking-submission/commit/683cb15f95349a07a34c37bcf01ff9d07e211bb8) is available in this repository.

A local, staff-operated web app for a small gym's front desk: manage class types, instructors, and members, schedule one-off class sessions, and book members into sessions with capacity rules, a single staff-confirmed over-capacity booking, and full cancellation history.

Built with **Python Flask** and **MySQL** (PyMySQL, raw parameterized SQL) using spec-driven development with an AI coding agent (GitHub Copilot) and the course skills: `/setup-repo` → `/grill-with-docs` → `/to-prd` → `/to-issues` → `/implement`.

## Run it

Requirements: Python 3.11+, a local MySQL 8 server.

```powershell
git clone https://github.com/wallyabedvt/gym-booking-submission.git
cd gym-booking-submission
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # then set MYSQL_PASSWORD (and SECRET_KEY) in .env
python scripts/setup_mysql.py --reset --with-seed
```

**Run command:**

```powershell
python run.py
```

Open http://127.0.0.1:5000. `.env` is git-ignored; credentials are never stored in the code.

Demo sessions in `db/seed.sql` are scheduled 1–3 days after the moment the data is loaded. Run `python scripts/setup_mysql.py --reset --with-seed` again to get fresh demo data.

## Tests

```powershell
python -m pytest
```

Tests use the Flask test client against an isolated MySQL database (`TEST_MYSQL_DATABASE`, default `gym_booking_test`), which they create from `db/schema.sql` and `db/seed.sql` and then drop. The test setup refuses any database name that doesn't contain `test`.

## Features

| Area | What staff can do |
|---|---|
| Class types | Create, rename, deactivate, delete (blocked while sessions use it); names unique ignoring case and spaces |
| Instructors | Create, edit, deactivate, delete (blocked while assigned); overlapping sessions for one instructor are rejected, back-to-back allowed |
| Members | Create, edit, deactivate, delete (blocked once they have any booking history); inactive members can't be booked |
| Sessions | Schedule, edit and cancel before start; delete only if never booked; cancel keeps history and cancels its bookings |
| Bookings | Book and cancel before start; one active booking per member per session (enforced in the database); rebook after cancelling; full sessions reject ordinary bookings; one explicitly confirmed, visibly marked over-capacity booking per session |

## Database

`db/schema.sql` declares five tables with primary keys, foreign keys, and constraints:

- `class_types` 1–many `class_sessions`, `instructors` 1–many `class_sessions`
- `members` many–many `class_sessions` through `bookings`

`db/seed.sql` loads demo data.

## Project documents

| File | What it is |
|---|---|
| [docs/grill-transcript.md](docs/grill-transcript.md) | Grill session transcript (raw export: `chat-history/02-grill.json`) |
| [docs/decisions.md](docs/decisions.md) | My overrides of the agent's recommendations |
| [docs/prd.md](docs/prd.md) | Product requirements (raw version: commit `c2dce23`) |
| [docs/prd-changelog.md](docs/prd-changelog.md) | My substantive PRD edits |
| [issues/](issues/) | Issues from `/to-issues` (raw: `df2a62b`, corrected: `11b71e9`) |
| [docs/defects.md](docs/defects.md) | Defects I caught in the agent's code, each with a fix commit |
| [docs/reflection.md](docs/reflection.md) | Reflection on AI-assisted spec-driven development |
| [chat-history/](chat-history/) | Exported agent chat sessions |

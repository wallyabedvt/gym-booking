# Issue tracker

Issues are tracked as local markdown files. Do not use GitHub Issues or labels.

- PRD: `docs/prd.md`
- Issues: `issues/NNN-short-slug.md` (zero-padded number and short slug)
- Numbering: assign numbers in dependency order.
- Blockers: reference the blocking issue number.

## Project context

The app is a Python Flask web app backed by local MySQL at `127.0.0.1:3306` via PyMySQL.

Out of scope: payments, paid external APIs, and deployment.

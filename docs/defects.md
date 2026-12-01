# Defects caught

Raw agent output for issue 001: commit `2dfb182`.

| ID | Issue | What was wrong | How I caught it | Fix commit |
|---|---|---|---|---|
| D1 | [001](../issues/001-mysql-application-foundation.md) | `app/config.py` fell back to a hard-coded `SECRET_KEY` ("development-only-secret") when `.env` didn't set one. Security problem; violates the PRD security baseline (no hard-coded secrets). | Read `app/config.py` while reviewing the issue 001 diff. | [`d6d4dcc`](https://github.com/wallyabedvt/gym-booking/commit/d6d4dcc) |
| D2 | [001](../issues/001-mysql-application-foundation.md) | The only MySQL test silently skipped unless `TEST_MYSQL_DATABASE` was set by hand, so plain `pytest` reported green (1 passed, 1 skipped) without ever touching MySQL. Fails the PRD testing decision (tests run against an isolated MySQL test database). The agent's own summary called validation "green". | Ran `python -m pytest` locally: 1 passed, 1 skipped; read `tests/conftest.py` and saw the `pytest.skip`. | [`194a7b4`](https://github.com/wallyabedvt/gym-booking/commit/194a7b4) |
| D3 | [001](../issues/001-mysql-application-foundation.md) | Only the home page body was replaced; the shared layout still showed the coffee-shop "Business Casual" theme with nav links to Products, Store, and Register (pages that don't exist; "Register" implies member sign-up, which the PRD rules out), and `/about` still served "About Our Cafe". Issue 001 says to replace the generic template. | Opened http://127.0.0.1:5000 in the browser after setup. | [`fce8403`](https://github.com/wallyabedvt/gym-booking/commit/fce8403) |

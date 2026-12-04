# PantryShare: Version 8 (Final Build)

PantryShare helps a community pantry track surplus food available for collection. This repository contains the complete, runnable Flask application, SQLite database, templates, tests, and security documentation.

## Features and Security Objectives

- **Inventory CRUD:** Create, read, update, search, and delete food listings stored in SQLite.
- **Role-Based Access Control:** Coordinators manage listings and view audit events. Volunteers can only view and search listings.
- **Authentication:** Passwords are hashed with Werkzeug adaptive hashing (`generate_password_hash` / `check_password_hash`). Generic login errors prevent account enumeration.
- **SQL Injection Prevention:** All database queries use parameterized SQLite statements with server-side validation.
- **CSRF and XSS Protection:** All POST requests validate a session-bound CSRF token with `hmac.compare_digest`. Jinja autoescaping prevents stored XSS.
- **Login Throttling and Audit Log:** Repeated failed logins are throttled per normalized username and hashed client address. Inventory changes are logged to `audit_log`.
- **Hardened Headers:** Responses set Content Security Policy, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and `Cache-Control: no-store`.

## Project Structure

- `app.py`: Flask application, SQLite schema, CLI commands, and security controls.
- `templates/`: Server-rendered HTML templates (`base.html`, `index.html`, `item_form.html`, `login.html`, `audit.html`).
- `static/style.css`: Stylesheet for the web interface.
- `tests/test_app.py`: Automated functional and security regression tests.
- `instance/pantryshare.sqlite`: SQLite database file.
- `SECURITY.md`: Security requirements, architecture diagram, threat table, and demonstration script.
- `ARCHITECTURE.md`: Layers, components, and database tables.
- `DEMO.md`: Step-by-step script for the video demonstration.
- `VERSION.md`: Final milestone notes.
- `requirements.txt` and `requirements-dev.txt`: Runtime and SAST dependencies.

## Setup and Run

Requirements: Python 3.10 or later. From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app app init-db
python -m flask --app app seed-demo
python -m flask --app app run
```

Open `http://127.0.0.1:5000`. `seed-demo` creates `demo-coordinator` and `demo-volunteer`, prints their generated passwords once, and refuses to overwrite existing accounts.

## Usage Guidelines

1. Sign in with a demo account. The username and role appear in the top bar.
2. Coordinator: select **Add a listing**, fill in name, quantity, unit, location, and best-before date, then save. Use **Edit** or **Delete** on a row to change or remove it. Open **Audit events** to see who changed what and when.
3. Volunteer: browse the listings table and use the search box to filter by name or location. Write controls are not shown, and the server returns `403` for write URLs.
4. Select **Sign out** to end the session. Sign-out is a CSRF-protected POST.
5. To add another account, run `python -m flask --app app create-user` and follow the prompts.
6. Set `COOKIE_SECURE=1` when serving over HTTPS. The local HTTP demo uses the default of `0`.

## Testing and Static Analysis

Run the automated test suite from the repository root:

```powershell
python -m unittest discover -s tests -v
```

Run Bandit static analysis (SAST):

```powershell
python -m pip install -r requirements-dev.txt
python -m bandit -r app.py
```

## Security Demonstration Checklist

1. Sign in as `demo-coordinator` to create, edit, search, and delete a listing, then inspect **Audit events**.
2. Sign in as `demo-volunteer` and verify write controls are hidden and direct requests to `/items/new` return `403`.
3. Try `' OR '1'='1` in the login username field to demonstrate parameterized SQL and password hash verification.
4. Submit a POST form without `csrf_token` to observe `400`.
5. Repeat wrong passwords five times to trigger login throttling.
6. Inspect HTTP response headers in browser developer tools.

## Testing Process and Key Findings

- **Functional and security unit tests (`unittest`):** 6 tests cover sign-in, role checks, CRUD persistence, CSRF rejection, SQL-like login input, HTML escaping, and response headers. Result: 6 of 6 passed.
- **SAST (Bandit):** `bandit -r app.py` reported 0 issues at low, medium, and high severity.
- **Manual end-to-end checks against the running server:** 23 checks passed, including SQL injection login attempt rejected with `401`, POST without CSRF token rejected with `400`, volunteer write and audit requests rejected with `403`, stored `<script>` text rendered escaped, and login throttling after repeated wrong passwords.
- **Open items:** throttling state lives in the local SQLite file, so it does not cover several app instances. The Flask development server is for local use only. A dependency audit such as `pip-audit` is a deployment step.

## Contributions and References

The application code, database schema, templates, tests, and documentation in this repository are the author's own work. It uses the following open-source projects and guidance:

[1] Pallets Projects, "Flask documentation (3.x)," 2024. [Online]. Available: https://flask.palletsprojects.com/

[2] Pallets Projects, "Werkzeug: Utilities, password hashing (generate_password_hash, check_password_hash)," 2024. [Online]. Available: https://werkzeug.palletsprojects.com/en/stable/utils/

[3] Pallets Projects, "Jinja template designer documentation, HTML escaping," 2024. [Online]. Available: https://jinja.palletsprojects.com/

[4] SQLite Consortium, "SQLite documentation," 2024. [Online]. Available: https://www.sqlite.org/docs.html

[5] PyCQA, "Bandit: A tool designed to find common security issues in Python code," 2024. [Online]. Available: https://bandit.readthedocs.io/

[6] OWASP Foundation, "OWASP Top 10:2021," 2021. [Online]. Available: https://owasp.org/Top10/

[7] OWASP Foundation, "Cross-Site Request Forgery Prevention Cheat Sheet," OWASP Cheat Sheet Series. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html

[8] OWASP Foundation, "Password Storage Cheat Sheet," OWASP Cheat Sheet Series. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html

[9] OWASP Foundation, "HTTP Security Response Headers Cheat Sheet," OWASP Cheat Sheet Series. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html

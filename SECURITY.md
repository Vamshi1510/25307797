# PantryShare security notes

This document supports the project report and demonstration. It describes the local educational build, not a claim of production certification.

## Security requirements and completion

| ID | Requirement | Status |
|---|---|---|
| SR-1 | Store passwords as adaptive hashes; do not reveal whether an account exists during sign-in. | Implemented |
| SR-2 | Enforce coordinator/volunteer authorization on the server for every write route. | Implemented |
| SR-3 | Use parameterized SQL and validate field types, dates, and lengths. | Implemented |
| SR-4 | Require a session-bound CSRF token on all state-changing POST requests. | Implemented |
| SR-5 | Throttle repeated login failures and record minimal inventory audit events. | Implemented |
| SR-6 | Set restrictive browser response headers and secure cookie attributes for HTTPS. | Implemented; Secure cookie must be enabled for HTTPS |
| SR-7 | Run functional/security regression tests and review dependencies and deployment configuration. | App tests included; deployment review remains operator responsibility |

## Architecture and data flow

```text
Browser
  | HTTPS in deployment; form input + session cookie
  v
Flask routes
  | authenticate session, validate CSRF, enforce role, validate fields
  v
SQLite
  | users (password hashes, role)
  | items (food listing data)
  | login_attempts (hashed client address, counter, expiry)
  | audit_log (actor, action, item ID, UTC time)
```

The browser is an untrusted input boundary. Flask renders server-side templates; Jinja autoescaping is enabled by default. Routes call SQLite using bound parameters. The database is local storage for demonstration and should be replaced or operated with backups, access controls, and a recovery plan before public use.

## Threats and mitigations

| Threat / abuse case | Control in this build | Residual risk |
|---|---|---|
| SQL injection through login, search, or listing fields | Bound SQL parameters; server-side validation | A future query must preserve parameterization |
| Volunteer attempts coordinator actions | Role check wraps every write and audit route | No account lifecycle/role-change workflow |
| Forged cross-site listing mutation | POST CSRF validation and SameSite cookie | SameSite is defense in depth, not a CSRF replacement |
| Password guessing | Generic failure text and per-username/address throttling | In-memory/local demo is not a distributed rate limiter |
| Stored markup in notes | Jinja autoescaping and restrictive CSP | Review any future use of `safe` rendering or inline scripts |
| Session theft or clickjacking | HTTP-only/SameSite cookies, CSP, frame denial | TLS, secure secret management, and operational monitoring must be configured at deployment |
| Data loss or unauthorized host access | None beyond local SQLite filesystem permissions | Backups, managed database controls, retention, and recovery are deployment work |

## Manual demonstration script

1. Run the final build and create generated demo accounts using `seed-demo`.
2. Sign in as `demo-coordinator`; add a listing, edit it, search for it, delete it, then inspect **Audit events**.
3. Sign in as `demo-volunteer`; verify that listings are visible but coordinator controls are absent. Try the coordinator write URL directly and observe a `403`.
4. Submit a POST without `csrf_token`; observe a `400`. Sign out and confirm that sign-out itself is a CSRF-protected POST.
5. Try a quote-based or SQL-looking value as a username; it should not authenticate or change query behavior. Repeat wrong passwords to demonstrate throttling.
6. Inspect response headers and cookies in browser developer tools. Set `COOKIE_SECURE=1` only when testing behind HTTPS.
7. Run the automated tests below and record the actual output in the report.

## Tests and static analysis

Functional and security regression tests are in `tests/test_app.py`. Run them from the repository root:

```powershell
py -m unittest discover -s tests -v
```

The tests cover authentication, role enforcement, CRUD persistence, CSRF rejection, query-like login input, HTML escaping, and security headers. Bandit 1.9.4 was run against `app.py`; it reported no potential issues (410 lines scanned). Re-run `py -m bandit -r app.py` after changes and record the actual output in the report. A dependency audit (for example, `pip-audit`) is additional deployment due diligence; it is not included as a runtime dependency.

## Deployment limitations

The Flask development server is for local demonstration only. A public deployment still needs HTTPS termination, a production WSGI server, a stable randomly generated secret key from a secret manager, `COOKIE_SECURE=1`, database backup/retention, dependency updates, and operational log review. Login throttling is per application database and is not suitable for a horizontally scaled service. Audit data currently has no retention job. Do not put real personal, health, or donation data in this demonstration.

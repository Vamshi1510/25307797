# PantryShare: Version 7 (Web Hardening)

PantryShare is a community food-rescue inventory web application. Version 7 applies defense-in-depth HTTP response headers and deployment configuration boundaries.

## Version 7 Scope

The application runs directly from the repository root. This milestone adds Content Security Policy (CSP), clickjacking protection, MIME-sniffing protection, cache control, request size limits, and HTTPS cookie flags (`COOKIE_SECURE=1`).

## Included Files

- `VERSION.md`: Milestone goals and next steps.
- `SECURITY.md`: HTTP header and deployment hardening notes.
- `app.py`: Flask application, security headers, authentication, and inventory CRUD.
- `templates/` and `static/`: HTML templates and CSS.
- `tests/test_app.py`: Functional and security tests.
- `requirements.txt`: Runtime Python dependency (`Flask`).
- `requirements-dev.txt`: Development and SAST dependencies (`bandit`).
- `instance/pantryshare.sqlite`: Initialized SQLite database with empty users, items, login attempts, and audit log tables.

## Role Matrix

- **Coordinator:** View and manage listings and view audit events.
- **Volunteer:** View and search listings only.

## Running the Application

Run these commands from the repository root with Python 3.10 or newer:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python -m flask --app app init-db
python -m flask --app app seed-demo
python -m flask --app app run
```

Open http://127.0.0.1:5000 and sign in using a demo username and the randomly generated password printed by `seed-demo`. Run `seed-demo` only once per database. To provision another account, run `python -m flask --app app create-user` and follow the prompts.

The example environment file is a reference. Flask does not load it automatically in this setup. Set `COOKIE_SECURE=1` when serving over HTTPS; the local HTTP demo uses the default value of `0`.

## Testing

```powershell
python -m unittest discover -s tests -v
```

## Limitations

This is a development milestone, not a production-ready application. Use a persistent secret key and configure HTTPS and secure cookies for deployment.

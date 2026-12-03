# PantryShare: Version 6 (Monitoring)

PantryShare is a community food-rescue inventory web application. Version 6 adds login throttling and a privacy-conscious audit log.

## Version 6 Scope

The application runs directly from the repository root. This milestone adds login throttling in `login_attempts` (keyed by normalized username and hashed client address) and inventory audit tracking in `audit_log`.

## Included Files

- `VERSION.md`: Milestone goals and next steps.
- `SECURITY.md`: Throttling and audit logging notes.
- `app.py`: Flask application, login throttling, audit logging, authentication, and inventory CRUD.
- `templates/` and `static/`: HTML templates and CSS.
- `tests/test_app.py`: Login throttling test.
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

The example environment file is a reference. Flask does not load it automatically in this setup.

## Testing

```powershell
python -m unittest discover -s tests -v
```

## Limitations

This is a development milestone, not a production-ready application. Browser-facing response hardening and deployment guidance are planned for the next milestone.

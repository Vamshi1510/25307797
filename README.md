# PantryShare: Version 3 (Authentication)

PantryShare is a community food-rescue inventory web application. Version 3 introduces user authentication, adaptive password hashing, and protected session cookies.

## Version 3 Scope

The application runs directly from the repository root. This milestone adds account creation via Flask CLI commands (`create-user` and `seed-demo`), password verification using Werkzeug adaptive hashes, generic login error messages, and session cookie configuration. Inventory access requires login.

## Included Files

- `VERSION.md`: Milestone goals and next steps.
- `SECURITY.md`: Authentication and session security notes.
- `app.py`: Flask application, authentication, inventory CRUD, and database setup commands.
- `templates/` and `static/`: HTML templates and CSS.
- `tests/test_app.py`: Authentication and protected-access test.
- `requirements.txt`: Runtime Python dependency (`Flask`).
- `requirements-dev.txt`: Development and SAST dependencies (`bandit`).
- `instance/pantryshare.sqlite`: Initialized SQLite database with empty `users` and `items` tables.

## Authentication Design

- Accounts are provisioned through CLI commands rather than open public registration.
- Passwords are never stored in plaintext.
- Failed logins return a generic message so attackers cannot tell whether a username exists.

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

This is a development milestone, not a production-ready application. Role values are stored, but role-based permissions, CSRF protection, login timing equalization, and comprehensive field validation are not implemented in V3.

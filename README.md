# PantryShare: Version 5 (Request Protection)

PantryShare is a community food-rescue inventory web application. Version 5 protects state-changing requests against Cross-Site Request Forgery (CSRF) and Cross-Site Scripting (XSS).

## Version 5 Scope

The application runs directly from the repository root. This milestone adds session-bound CSRF tokens compared in constant time (`hmac.compare_digest`), server-side input validation, and Jinja autoescaping for rendered output.

## Included Files

- `VERSION.md`: Milestone goals and next steps.
- `SECURITY.md`: CSRF, XSS, and input validation notes.
- `app.py`: Flask application, request protection, authentication, role checks, and inventory CRUD.
- `templates/` and `static/`: HTML templates and CSS.
- `tests/test_app.py`: Request protection and validation tests.
- `requirements.txt`: Runtime Python dependency (`Flask`).
- `requirements-dev.txt`: Development and SAST dependencies (`bandit`).
- `instance/pantryshare.sqlite`: Initialized SQLite database with empty `users` and `items` tables.

## Role Matrix

- **Coordinator:** View, create, edit, and delete listings.
- **Volunteer:** View and search listings only. Direct requests to write routes return HTTP `403 Forbidden` when accompanied by a valid CSRF token.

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

This is a development milestone, not a production-ready application. Audit logging, login throttling, and login timing equalization are not implemented in V5.

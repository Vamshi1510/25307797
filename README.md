# PantryShare: Version 2 (Storage and CRUD)

PantryShare is a community food-rescue inventory web application. Version 2 focuses on persistent storage and full CRUD (Create, Read, Update, Delete) operations backed by SQLite.

## Version 2 Scope

The application runs directly from the repository root. This version stores food listings in SQLite and supports creating, viewing, editing, searching, and deleting listings. SQL statements use bound parameters.

## Included Files

- `VERSION.md`: Milestone goals and next steps.
- `SECURITY.md`: Data validation and SQL injection prevention notes.
- `app.py`: Flask application and database setup commands.
- `templates/` and `static/`: HTML templates and CSS.
- `tests/test_app.py`: CRUD and search tests.
- `requirements.txt`: Runtime Python dependency (`Flask`).
- `requirements-dev.txt`: Development and SAST dependencies (`bandit`).
- `instance/pantryshare.sqlite`: Initialized SQLite database with an empty `items` table.

## Database Schema Highlights

- `items`: Stores `id`, `name`, `quantity`, `unit`, `location`, `best_before`, `notes`, and `updated_at`.
- An index on `best_before` supports date-based listing order.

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

Open http://127.0.0.1:5000. Add a listing, search for it, edit it, then delete it. Listings persist in SQLite across restarts. The example environment file is a reference. Flask does not load it automatically in this setup.

## Testing

```powershell
python -m unittest discover -s tests -v
```

## Limitations

This is a development milestone, not a production-ready application. Authentication, role-based access, CSRF protection, and comprehensive field validation are not implemented in V2.

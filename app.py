from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
import time
from datetime import date, datetime, timezone
from functools import wraps
from pathlib import Path
from typing import Any, Callable, TypeVar

import click
from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

F = TypeVar("F", bound=Callable[..., Any])
BASE_DIR = Path(__file__).resolve().parent
DUMMY_PASSWORD_HASH = generate_password_hash(secrets.token_urlsafe(32))
ALLOWED_ROLES = {"coordinator", "volunteer"}
LOGIN_WINDOW_SECONDS = 15 * 60
LOGIN_MAX_ATTEMPTS = 5
LOGIN_LOCK_SECONDS = 15 * 60


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get(
            "PANTRYSHARE_DATABASE",
            str(Path(app.instance_path) / "pantryshare.sqlite"),
        ),
        COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
        MAX_CONTENT_LENGTH=16 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    init_db(app.config["DATABASE"])

    @app.before_request
    def load_user_and_check_csrf() -> None:
        g.user = None
        user_id = session.get("user_id")
        if user_id is not None:
            g.user = get_db().execute(
                "SELECT id, username, role FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            if g.user is None:
                session.clear()

        if request.method == "POST":
            submitted = request.form.get("csrf_token", "")
            expected = session.get("csrf_token", "")
            if not expected or not submitted or not hmac.compare_digest(
                expected, submitted
            ):
                abort(400, description="Invalid or missing CSRF token.")

    @app.after_request
    def add_security_headers(response: Any) -> Any:
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'self'; form-action 'self'; "
            "frame-ancestors 'none'; object-src 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.teardown_appcontext
    def close_db(_error: BaseException | None = None) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.context_processor
    def inject_template_values() -> dict[str, Any]:
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return {"current_user": g.get("user"), "csrf_token": session["csrf_token"]}

    def login_required(view: F) -> F:
        @wraps(view)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            if g.user is None:
                return redirect(url_for("login", next=request.path))
            return view(*args, **kwargs)

        return wrapped  # type: ignore[return-value]

    def coordinator_required(view: F) -> F:
        @wraps(view)
        @login_required
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            if g.user["role"] != "coordinator":
                abort(403)
            return view(*args, **kwargs)

        return wrapped  # type: ignore[return-value]

    @app.get("/")
    @login_required
    def index() -> str:
        query = request.args.get("q", "").strip()
        if len(query) > 80:
            abort(400, description="Search must be 80 characters or fewer.")
        if query:
            items = get_db().execute(
                """
                SELECT id, name, quantity, unit, location, best_before, notes
                FROM items
                WHERE name LIKE ? OR location LIKE ?
                ORDER BY best_before, name
                """,
                (f"%{query}%", f"%{query}%"),
            ).fetchall()
        else:
            items = get_db().execute(
                """
                SELECT id, name, quantity, unit, location, best_before, notes
                FROM items
                ORDER BY best_before, name
                """
            ).fetchall()
        return render_template("index.html", items=items, query=query)

    @app.route("/login", methods=("GET", "POST"))
    def login() -> str | Any:
        if g.user is not None:
            return redirect(url_for("index"))
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            if not username or len(username) > 64 or len(password) > 256:
                flash("Invalid credentials or temporary lockout.")
                return render_template("login.html"), 401

            db = get_db()
            now = int(time.time())
            address_key = hashlib.sha256(
                (request.remote_addr or "unknown").encode("utf-8")
            ).hexdigest()
            attempt = db.execute(
                """
                SELECT attempts, window_started_at, locked_until
                FROM login_attempts
                WHERE username = ? AND address_key = ?
                """,
                (username, address_key),
            ).fetchone()
            locked = bool(attempt and attempt["locked_until"] > now)
            user = db.execute(
                "SELECT id, username, password_hash, role FROM users WHERE username = ?",
                (username,),
            ).fetchone()
            password_ok = check_password_hash(
                user["password_hash"] if user else DUMMY_PASSWORD_HASH, password
            )

            if not locked and user and password_ok:
                db.execute(
                    "DELETE FROM login_attempts WHERE username = ? AND address_key = ?",
                    (username, address_key),
                )
                db.commit()
                session.clear()
                session["user_id"] = user["id"]
                return redirect(url_for("index"))

            if attempt and attempt["window_started_at"] + LOGIN_WINDOW_SECONDS > now:
                attempts = attempt["attempts"] + 1
                window_started_at = attempt["window_started_at"]
            else:
                attempts = 1
                window_started_at = now
            locked_until = now + LOGIN_LOCK_SECONDS if attempts >= LOGIN_MAX_ATTEMPTS else 0
            db.execute(
                """
                INSERT INTO login_attempts
                    (username, address_key, attempts, window_started_at, locked_until)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(username, address_key) DO UPDATE SET
                    attempts = excluded.attempts,
                    window_started_at = excluded.window_started_at,
                    locked_until = excluded.locked_until
                """,
                (username, address_key, attempts, window_started_at, locked_until),
            )
            db.commit()
            flash("Invalid credentials or temporary lockout.")
            return render_template("login.html"), 401
        return render_template("login.html")

    @app.post("/logout")
    @login_required
    def logout() -> Any:
        session.clear()
        return redirect(url_for("login"))

    @app.route("/items/new", methods=("GET", "POST"))
    @coordinator_required
    def create_item() -> str | Any:
        if request.method == "POST":
            values, error = validate_item_form()
            if error:
                flash(error)
                return render_template("item_form.html", item=None), 400
            db = get_db()
            cursor = db.execute(
                """
                INSERT INTO items
                    (name, quantity, unit, location, best_before, notes,
                     created_by, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (*values, g.user["id"], utc_now()),
            )
            record_audit(db, "item_created", cursor.lastrowid)
            db.commit()
            flash("Food listing created.")
            return redirect(url_for("index"))
        return render_template("item_form.html", item=None)

    @app.route("/items/<int:item_id>/edit", methods=("GET", "POST"))
    @coordinator_required
    def edit_item(item_id: int) -> str | Any:
        db = get_db()
        item = db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if item is None:
            abort(404)
        if request.method == "POST":
            values, error = validate_item_form()
            if error:
                flash(error)
                return render_template("item_form.html", item=item), 400
            db.execute(
                """
                UPDATE items
                SET name = ?, quantity = ?, unit = ?, location = ?,
                    best_before = ?, notes = ?, updated_at = ?
                WHERE id = ?
                """,
                (*values, utc_now(), item_id),
            )
            record_audit(db, "item_updated", item_id)
            db.commit()
            flash("Food listing updated.")
            return redirect(url_for("index"))
        return render_template("item_form.html", item=item)

    @app.post("/items/<int:item_id>/delete")
    @coordinator_required
    def delete_item(item_id: int) -> Any:
        db = get_db()
        cursor = db.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if cursor.rowcount == 0:
            abort(404)
        record_audit(db, "item_deleted", item_id)
        db.commit()
        flash("Food listing deleted.")
        return redirect(url_for("index"))

    @app.get("/audit")
    @coordinator_required
    def audit() -> str:
        events = get_db().execute(
            """
            SELECT audit_log.action, audit_log.item_id, audit_log.created_at,
                   users.username
            FROM audit_log JOIN users ON users.id = audit_log.actor_id
            ORDER BY audit_log.id DESC
            LIMIT 100
            """
        ).fetchall()
        return render_template("audit.html", events=events)

    @app.cli.command("init-db")
    def init_db_command() -> None:
        init_db(app.config["DATABASE"])
        click.echo("Database initialized.")

    @app.cli.command("create-user")
    @click.option("--username", prompt=True)
    @click.option("--role", type=click.Choice(sorted(ALLOWED_ROLES)), prompt=True)
    def create_user_command(username: str, role: str) -> None:
        normalized = username.strip().lower()
        if not normalized or len(normalized) > 64:
            raise click.ClickException("Username must be 1–64 characters.")
        password = click.prompt("Password", hide_input=True, confirmation_prompt=True)
        if len(password) < 12:
            raise click.ClickException("Password must contain at least 12 characters.")
        try:
            get_db().execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (normalized, generate_password_hash(password), role),
            )
            get_db().commit()
        except sqlite3.IntegrityError as exc:
            raise click.ClickException("That username already exists.") from exc
        click.echo(f"Created {role} account '{normalized}'.")

    @app.cli.command("seed-demo")
    def seed_demo_command() -> None:
        db = get_db()
        demo_accounts = []
        for username, role in (
            ("demo-coordinator", "coordinator"),
            ("demo-volunteer", "volunteer"),
        ):
            password = secrets.token_urlsafe(18)
            try:
                db.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), role),
                )
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise click.ClickException(
                    "Demo accounts already exist; refusing to replace them."
                ) from exc
            demo_accounts.append((username, password))
        db.commit()
        for username, password in demo_accounts:
            click.echo(f"{username}: {password}")
        click.echo("Save these generated demo passwords; they will not be shown again.")

    return app


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app_database())
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.execute("PRAGMA busy_timeout = 5000")
    return g.db


def current_app_database() -> str:
    from flask import current_app

    return str(current_app.config["DATABASE"])


def init_db(database: str) -> None:
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database)
    try:
        connection.executescript(
            """
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('coordinator', 'volunteer')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
                quantity REAL NOT NULL CHECK (quantity > 0),
                unit TEXT NOT NULL CHECK (length(unit) BETWEEN 1 AND 24),
                location TEXT NOT NULL CHECK (length(location) BETWEEN 1 AND 100),
                best_before TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '' CHECK (length(notes) <= 500),
                created_by INTEGER NOT NULL REFERENCES users(id),
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY,
                actor_id INTEGER NOT NULL REFERENCES users(id),
                action TEXT NOT NULL,
                item_id INTEGER,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS login_attempts (
                username TEXT NOT NULL,
                address_key TEXT NOT NULL,
                attempts INTEGER NOT NULL,
                window_started_at INTEGER NOT NULL,
                locked_until INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (username, address_key)
            );
            CREATE INDEX IF NOT EXISTS idx_items_best_before
                ON items(best_before);
            CREATE INDEX IF NOT EXISTS idx_audit_log_created_at
                ON audit_log(created_at);
            """
        )
        connection.commit()
    finally:
        connection.close()


def validate_item_form() -> tuple[tuple[str, float, str, str, str, str] | None, str | None]:
    name = request.form.get("name", "").strip()
    raw_quantity = request.form.get("quantity", "").strip()
    unit = request.form.get("unit", "").strip()
    location = request.form.get("location", "").strip()
    best_before = request.form.get("best_before", "").strip()
    notes = request.form.get("notes", "").strip()
    if not name or len(name) > 100:
        return None, "Name must be between 1 and 100 characters."
    try:
        quantity = float(raw_quantity)
    except ValueError:
        return None, "Quantity must be a positive number."
    if not 0 < quantity <= 1_000_000:
        return None, "Quantity must be greater than 0 and no more than 1,000,000."
    if not unit or len(unit) > 24:
        return None, "Unit must be between 1 and 24 characters."
    if not location or len(location) > 100:
        return None, "Location must be between 1 and 100 characters."
    try:
        date.fromisoformat(best_before)
    except ValueError:
        return None, "Best-before date must be a valid YYYY-MM-DD date."
    if len(notes) > 500:
        return None, "Notes must be 500 characters or fewer."
    return (name, quantity, unit, location, best_before, notes), None


def record_audit(db: sqlite3.Connection, action: str, item_id: int) -> None:
    db.execute(
        "INSERT INTO audit_log (actor_id, action, item_id, created_at) VALUES (?, ?, ?, ?)",
        (g.user["id"], action, item_id, utc_now()),
    )


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


app = create_app()

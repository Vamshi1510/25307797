from __future__ import annotations

import os
import secrets
import sqlite3
from datetime import datetime, timezone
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
ALLOWED_ROLES = {"coordinator", "volunteer"}


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get(
            "PANTRYSHARE_DATABASE",
            str(Path(app.instance_path) / "pantryshare.sqlite"),
        ),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    init_db(app.config["DATABASE"])

    @app.before_request
    def load_user() -> None:
        g.user = None
        user_id = session.get("user_id")
        if user_id is not None:
            g.user = get_db().execute(
                "SELECT id, username, role FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            if g.user is None:
                session.clear()

    @app.teardown_appcontext
    def close_db(_error: BaseException | None = None) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.context_processor
    def inject_user() -> dict[str, Any]:
        return {"current_user": g.get("user")}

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
        if query:
            items = get_db().execute(
                "SELECT id, name, quantity, unit, location, best_before, notes "
                "FROM items WHERE name LIKE ? OR location LIKE ? "
                "ORDER BY best_before, name",
                (f"%{query}%", f"%{query}%"),
            ).fetchall()
        else:
            items = get_db().execute(
                "SELECT id, name, quantity, unit, location, best_before, notes "
                "FROM items ORDER BY best_before, name"
            ).fetchall()
        return render_template("index.html", items=items, query=query)

    @app.route("/login", methods=("GET", "POST"))
    def login() -> str | Any:
        if g.user is not None:
            return redirect(url_for("index"))
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            user = get_db().execute(
                "SELECT id, username, password_hash, role FROM users WHERE username = ?",
                (username,),
            ).fetchone()
            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                return redirect(url_for("index"))
            flash("Invalid username or password.")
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
            name = request.form.get("name", "").strip()
            quantity = float(request.form.get("quantity", "1") or 1)
            unit = request.form.get("unit", "").strip()
            location = request.form.get("location", "").strip()
            best_before = request.form.get("best_before", "").strip()
            notes = request.form.get("notes", "").strip()
            db = get_db()
            db.execute(
                "INSERT INTO items (name, quantity, unit, location, best_before, notes, "
                "created_by, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (name, quantity, unit, location, best_before, notes, g.user["id"], utc_now()),
            )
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
            name = request.form.get("name", "").strip()
            quantity = float(request.form.get("quantity", "1") or 1)
            unit = request.form.get("unit", "").strip()
            location = request.form.get("location", "").strip()
            best_before = request.form.get("best_before", "").strip()
            notes = request.form.get("notes", "").strip()
            db.execute(
                "UPDATE items SET name = ?, quantity = ?, unit = ?, location = ?, "
                "best_before = ?, notes = ?, updated_at = ? WHERE id = ?",
                (name, quantity, unit, location, best_before, notes, utc_now(), item_id),
            )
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
        db.commit()
        flash("Food listing deleted.")
        return redirect(url_for("index"))

    @app.cli.command("init-db")
    def init_db_command() -> None:
        init_db(app.config["DATABASE"])
        click.echo("Database initialized.")

    @app.cli.command("create-user")
    @click.option("--username", prompt=True)
    @click.option("--role", type=click.Choice(sorted(ALLOWED_ROLES)), prompt=True)
    def create_user_command(username: str, role: str) -> None:
        normalized = username.strip().lower()
        password = click.prompt("Password", hide_input=True, confirmation_prompt=True)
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
                raise click.ClickException("Demo accounts already exist.") from exc
            demo_accounts.append((username, password))
        db.commit()
        for username, password in demo_accounts:
            click.echo(f"{username}: {password}")

    return app


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        from flask import current_app

        g.db = sqlite3.connect(str(current_app.config["DATABASE"]))
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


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
                name TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit TEXT NOT NULL,
                location TEXT NOT NULL,
                best_before TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                created_by INTEGER NOT NULL REFERENCES users(id),
                updated_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_items_best_before ON items(best_before);
            """
        )
        connection.commit()
    finally:
        connection.close()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


app = create_app()

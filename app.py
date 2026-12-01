from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import click
from flask import Flask, abort, flash, g, redirect, render_template, request, url_for


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-v2-key"),
        DATABASE=os.environ.get(
            "PANTRYSHARE_DATABASE",
            str(Path(app.instance_path) / "pantryshare.sqlite"),
        ),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    init_db(app.config["DATABASE"])

    @app.teardown_appcontext
    def close_db(_error: BaseException | None = None) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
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

    @app.route("/items/new", methods=("GET", "POST"))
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
                "INSERT INTO items (name, quantity, unit, location, best_before, notes, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (name, quantity, unit, location, best_before, notes, utc_now()),
            )
            db.commit()
            flash("Food listing created.")
            return redirect(url_for("index"))
        return render_template("item_form.html", item=None)

    @app.route("/items/<int:item_id>/edit", methods=("GET", "POST"))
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

    @app.cli.command("seed-demo")
    def seed_demo_command() -> None:
        db = get_db()
        if db.execute("SELECT COUNT(*) FROM items").fetchone()[0] > 0:
            click.echo("Demo items already exist.")
            return
        db.executemany(
            "INSERT INTO items (name, quantity, unit, location, best_before, notes, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("Apples", 12, "kg", "Community Hall", "2030-05-01", "Fresh orchard surplus", utc_now()),
                ("Sourdough Loaves", 8, "loaves", "Main Pantry", "2030-04-15", "Day-old bakery", utc_now()),
            ],
        )
        db.commit()
        click.echo("Seeded demo food listings.")

    return app


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        from flask import current_app

        g.db = sqlite3.connect(str(current_app.config["DATABASE"]))
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db(database: str) -> None:
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit TEXT NOT NULL,
                location TEXT NOT NULL,
                best_before TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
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

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any

import click
from flask import Flask, g, redirect, render_template, request, url_for


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-v1-key"),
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
        items = get_db().execute(
            "SELECT id, name, quantity, unit, location, best_before, notes "
            "FROM items ORDER BY best_before, name"
        ).fetchall()
        return render_template("index.html", items=items)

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
                "INSERT INTO items (name, quantity, unit, location, best_before, notes) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (name, quantity, unit, location, best_before, notes),
            )
            db.commit()
            return redirect(url_for("index"))
        return render_template("item_form.html")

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
            "INSERT INTO items (name, quantity, unit, location, best_before, notes) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("Apples", 12, "kg", "Community Hall", "2030-05-01", "Fresh orchard surplus"),
                ("Sourdough Loaves", 8, "loaves", "Main Pantry", "2030-04-15", "Day-old bakery"),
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
                notes TEXT NOT NULL DEFAULT ''
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


app = create_app()

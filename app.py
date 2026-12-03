import random
import re
import sqlite3
import string
from urllib.parse import urlparse

from flask import Flask, g, jsonify, redirect, render_template, request

DATABASE = "urls.db"
CODE_LENGTH = 6
ALPHABET = string.ascii_letters + string.digits

app = Flask(__name__)


# ---------- database helpers ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config.get("DATABASE", DATABASE))
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(app.config.get("DATABASE", DATABASE)) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS urls (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   short_code TEXT UNIQUE NOT NULL,
                   original_url TEXT NOT NULL,
                   clicks INTEGER NOT NULL DEFAULT 0,
                   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
               )"""
        )


# ---------- utilities ----------
def is_valid_url(url):
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and "." in (parsed.hostname or "")


def generate_code(db):
    while True:
        code = "".join(random.choices(ALPHABET, k=CODE_LENGTH))
        if not db.execute("SELECT 1 FROM urls WHERE short_code = ?", (code,)).fetchone():
            return code


# ---------- routes ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/shorten", methods=["POST"])
def shorten():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    custom = (data.get("custom_code") or "").strip()

    if not url:
        return jsonify(error="'url' is required"), 400
    if not re.match(r"^https?://", url):
        url = "https://" + url
    if not is_valid_url(url):
        return jsonify(error="Invalid URL"), 400

    db = get_db()

    if custom:
        if not re.fullmatch(r"[A-Za-z0-9_-]{3,20}", custom):
            return jsonify(error="Custom code must be 3-20 chars: letters, digits, _ or -"), 400
        if db.execute("SELECT 1 FROM urls WHERE short_code = ?", (custom,)).fetchone():
            return jsonify(error="Custom code already taken"), 409
        code = custom
    else:
        existing = db.execute(
            "SELECT short_code FROM urls WHERE original_url = ?", (url,)
        ).fetchone()
        code = existing["short_code"] if existing else None
        if not code:
            code = generate_code(db)

    if not db.execute("SELECT 1 FROM urls WHERE short_code = ?", (code,)).fetchone():
        db.execute("INSERT INTO urls (short_code, original_url) VALUES (?, ?)", (code, url))
        db.commit()

    return jsonify(
        short_code=code,
        short_url=request.host_url + code,
        original_url=url,
    ), 201


@app.route("/api/stats/<code>")
def stats(code):
    row = get_db().execute("SELECT * FROM urls WHERE short_code = ?", (code,)).fetchone()
    if not row:
        return jsonify(error="Not found"), 404
    return jsonify(
        short_code=row["short_code"],
        original_url=row["original_url"],
        clicks=row["clicks"],
        created_at=row["created_at"],
    )


@app.route("/<code>")
def redirect_to_original(code):
    db = get_db()
    row = db.execute("SELECT original_url FROM urls WHERE short_code = ?", (code,)).fetchone()
    if not row:
        return jsonify(error="Short URL not found"), 404
    db.execute("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (code,))
    db.commit()
    return redirect(row["original_url"], code=302)


init_db()

if __name__ == "__main__":
    app.run(debug=True)

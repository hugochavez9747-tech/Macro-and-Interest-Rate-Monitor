from datetime import date
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from db.repository import (add_note, get_notes, get_rates, init_db, save_rates, seed_notes)
from services.analytics import prepare, summary
from services.charts import render as render_charts
from services.pipeline import load_seed

ROOT = Path(__file__).resolve().parent
SEED = ROOT / "data" / "macro_2025_2026.csv"
CATEGORIES = ("Stocks", "Policy", "General Observations")
app = Flask(__name__)


def valid_month(value):
    try:
        return date.fromisoformat(value).day == 1
    except (TypeError, ValueError):
        return False


@app.before_request
def startup():
    init_db()
    rows = get_rates()
    if not rows or any(row.get("sp500") is None for row in rows):
        load_seed(SEED, save_rates)
    seed_notes()


@app.get("/")
def dashboard():
    start, end = request.args.get("start", ""), request.args.get("end", "")
    if any(value and not valid_month(value) for value in (start, end)):
        return "Dates must be valid first-of-month dates (YYYY-MM-01).", 400
    rows = get_rates(start or None, end or None)
    frame = prepare(rows)
    charts = render_charts(frame) if not frame.empty else ("", "")
    return render_template("index.html", rows=frame.to_dict("records"),
                           stats=summary(frame), charts=charts,
                           notes=get_notes(), categories=CATEGORIES,
                           start=start, end=end)


@app.post("/notes")
def create_note():
    note_date = request.form.get("date", "")
    category = request.form.get("category", "")
    text = request.form.get("text", "").strip()
    if not valid_month(note_date) or category not in CATEGORIES or not text:
        return "Enter a valid month, category, and note.", 400
    add_note(note_date, category, text[:1000])
    return "", 303, {"Location": "/"}


@app.get("/api/v1/rates")
def rates_api():
    start, end = request.args.get("start"), request.args.get("end")
    if any(value and not valid_month(value) for value in (start, end)):
        return jsonify(error="Dates must use YYYY-MM-01."), 400
    if start and end and start > end:
        return jsonify(error="start must be on or before end."), 400
    frame = prepare(get_rates(start, end))
    if frame.empty:
        return jsonify([])
    frame["observation_date"] = frame["observation_date"].dt.strftime("%Y-%m-%d")
    frame = frame.astype(object).where(frame.notna(), None)
    return jsonify(frame.to_dict("records"))


if __name__ == "__main__":
    app.run(port=5001, debug=False)

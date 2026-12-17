import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "macro.db"
STARTER_NOTES = (
    ("2025-10-01", "General Observations",
     "The effective federal funds rate's monthly average eased 13 basis points, "
     "from 4.22% in September to 4.09% in October. October CPI is missing, "
     "so the same-month inflation signal and real-rate comparison are incomplete; "
     "the chart leaves a gap instead of estimating a value."),
    ("2026-03-01", "Stocks",
     "March CPI rose 0.86% month over month (330.293 vs. 327.460), while the "
     "federal funds rate averaged 3.64%, unchanged from February. The S&P 500 "
     "closed 5.1% lower than February (6,528.52 vs. 6,878.88). Faster price growth "
     "and equity weakness coincided with a stable nominal rate; the chart cannot "
     "identify causes or market expectations."),
    ("2026-05-01", "Policy",
     "From March to May, CPI rose 1.12% (330.293 to 333.979) while the federal "
     "funds rate edged down 1 basis point, from 3.64% to 3.63%. The S&P 500 "
     "rebounded 16.1% from its March close (6,528.52 to 7,580.06). Stocks rose "
     "despite cumulative price growth and a nearly flat rate, suggesting other "
     "drivers such as earnings and risk appetite also matter; this is not causal evidence."),
    ("2026-10-01", "Stocks",
     "From August to October, CPI rose 1.00% (334.131 to 337.476), the federal "
     "funds rate average increased 25 basis points (3.63% to 3.88%), and the "
     "S&P 500 fell 1.4% (7,686.14 to 7,580.07). Firmer prices and higher rates "
     "coincided with a modest equity pullback, consistent with tighter discount-rate "
     "conditions, but monthly co-movement alone does not establish an effect."),
)

def connect(path=DB_PATH):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db


def init_db(path=DB_PATH):
    with closing(connect(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS rates ("
                   "observation_date TEXT PRIMARY KEY, cpi REAL, fedfunds REAL, sp500 REAL)")
        columns = {row[1] for row in db.execute("PRAGMA table_info(rates)")}
        if "sp500" not in columns:
            db.execute("ALTER TABLE rates ADD COLUMN sp500 REAL")
        db.execute("CREATE TABLE IF NOT EXISTS notes ("
                   "id INTEGER PRIMARY KEY, date TEXT NOT NULL, category TEXT NOT NULL, "
                   "text TEXT NOT NULL)")


def save_rates(rows, path=DB_PATH):
    with closing(connect(path)) as db:
        db.executemany("INSERT OR IGNORE INTO rates "
                       "(observation_date, cpi, fedfunds, sp500) VALUES (?, ?, ?, ?)", rows)
        db.executemany("UPDATE rates SET sp500=? WHERE observation_date=? AND sp500 IS NULL",
                       [(row[3], row[0]) for row in rows if row[3] is not None])
        db.commit()


def get_rates(start=None, end=None, path=DB_PATH):
    sql, args = "SELECT * FROM rates WHERE 1=1", []
    if start:
        sql += " AND observation_date >= ?"
        args.append(start)
    if end:
        sql += " AND observation_date <= ?"
        args.append(end)
    sql += " ORDER BY observation_date"
    with closing(connect(path)) as db:
        return [dict(row) for row in db.execute(sql, args)]


def add_note(date, category, text, path=DB_PATH):
    with closing(connect(path)) as db:
        db.execute("INSERT INTO notes(date, category, text) VALUES (?, ?, ?)",
                   (date, category, text))
        db.commit()


def get_notes(path=DB_PATH):
    with closing(connect(path)) as db:
        return [dict(row) for row in db.execute(
            "SELECT * FROM notes ORDER BY date DESC, id DESC")]


def seed_notes(path=DB_PATH):
    with closing(connect(path)) as db:
        if db.execute("SELECT 1 FROM notes LIMIT 1").fetchone():
            return
        db.executemany("INSERT INTO notes(date, category, text) VALUES (?, ?, ?)",
                       STARTER_NOTES)
        db.commit()

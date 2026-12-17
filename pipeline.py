import csv
from datetime import date
from pathlib import Path


def stream_csv(filename):
    with Path(filename).open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            try:
                month = date.fromisoformat(row["observation_date"])
                if month.day != 1:
                    continue
                values = [row.get(key, "").strip() for key in ("cpi", "fedfunds", "sp500")]
                numbers = [float(value) if value else None for value in values]
                yield (month.isoformat(), *numbers)
            except (ValueError, KeyError, AttributeError):
                continue


def load_seed(filename, save):
    rows = list(stream_csv(filename))
    save(rows)
    return len(rows)

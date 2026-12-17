# Macro & Interest Rate Monitor

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Charts-3F4F75?logo=plotly&logoColor=white)

A full-stack, offline-capable analytics dashboard that explores how **CPI inflation**, the **Federal Funds Rate**, and **S&P 500 performance** move together from January 2025 through October 2026.

## Overview

Macro & Interest Rate Monitor loads monthly economic data from a local CSV, validates and stores it in SQLite, computes month-over-month changes with Pandas, and presents the results as interactive Plotly charts. Users can attach categorized research notes to the data, and a filtered JSON API exposes the same dataset programmatically.

> **Data Integrity Note:** October 2025 CPI is intentionally left null rather than estimated through interpolation. This keeps chart trends and month-over-month inflation calculations undistorted by synthetic values.

## Features

- **Cross-market analytics:** A Pandas pipeline aligns multi-frequency economic series and computes month-over-month CPI percentage change and Federal Funds Rate change in percentage points.
- **Interactive visualization:** Labeled Plotly line and grouped bar charts show inflation-to-equity co-movement and shifts in the rate environment.
- **Persistent research notes:** A SQLite-backed annotation system (`macro.db`) stores chart-linked notes in three categories (**General Observations**, **Stocks**, and **Policy**) that survive restarts.
- **Filtered REST API:** `GET /api/v1/rates` supports optional date-range filtering with strict validation and clear `200` / `400` responses.
- **Automated testing:** A `unittest` suite covers endpoints, database persistence, and edge cases in isolation.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask |
| Data processing | Pandas |
| Storage | SQLite |
| Visualization | Plotly |
| Testing | unittest |

## Quick Start

### 1. Install dependencies

```bash
python3 -m pip install flask pandas plotly
```

### 2. Run the application

```bash
python3 app.py
```

Open [http://127.0.0.1:5001](http://127.0.0.1:5001) in your browser.

### 3. Run the tests

```bash
python3 -m unittest discover -s tests
```

## API Reference

### `GET /api/v1/rates`

Returns monthly macroeconomic and equity records as a JSON array.

**Query parameters**

| Parameter | Required | Description |
| --- | --- | --- |
| `start` | No | Inclusive start date, formatted `YYYY-MM-DD`, first day of a month |
| `end` | No | Inclusive end date, formatted `YYYY-MM-DD`, first day of a month |

**Example request**

```http
GET http://127.0.0.1:5001/api/v1/rates?start=2025-01-01&end=2025-03-01
```

**Response fields (`200 OK`)**

| Field | Description |
| --- | --- |
| `observation_date` | Month, formatted `YYYY-MM-DD` |
| `cpi` | Consumer Price Index (`null` if missing) |
| `fedfunds` | Effective Federal Funds Rate |
| `sp500` | S&P 500 monthly close |
| `cpi_mom_pct` | Month-over-month CPI percent change (`null` if missing) |
| `fedfunds_mom` | Month-over-month Federal Funds Rate change, in percentage points |

If no records match the requested range, the API returns an empty list (`[]`).

**Errors (`400 Bad Request`)**

Returned when a date is malformed, is not the first day of a month, or when `start` is later than `end`.

## Data Handling

- Source data lives in `macro_2025_2026.csv` and is validated row by row during ingestion.
- Month-over-month values are calculated after alignment, so a missing observation produces a null result instead of a misleading figure.
- Rates and notes are persisted in a local SQLite database, so the app runs fully offline.

## Project Structure

| File | Description |
| --- | --- |
| `app.py` | Flask dashboard routes, note form handling, and JSON API |
| `templates/index.html` | Dashboard UI and note submission form |
| `repository.py` | SQLite storage and persistence for rates and notes (`macro.db`) |
| `pipeline.py` | CSV ingestion and row validation |
| `analytics.py` | Pandas calculations for month-over-month changes |
| `charts.py` | Interactive Plotly line and grouped bar charts |
| `tests/test_app.py` | Unit tests for data handling, storage, and routes |
| `macro_2025_2026.csv` | Monthly CPI, Federal Funds Rate, and S&P 500 dataset |

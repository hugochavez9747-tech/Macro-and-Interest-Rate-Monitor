# Macro & Interest Rate Monitor

A local dashboard for exploring U.S. inflation, Federal Reserve rates, and S&P 500 performance from January 2025 through October 2026. It includes interactive charts and dated notes that compare the series. October 2025 CPI is blank, and related inflation changes remain gaps.

## Run

Install the packages:

python3 -m pip install flask pandas plotly

Start the app:

python3 app.py

Open http://127.0.0.1:5001

Run the tests:

python3 -m unittest discover -s tests

## Features

- Filter the dashboard by month.
- View CPI, federal funds rates, and S&P 500 monthly closes.
- Compare month-over-month CPI and federal funds rate changes.
- Add and save notes tagged Stocks, Policy, or General Observations.
- Access filtered monthly data as JSON.

## API

GET /api/v1/rates

Optional start and end parameters filter the results. Dates must use YYYY-MM-DD and be the first day of a month. The range includes both dates.

Example:

http://127.0.0.1:5001/api/v1/rates?start=2025-01-01&end=2025-03-01

The response is a JSON list. Each record includes observation_date, cpi, fedfunds, sp500, cpi_mom_pct, and fedfunds_mom. Missing values appear as null. Invalid dates or a start date after the end date return status 400. No matching records return an empty list.

## Project files

- app.py: Flask dashboard and API
- db/repository.py: SQLite data and note storage
- services/pipeline.py: CSV loading and validation
- services/analytics.py: Monthly change calculations
- services/charts.py: Plotly charts
- templates/index.html: Dashboard page
- tests/test_app.py: Unit tests
- data/macro_2025_2026.csv: Monthly CPI, federal funds, and S&P 500 data

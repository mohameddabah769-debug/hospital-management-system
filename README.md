# Hospital Management System (Operations Research project)

A Flask web app with two modules:

1. **Queue Management**: M/M/c queueing model (utilization, P0, L, Lq, W, Wq, comparison of server counts).
2. **Inventory Management**: EOQ and reorder point (ROP) for medicines, stored in SQLite.

Stack: Python 3.9+, Flask, SQLite (built into Python), HTML, CSS, JavaScript, Chart.js (a copy is included in `static/js/chart.umd.js`, so the charts work offline).

## Run it

```
cd hospital_management
python -m venv venv
venv\Scripts\activate          (Windows)       source venv/bin/activate   (Mac/Linux)
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in the browser. The database file `database/hospital.db` is created on the first run with four sample medicines (inputs only; EOQ and ROP are always computed live).

## Test it

```
python -m unittest discover -s tests -v
```

## Folder structure

| Path | Purpose |
|---|---|
| `app.py` | Creates the Flask app, registers the API blueprints, serves the three pages, seeds sample medicines. |
| `config.py` | Settings: database path, maximum servers, days per year. |
| `requirements.txt` | Python packages (Flask). |
| `calculations/validators.py` | Input checks (numbers, positive, whole numbers). |
| `calculations/queue_calculator.py` | M/M/c formulas and server comparison. No Flask code. |
| `calculations/inventory_calculator.py` | EOQ, ROP, orders per year, annual cost. No Flask code. |
| `database/schema.sql` | Table definitions: medicines, queue_history, inventory_history. |
| `database/db.py` | Every SQL query. Other files never write SQL. |
| `api/helpers.py` | JSON response shape: success/data or success/error. |
| `api/queue_routes.py` | POST /api/queue/calculate and /api/queue/compare. |
| `api/inventory_routes.py` | POST /api/inventory/calculate, GET and POST /api/medicines, GET /api/dashboard/summary. |
| `templates/base.html` | Sidebar and page frame shared by all pages. |
| `templates/dashboard.html`, `queue.html`, `inventory.html` | The three pages. |
| `static/css/style.css` | Hospital theme, cards, tables, responsive layout. |
| `static/js/common.js` | `api()` fetch helper, number formatting, chart helper, menu toggle. |
| `static/js/dashboard.js`, `queue.js`, `inventory.js` | Page logic: read the form, call the API, show results and charts. |
| `static/js/chart.umd.js` | Chart.js 4.4.1 (library file, do not edit). |
| `tests/test_calculations.py` | Math tests against hand-calculated values and a numerical check. |
| `tests/test_api.py` | Tests every endpoint with Flask's test client. |

## API

All responses are JSON: `{"success": true, "data": {...}}` or `{"success": false, "error": "message"}` (HTTP 400, or 409 for a duplicate medicine name).

| Method and path | Request body | Main result fields |
|---|---|---|
| POST /api/queue/calculate | `arrival_rate`, `service_rate`, `servers` | utilization, p0, L, Lq, W_hours, Wq_hours, W_minutes, Wq_minutes, prob_wait |
| POST /api/queue/compare | `arrival_rate`, `service_rate`, `servers` (list, e.g. [2,3,4]) | `results`: one object per server count, `stable: false` plus `error` when rho >= 1 |
| POST /api/inventory/calculate | `annual_demand`, `ordering_cost`, `holding_cost`, `daily_demand` (optional), `lead_time`, `medicine_name` (optional) | eoq, rop, orders_per_year, cycle_days, annual costs |
| GET /api/medicines | none | `medicines`: stored inputs plus eoq, rop, orders_per_year, status |
| POST /api/medicines | `name`, `annual_demand`, `ordering_cost`, `holding_cost`, `daily_demand` (optional), `lead_time`, `quantity_on_hand` | the saved medicine with computed values |
| GET /api/dashboard/summary | none | extra endpoint used by the dashboard |

## Units and assumptions

- Queue: rates are per **hour**. W and Wq come out in hours and are also given in minutes.
- Inventory: D per year, S per order, H per unit per year, d per day, L in days. If d is empty, d = D / 365.
- M/M/c: Poisson arrivals, exponential service, c identical servers, one FIFO queue, infinite queue. Needs rho < 1.
- EOQ: constant demand, no shortages, no discounts. Annual cost excludes the purchase price.

## Formulas

```
a = lambda / mu          rho = lambda / (c * mu)
P0 = [ sum_{n=0}^{c-1} a^n/n!  +  a^c / (c! (1 - rho)) ]^-1
Lq = P0 * a^c * rho / (c! (1 - rho)^2)     Wq = Lq / lambda
W  = Wq + 1/mu                              L  = lambda * W
EOQ = sqrt(2 D S / H)    ROP = d * L    Orders per year = D / EOQ
```

## Team split

Member 1 (Frontend): `templates/`, `static/css/`, `static/js/` (except `chart.umd.js`).
Member 2 (Backend): `app.py`, `config.py`, `calculations/`, `database/`, `api/`, `tests/`.
They meet at the API contract above.

## Deploy (Railway or any host that runs Flask)

- Start command (also in `Procfile`): `gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 1 --threads 4`
- The port comes from the `PORT` environment variable. Debug is off.
- Optional: set `DATABASE_PATH` to a file on a persistent volume. Without it the SQLite file lives in `database/` and is reset when the host redeploys (sample medicines are re-created).
- Use one worker: SQLite is a single file.

"""POST /api/inventory/calculate, GET/POST /api/medicines, GET /api/dashboard/summary."""
from flask import Blueprint, current_app

from calculations.inventory_calculator import inventory_metrics
from calculations.queue_calculator import compare_servers, mmc_metrics
from calculations.validators import ValidationError, non_negative_number
from database import db
from .helpers import fail, json_body, ok

inventory_bp = Blueprint("inventory_api", __name__)


def _medicine_view(row):
    """Attach EOQ/ROP/orders (computed now from the stored inputs) and stock status."""
    calc = inventory_metrics(row["annual_demand"], row["ordering_cost"], row["holding_cost"],
                             row["daily_demand"], row["lead_time"])
    view = dict(row)
    view.update({"eoq": calc["eoq"], "rop": calc["rop"], "orders_per_year": calc["orders_per_year"],
                 "annual_total_cost": calc["annual_total_cost"]})
    view["status"] = "Reorder now" if row["quantity_on_hand"] <= calc["rop"] else "OK"
    return view


@inventory_bp.post("/api/inventory/calculate")
def calculate():
    body = json_body()
    if body is None:
        return fail("Send a JSON object with annual_demand, ordering_cost, holding_cost, "
                    "daily_demand (optional) and lead_time.")
    try:
        result = inventory_metrics(body.get("annual_demand"), body.get("ordering_cost"),
                                   body.get("holding_cost"), body.get("daily_demand"),
                                   body.get("lead_time"))
    except ValidationError as error:
        return fail(str(error))
    name = str(body.get("medicine_name") or "").strip()[:100] or None
    db.save_inventory_result(current_app.config["DATABASE"], name, result)
    return ok(result)


@inventory_bp.get("/api/medicines")
def list_medicines():
    rows = db.list_medicines(current_app.config["DATABASE"])
    return ok({"medicines": [_medicine_view(r) for r in rows]})


@inventory_bp.post("/api/medicines")
def add_medicine():
    body = json_body()
    if body is None:
        return fail("Send a JSON object with name, annual_demand, ordering_cost, holding_cost, "
                    "daily_demand (optional), lead_time and quantity_on_hand.")
    name = str(body.get("name") or "").strip()
    if not name:
        return fail("Medicine name is required.")
    if len(name) > 100:
        return fail("Medicine name must be at most 100 characters.")
    try:
        calc = inventory_metrics(body.get("annual_demand"), body.get("ordering_cost"),
                                 body.get("holding_cost"), body.get("daily_demand"),
                                 body.get("lead_time"))
        qty = body.get("quantity_on_hand")
        qty = non_negative_number(0 if qty in (None, "") else qty, "Quantity on hand")
    except ValidationError as error:
        return fail(str(error))
    path = current_app.config["DATABASE"]
    try:
        new_id = db.add_medicine(path, name, calc["annual_demand"], calc["ordering_cost"],
                                 calc["holding_cost"], calc["daily_demand"], calc["lead_time"], qty)
    except Exception as error:  # sqlite3.IntegrityError for a duplicate name
        if "UNIQUE" in str(error):
            return fail(f"A medicine named '{name}' already exists.", 409)
        raise
    db.save_inventory_result(path, name, calc)
    row = [r for r in db.list_medicines(path) if r["id"] == new_id][0]
    return ok(_medicine_view(row), 201)


@inventory_bp.get("/api/dashboard/summary")
def dashboard_summary():
    """Extra endpoint used only by the dashboard page. Everything is computed on request."""
    path = current_app.config["DATABASE"]
    last = db.last_queue_inputs(path)
    if last:
        lam, mu, c = last["arrival_rate"], last["service_rate"], last["servers"]
        source = "Last calculation you ran"
    else:
        lam, mu, c = 8.0, 3.0, 3
        source = "Default demo scenario (run the Queue page to replace it)"
    try:
        queue = mmc_metrics(lam, mu, c)
    except ValidationError:
        queue = None
    min_c = int(lam // mu) + 1
    compare = compare_servers(lam, mu, list(range(min_c, min_c + 4)))
    meds = [_medicine_view(r) for r in db.list_medicines(path)]
    return ok({
        "queue": queue,
        "queue_source": source,
        "queue_compare": compare,
        "medicines": meds,
        "medicine_count": len(meds),
        "reorder_count": sum(1 for m in meds if m["status"] == "Reorder now"),
        "queue_calculations": db.count_table(path, "queue_history"),
        "inventory_calculations": db.count_table(path, "inventory_history"),
    })

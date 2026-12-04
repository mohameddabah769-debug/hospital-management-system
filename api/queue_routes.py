"""Queue endpoints: POST /api/queue/calculate and POST /api/queue/compare."""
from flask import Blueprint, current_app

from calculations.queue_calculator import compare_servers, mmc_metrics
from calculations.validators import ValidationError
from database import db
from .helpers import fail, json_body, ok

queue_bp = Blueprint("queue_api", __name__)


@queue_bp.post("/api/queue/calculate")
def calculate():
    body = json_body()
    if body is None:
        return fail("Send a JSON object with arrival_rate, service_rate and servers.")
    try:
        result = mmc_metrics(body.get("arrival_rate"), body.get("service_rate"), body.get("servers"))
    except ValidationError as error:
        return fail(str(error))
    db.save_queue_result(current_app.config["DATABASE"], result)
    return ok(result)


@queue_bp.post("/api/queue/compare")
def compare():
    body = json_body()
    if body is None:
        return fail("Send a JSON object with arrival_rate, service_rate and servers (a list).")
    try:
        results = compare_servers(body.get("arrival_rate"), body.get("service_rate"), body.get("servers"))
    except ValidationError as error:
        return fail(str(error))
    return ok({"results": results})

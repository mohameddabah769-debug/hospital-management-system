"""Application entry point.

Local:       python app.py          (debug is OFF unless FLASK_DEBUG=1)
Production:  gunicorn "app:create_app()"   (see Procfile)
"""
import os

from flask import Flask, render_template

import config
from api.inventory_routes import inventory_bp
from api.queue_routes import queue_bp
from database import db

# Sample INPUT data so the pages are not empty on first run.
# Only inputs are stored; EOQ / ROP are always computed live.
SAMPLE_MEDICINES = [
    # name, annual demand, ordering cost, holding cost/unit/year, daily demand, lead time (days), on hand
    ("Paracetamol 500mg", 36500, 40, 0.8, 100, 5, 700),
    ("Insulin (vial)", 7300, 60, 12, 20, 7, 180),
    ("Surgical gloves (box)", 18250, 30, 2.5, 50, 3, 90),
    ("Amoxicillin 250mg", 10950, 45, 1.5, 30, 6, 400),
]


def create_app(database_path=None, seed=True):
    app = Flask(__name__)
    app.config["DATABASE"] = database_path or config.DATABASE_PATH
    folder = os.path.dirname(app.config["DATABASE"])
    if folder:
        os.makedirs(folder, exist_ok=True)
    db.init_db(app.config["DATABASE"])
    if seed and db.count_medicines(app.config["DATABASE"]) == 0:
        for m in SAMPLE_MEDICINES:
            db.add_medicine(app.config["DATABASE"], *m)

    app.register_blueprint(queue_bp)
    app.register_blueprint(inventory_bp)

    @app.get("/")
    def dashboard():
        return render_template("dashboard.html", active="dashboard")

    @app.get("/queue")
    def queue_page():
        return render_template("queue.html", active="queue")

    @app.get("/inventory")
    def inventory_page():
        return render_template("inventory.html", active="inventory")

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)),
                     debug=os.environ.get("FLASK_DEBUG") == "1")

"""All SQLite access lives here. Other files never write SQL."""
import sqlite3

import config


def get_connection(path=None):
    conn = sqlite3.connect(path or config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path=None):
    """Create the tables if they do not exist."""
    with open(config.SCHEMA_PATH, encoding="utf-8") as f:
        schema = f.read()
    conn = get_connection(path)
    with conn:
        conn.executescript(schema)
    conn.close()


# ---- medicines --------------------------------------------------------------
def add_medicine(path, name, annual_demand, ordering_cost, holding_cost,
                 daily_demand, lead_time, quantity_on_hand):
    conn = get_connection(path)
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO medicines (name, annual_demand, ordering_cost, holding_cost, "
                "daily_demand, lead_time, quantity_on_hand) VALUES (?,?,?,?,?,?,?)",
                (name, annual_demand, ordering_cost, holding_cost,
                 daily_demand, lead_time, quantity_on_hand),
            )
        return cur.lastrowid
    finally:
        conn.close()


def list_medicines(path):
    conn = get_connection(path)
    try:
        return [dict(r) for r in conn.execute("SELECT * FROM medicines ORDER BY id")]
    finally:
        conn.close()


def count_medicines(path):
    conn = get_connection(path)
    try:
        return conn.execute("SELECT COUNT(*) FROM medicines").fetchone()[0]
    finally:
        conn.close()


# ---- history ----------------------------------------------------------------
def save_queue_result(path, r):
    conn = get_connection(path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO queue_history (arrival_rate, service_rate, servers, utilization, "
                "p0, l, lq, w_hours, wq_hours) VALUES (?,?,?,?,?,?,?,?,?)",
                (r["arrival_rate"], r["service_rate"], r["servers"], r["utilization"],
                 r["p0"], r["L"], r["Lq"], r["W_hours"], r["Wq_hours"]),
            )
    finally:
        conn.close()


def last_queue_inputs(path):
    conn = get_connection(path)
    try:
        row = conn.execute(
            "SELECT arrival_rate, service_rate, servers, created_at FROM queue_history "
            "ORDER BY id DESC LIMIT 1").fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def count_table(path, table):
    if table not in ("queue_history", "inventory_history", "medicines"):
        raise ValueError("unknown table")
    conn = get_connection(path)
    try:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    finally:
        conn.close()


def save_inventory_result(path, name, r):
    conn = get_connection(path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO inventory_history (medicine_name, annual_demand, ordering_cost, "
                "holding_cost, daily_demand, lead_time, eoq, rop, orders_per_year) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (name, r["annual_demand"], r["ordering_cost"], r["holding_cost"],
                 r["daily_demand"], r["lead_time"], r["eoq"], r["rop"], r["orders_per_year"]),
            )
    finally:
        conn.close()

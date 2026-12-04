CREATE TABLE IF NOT EXISTS medicines (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    name             TEXT    NOT NULL UNIQUE,
    annual_demand    REAL    NOT NULL,
    ordering_cost    REAL    NOT NULL,
    holding_cost     REAL    NOT NULL,
    daily_demand     REAL    NOT NULL,
    lead_time        REAL    NOT NULL,
    quantity_on_hand REAL    NOT NULL DEFAULT 0,
    created_at       TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS queue_history (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    arrival_rate REAL    NOT NULL,
    service_rate REAL    NOT NULL,
    servers      INTEGER NOT NULL,
    utilization  REAL    NOT NULL,
    p0           REAL    NOT NULL,
    l            REAL    NOT NULL,
    lq           REAL    NOT NULL,
    w_hours      REAL    NOT NULL,
    wq_hours     REAL    NOT NULL,
    created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS inventory_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine_name   TEXT,
    annual_demand   REAL NOT NULL,
    ordering_cost   REAL NOT NULL,
    holding_cost    REAL NOT NULL,
    daily_demand    REAL NOT NULL,
    lead_time       REAL NOT NULL,
    eoq             REAL NOT NULL,
    rop             REAL NOT NULL,
    orders_per_year REAL NOT NULL,
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

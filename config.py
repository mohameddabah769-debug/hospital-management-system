"""Central settings. Change values here, not inside other files."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# On a host, set DATABASE_PATH to a writable file (for example on a mounted volume).
DATABASE_PATH = os.environ.get("DATABASE_PATH") or os.path.join(BASE_DIR, "database", "hospital.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")

MAX_SERVERS = 50          # largest c the queue calculator accepts
DAYS_PER_YEAR = 365       # used when daily demand is left empty: d = D / 365

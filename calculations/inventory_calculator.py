"""Inventory model: EOQ and reorder point.

Units (keep them consistent)
----------------------------
D  annual demand            units per YEAR
S  ordering cost            money per ORDER
H  holding cost             money per UNIT per YEAR
d  daily demand             units per DAY (if empty: D / 365)
L  lead time                DAYS

Formulas
--------
EOQ              = sqrt(2 * D * S / H)
ROP              = d * L
Orders per year  = D / EOQ
Cycle length     = 365 / (orders per year)   days between orders
Annual cost      = (D / EOQ) * S + (EOQ / 2) * H     (ordering + holding, purchase cost excluded)

Assumptions: constant known demand, instant replenishment after the lead time,
no shortages, no quantity discounts.
"""
import math

from config import DAYS_PER_YEAR
from .validators import non_negative_number, positive_number


def inventory_metrics(annual_demand, ordering_cost, holding_cost, daily_demand=None, lead_time=None):
    """Compute EOQ, ROP, orders per year and costs. Raises ValidationError on bad input."""
    demand = positive_number(annual_demand, "Annual demand (D)")
    order_cost = positive_number(ordering_cost, "Ordering cost (S)")
    hold_cost = positive_number(holding_cost, "Holding cost (H)")   # > 0 prevents division by zero
    lead = non_negative_number(lead_time if lead_time not in (None, "") else 0, "Lead time (L)")

    if daily_demand in (None, ""):
        daily = demand / DAYS_PER_YEAR
        daily_source = f"D / {DAYS_PER_YEAR} (daily demand was left empty)"
    else:
        daily = positive_number(daily_demand, "Daily demand (d)")
        daily_source = "entered by user"

    eoq = math.sqrt(2 * demand * order_cost / hold_cost)
    orders = demand / eoq
    rop = daily * lead
    ordering_total = orders * order_cost
    holding_total = (eoq / 2) * hold_cost

    return {
        "annual_demand": demand,
        "ordering_cost": order_cost,
        "holding_cost": hold_cost,
        "daily_demand": daily,
        "daily_demand_source": daily_source,
        "lead_time": lead,
        "eoq": eoq,
        "rop": rop,
        "orders_per_year": orders,
        "cycle_days": DAYS_PER_YEAR / orders,
        "annual_ordering_cost": ordering_total,
        "annual_holding_cost": holding_total,
        "annual_total_cost": ordering_total + holding_total,
    }

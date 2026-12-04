"""Math tests. Run from the project folder:  python -m unittest discover -s tests -v

Expected values come from hand calculation, not from the code under test.
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from calculations.inventory_calculator import inventory_metrics
from calculations.queue_calculator import compare_servers, mmc_metrics
from calculations.validators import ValidationError


def birth_death(lam, mu, c, n_max=3000):
    """Independent check: solve the M/M/c birth-death chain numerically (no closed form used)."""
    p = [1.0]
    for n in range(1, n_max):
        p.append(p[-1] * lam / (min(n, c) * mu))
    total = sum(p)
    p = [x / total for x in p]
    lq = sum((n - c) * p[n] for n in range(c, n_max))
    l = sum(n * p[n] for n in range(n_max))
    return p[0], l, lq


class QueueTests(unittest.TestCase):
    def test_mm2_hand_example(self):
        # lambda=2, mu=2, c=2: a=1, rho=0.5. P0 = 1/(1+1+1/(2*0.5)) = 1/3
        # Lq = (1/3)(1)(0.5)/(2*0.25) = 1/3, L = 1/3 + 1 = 4/3, Wq = 1/6, W = 2/3
        r = mmc_metrics(2, 2, 2)
        self.assertAlmostEqual(r["utilization"], 0.5)
        self.assertAlmostEqual(r["p0"], 1 / 3)
        self.assertAlmostEqual(r["Lq"], 1 / 3)
        self.assertAlmostEqual(r["L"], 4 / 3)
        self.assertAlmostEqual(r["Wq_hours"], 1 / 6)
        self.assertAlmostEqual(r["W_hours"], 2 / 3)

    def test_mm3_erlang_c(self):
        # lambda=4, mu=2, c=3: a=2, rho=2/3. sum=1+2+2=5, last=8/(6*(1/3))=4, P0=1/9
        # Erlang C = 4/9, Lq = (4/9)(2/3)/(1/3) = 8/9, L = 8/9+2 = 26/9
        r = mmc_metrics(4, 2, 3)
        self.assertAlmostEqual(r["p0"], 1 / 9)
        self.assertAlmostEqual(r["prob_wait"], 4 / 9)
        self.assertAlmostEqual(r["Lq"], 8 / 9)
        self.assertAlmostEqual(r["L"], 26 / 9)
        self.assertAlmostEqual(r["Wq_hours"], 2 / 9)
        self.assertAlmostEqual(r["W_hours"], 2 / 9 + 0.5)

    def test_reduces_to_mm1(self):
        # M/M/1: lambda=3, mu=4: rho=.75, L=rho/(1-rho)=3, Lq=rho^2/(1-rho)=2.25, W=1, Wq=.75, P0=.25
        r = mmc_metrics(3, 4, 1)
        self.assertAlmostEqual(r["L"], 3)
        self.assertAlmostEqual(r["Lq"], 2.25)
        self.assertAlmostEqual(r["W_hours"], 1)
        self.assertAlmostEqual(r["Wq_hours"], 0.75)
        self.assertAlmostEqual(r["p0"], 0.25)

    def test_matches_numerical_chain(self):
        for lam, mu, c in [(10, 4, 3), (8, 3, 3), (45, 10, 5), (0.5, 0.6, 1)]:
            r = mmc_metrics(lam, mu, c)
            p0, l, lq = birth_death(lam, mu, c)
            self.assertAlmostEqual(r["p0"], p0, places=6)
            self.assertAlmostEqual(r["L"], l, places=5)
            self.assertAlmostEqual(r["Lq"], lq, places=5)

    def test_little_law_and_units(self):
        r = mmc_metrics(10, 4, 3)
        self.assertAlmostEqual(r["L"], r["arrival_rate"] * r["W_hours"])
        self.assertAlmostEqual(r["Lq"], r["arrival_rate"] * r["Wq_hours"])
        self.assertAlmostEqual(r["Wq_minutes"], r["Wq_hours"] * 60)

    def test_unstable_rejected(self):
        for args in [(10, 4, 2), (8, 4, 2), (5, 1, 4)]:   # rho = 1.25, 1.0, 1.25
            with self.assertRaises(ValidationError) as ctx:
                mmc_metrics(*args)
            self.assertIn("unstable", str(ctx.exception))

    def test_bad_input_rejected(self):
        for args in [(0, 4, 2), (-1, 4, 2), (3, 0, 2), (3, 4, 0), (3, 4, 2.5), ("x", 4, 2),
                     (None, 4, 2), (3, 4, 1000), (float("nan"), 4, 2), (True, 4, 2)]:
            with self.assertRaises(ValidationError):
                mmc_metrics(*args)

    def test_compare_marks_unstable(self):
        res = compare_servers(10, 4, [2, 3, 4])
        self.assertFalse(res[0]["stable"])    # c=2 -> rho 1.25
        self.assertTrue(res[1]["stable"])
        self.assertTrue(res[2]["stable"])
        self.assertLess(res[2]["Wq_hours"], res[1]["Wq_hours"])   # more servers, shorter wait

    def test_large_c_no_overflow(self):
        r = mmc_metrics(450, 10, 50)
        self.assertTrue(math.isfinite(r["Lq"]))


class InventoryTests(unittest.TestCase):
    def test_hand_example(self):
        # D=1200, S=50, H=6: EOQ = sqrt(2*1200*50/6) = sqrt(20000) = 141.4214
        # orders = 1200/141.4214 = 8.4853, ROP = 5*7 = 35
        # cost = 8.4853*50 + 141.4214/2*6 = 424.264 + 424.264 = 848.528
        r = inventory_metrics(1200, 50, 6, 5, 7)
        self.assertAlmostEqual(r["eoq"], math.sqrt(20000))
        self.assertAlmostEqual(r["orders_per_year"], 8.485281, places=5)
        self.assertAlmostEqual(r["rop"], 35)
        self.assertAlmostEqual(r["annual_total_cost"], 848.528137, places=4)

    def test_perfect_square(self):
        # D=10000, S=100, H=5 -> EOQ = sqrt(400000) ; D=800,S=25,H=1 -> sqrt(40000)=200, orders=4
        r = inventory_metrics(800, 25, 1, 2, 10)
        self.assertAlmostEqual(r["eoq"], 200)
        self.assertAlmostEqual(r["orders_per_year"], 4)
        self.assertAlmostEqual(r["rop"], 20)

    def test_daily_demand_default(self):
        r = inventory_metrics(3650, 10, 1, None, 4)
        self.assertAlmostEqual(r["daily_demand"], 10)
        self.assertAlmostEqual(r["rop"], 40)

    def test_zero_holding_cost_rejected(self):
        with self.assertRaises(ValidationError):
            inventory_metrics(1000, 50, 0, 3, 5)

    def test_bad_input_rejected(self):
        for args in [(0, 50, 6, 5, 7), (-5, 50, 6, 5, 7), (1000, 0, 6, 5, 7),
                     ("abc", 50, 6, 5, 7), (1000, 50, 6, -1, 7), (1000, 50, 6, 5, -2)]:
            with self.assertRaises(ValidationError):
                inventory_metrics(*args)


if __name__ == "__main__":
    unittest.main()

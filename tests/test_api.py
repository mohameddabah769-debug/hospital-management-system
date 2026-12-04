"""API tests using Flask's test client and a temporary database. Run: python -m unittest discover -s tests -v"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        self.client = create_app(self.tmp.name, seed=False).test_client()

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_queue_calculate(self):
        r = self.client.post("/api/queue/calculate", json={"arrival_rate": 2, "service_rate": 2, "servers": 2})
        self.assertEqual(r.status_code, 200)
        d = r.get_json()["data"]
        self.assertAlmostEqual(d["p0"], 1 / 3)
        self.assertAlmostEqual(d["Lq"], 1 / 3)

    def test_queue_unstable_and_invalid(self):
        r = self.client.post("/api/queue/calculate", json={"arrival_rate": 10, "service_rate": 4, "servers": 2})
        self.assertEqual(r.status_code, 400)
        self.assertIn("unstable", r.get_json()["error"])
        r = self.client.post("/api/queue/calculate", json={"arrival_rate": "abc", "service_rate": 4, "servers": 2})
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/queue/calculate", data="not json", content_type="text/plain")
        self.assertEqual(r.status_code, 400)

    def test_queue_compare(self):
        r = self.client.post("/api/queue/compare", json={"arrival_rate": 10, "service_rate": 4, "servers": [2, 3, 4]})
        res = r.get_json()["data"]["results"]
        self.assertEqual([x["servers"] for x in res], [2, 3, 4])
        self.assertFalse(res[0]["stable"])
        self.assertTrue(res[1]["stable"])
        r = self.client.post("/api/queue/compare", json={"arrival_rate": 10, "service_rate": 4, "servers": []})
        self.assertEqual(r.status_code, 400)

    def test_inventory_calculate(self):
        r = self.client.post("/api/inventory/calculate",
                             json={"annual_demand": 1200, "ordering_cost": 50, "holding_cost": 6,
                                   "daily_demand": 5, "lead_time": 7})
        d = r.get_json()["data"]
        self.assertAlmostEqual(d["rop"], 35)
        self.assertAlmostEqual(d["eoq"] ** 2, 20000)
        r = self.client.post("/api/inventory/calculate",
                             json={"annual_demand": 1200, "ordering_cost": 50, "holding_cost": 0, "lead_time": 7})
        self.assertEqual(r.status_code, 400)

    def test_medicines_roundtrip(self):
        self.assertEqual(self.client.get("/api/medicines").get_json()["data"]["medicines"], [])
        body = {"name": "Aspirin", "annual_demand": 1200, "ordering_cost": 50, "holding_cost": 6,
                "daily_demand": 5, "lead_time": 7, "quantity_on_hand": 20}
        r = self.client.post("/api/medicines", json=body)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["data"]["status"], "Reorder now")   # 20 <= ROP 35
        meds = self.client.get("/api/medicines").get_json()["data"]["medicines"]
        self.assertEqual(len(meds), 1)
        self.assertAlmostEqual(meds[0]["eoq"] ** 2, 20000)
        self.assertEqual(self.client.post("/api/medicines", json=body).status_code, 409)   # duplicate
        bad = dict(body, name="")
        self.assertEqual(self.client.post("/api/medicines", json=bad).status_code, 400)

    def test_pages_render(self):
        for path in ["/", "/queue", "/inventory"]:
            self.assertEqual(self.client.get(path).status_code, 200)


if __name__ == "__main__":
    unittest.main()

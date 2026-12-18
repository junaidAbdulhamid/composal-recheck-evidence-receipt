import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class CLI(unittest.TestCase):
    def setUp(self):
        self.demo = json.loads((HERE / "demo.json").read_text())

    def run_data(self, data, raw=False):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.json"
            path.write_text(data if raw else json.dumps(data))
            return subprocess.run([sys.executable, str(HERE / "main.py"), str(path)],
                                  capture_output=True, text=True)

    def check(self, code, status=None):
        p = self.run_data(self.demo)
        self.assertEqual(p.returncode, code, p.stderr)
        if status:
            return json.loads(p.stdout)["status"] == status
        self.assertNotIn("Traceback", p.stderr)

    def test_demo(self):
        p = self.run_data(self.demo)
        self.assertEqual(p.returncode, 1)
        r = json.loads(p.stdout)
        self.assertEqual((r["matches"], r["held"]), (1, 4))
        self.assertEqual(r["runs"][1]["reasons"],
                         ["fixture_mismatch", "required_sequence_mismatch"])

    def test_clean(self):
        self.demo["runs"] = self.demo["runs"][:1]
        self.assertTrue(self.check(0, "READY"))

    def test_empty(self):
        self.demo["runs"] = []
        self.assertTrue(self.check(1, "HOLD"))

    def test_duplicate_id(self):
        self.demo["runs"].append(copy.deepcopy(self.demo["runs"][0]))
        self.check(2)

    def test_duplicate_step(self):
        self.demo["runs"] = self.demo["runs"][:1]
        self.demo["runs"][0]["observed"].append("confirm-pickup")
        self.assertTrue(self.check(1, "HOLD"))

    def test_unrelated_observation(self):
        self.demo["runs"] = self.demo["runs"][:1]
        self.demo["runs"][0]["observed"].insert(1, "record-time")
        self.assertTrue(self.check(0, "READY"))

    def test_reported_failure(self):
        self.demo["runs"] = self.demo["runs"][:1]
        self.demo["runs"][0]["passed"] = False
        self.assertTrue(self.check(1, "HOLD"))

    def test_bool_is_not_number(self):
        self.demo["runs"][0]["passed"] = 1
        self.check(2)

    def test_deep_json(self):
        p = self.run_data("["*2000 + "]"*2000, raw=True)
        self.assertEqual(p.returncode, 2)
        self.assertNotIn("Traceback", p.stderr)

    def test_duplicate_json_key(self):
        self.assertEqual(self.run_data('{"a":1,"a":2}', raw=True).returncode, 2)

    def test_missing_contract(self):
        del self.demo["contract"]
        self.check(2)

    def test_blank_role(self):
        self.demo["runs"][0]["role"] = " "
        self.check(2)


if __name__ == "__main__":
    unittest.main()

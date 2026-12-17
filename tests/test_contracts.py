import json
import unittest

from runtime.flow import FLOW_FILE, check_flows, steps_for, routes
from runtime.state import handoff


class FlowContracts(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(FLOW_FILE.read_text())
        self.steps = self.spec["flows"]["new-project"]["steps"]

    def test_required_test(self):
        self.steps.remove(next(s for s in self.steps if s["id"] == "test"))
        with self.assertRaises(ValueError):
            check_flows(self.spec)

    def test_deploy_first(self):
        self.steps.insert(0, self.steps.pop(next(i for i,s in enumerate(self.steps) if s["id"] == "deploy")))
        with self.assertRaises(ValueError):
            check_flows(self.spec)

    def test_duplicate_id(self):
        self.steps[1]["id"] = self.steps[0]["id"]
        with self.assertRaises(ValueError):
            check_flows(self.spec)

    def test_swapped_procedures(self):
        self.steps[0]["skill"], self.steps[1]["skill"] = self.steps[1]["skill"], self.steps[0]["skill"]
        with self.assertRaisesRegex(ValueError, "Wrong procedure"):
            check_flows(self.spec)

    def test_check_all_routes(self):
        check_flows(self.spec)
        for flow, names in routes.items():
            for route in names:
                ids = [s["id"] for s in steps_for(flow, route, True)]
                self.assertLess(ids.index("ci"), ids.index("test"))
                self.assertLess(ids.index("review"), ids.index("pr"))
                self.assertLess(ids.index("pr"), ids.index("deploy"))
                self.assertEqual("repro" in ids, route == "bug")
                self.assertEqual("market" in ids, route in ("explore", "evaluate"))

    def test_unsafe_skip(self):
        next(s for s in self.steps if s["id"] == "test")["when"] = "needs_ui"
        with self.assertRaises(ValueError):
            check_flows(self.spec)

    def test_assignment_review_and_blockers(self):
        run = dict(id="sample", sequence=4, status="active", revision={}, until="review",
                   steps=[dict(id="review", skill="independent-review", status="stale")])
        plan = handoff(run)["assignment"]
        self.assertEqual(plan["role"], "reviewer")
        self.assertTrue(plan["independent"])
        for status in ("blocked", "failed", "running", "passed"):
            run["steps"][0]["status"] = status
            self.assertIsNone(handoff(run)["assignment"])

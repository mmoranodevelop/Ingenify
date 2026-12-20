import json
import shutil
import tempfile
import unittest
from pathlib import Path

from runtime.board import waves
from runtime.dashboard import render
from runtime.evidence import submit
from runtime.flow import ROOT
from runtime.release import ADAPTERS, candidate, release
from runtime.state import control, load_run, migrate, next_step, restore, start, step_for
from runtime.storage import Project

from fixtures.boxes_case import BAD, BOARD, GOOD, OK, PASS, PY, REPORTS, TASK, profile


class Sandbox(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        shutil.copytree(ROOT / "tests/fixtures/boxes", self.root, dirs_exist_ok=True)
        self.p = Project(self.root)
        with self.p.writer():
            self.p.save("infrastructure.json", profile())

    def begin(self, flow="new-project", route="execute", until="improve", pr=False):
        self.run_data = start(self.p, flow, route, "Palermo <b>pickup</b>", until, pr)

    def send(self, key, cmd=None, allow=(), **changes):
        run = load_run(self.p)
        report = {"summary": key, **REPORTS.get(key, {}), **changes}
        name = f"runs/{run['id']}/reports/{key}.json"
        self.p.save(name, report)
        return submit(self.p, run, key, ".ingenify/" + name, cmd, authorized_reruns=allow)

    def reach(self, key):
        while (step := next_step(load_run(self.p))) and step["id"] != key:
            current = step["id"]
            self.send(current, GOOD if current == "test" else None)
        self.assertEqual(step["id"] if step else None, key)

    def operation(self, action, confirm=None):
        return release(self.p, load_run(self.p), action, confirm)

    def prepare(self):
        self.begin()
        self.reach("deploy")
        return self.operation("prepare")["id"]


class Runs(Sandbox):
    def test_operation_trace_links_receipts(self):
        from runtime.storage import checksum
        self.begin("change", "release", "security")
        self.reach("ci")
        files = {k: f".ingenify/engineering/{k}.json" for k in ["design", "trial"]}
        self.send("ci", required_cases=list(files), case_artifacts=files, operation_traces={
            "trial": {"actions": ["create", "read", "delete"], "after": "design"},
            "design": {"actions": ["design"]}})
        first = dict(action="design", operation_id="one", app_id="x", base=0,
                     version=1, before=None, after="a"*64)
        create = dict(first, action="create", operation_id="two", base=1,
                      version=2, before="a"*64, after="b"*64)
        read = dict(create, action="read", operation_id="three", base=2, before="b"*64)
        delete = dict(read, action="delete", operation_id="four", version=3, after="c"*64)
        self.p.save("engineering/design.json", {"operations": [first]})

        def verify(events):
            self.p.save("engineering/trial.json", {"operations": events})
            stats = dict(executed=2, failed=0, cases=dict.fromkeys(files, "passed"),
                         artifacts={k: checksum(self.p.local(v)) for k,v in files.items()})
            self.send("test", [PY, "-c", f"print({json.dumps(stats)!r})"])

        for events in [[create, delete], [create, dict(read, after="d"*64), delete],
                       [dict(create, before="c"*64), read, delete], [create, read, dict(delete, app_id="y")],
                       [create, read, dict(delete, operation_id="one")], [create, read, dict(delete, version=4)],
                       [create, read, dict(delete, version=True)]]:
            with self.assertRaisesRegex(ValueError, "trace"):
                verify(events)
        verify([create, read, delete])
        render(self.p, load_run(self.p))
        self.assertIn("create → read → delete", self.p.state("dashboard.html").read_text())

    def test_batch_trace_requires_stable_targets(self):
        from runtime.storage import checksum
        self.begin("change", "release", "security")
        self.reach("ci")
        files = {"migrate": ".ingenify/engineering/ddl.json", "rows": ".ingenify/engineering/dml.json"}
        self.send("ci", required_cases=list(files), case_artifacts=files, operation_traces={
            "migrate": {"actions": ["reshape"]},
            "rows": {"actions": ["read", "update"], "target_count": 2, "after": "migrate"}})
        migration = dict(action="reshape", operation_id="one", app_id="x", base=1,
                         version=2, before="a"*64, after="b"*64)
        self.p.save("engineering/ddl.json", {"operations": [migration]})
        first = dict(migration, action="read", operation_id="two", base=2,
                     before="b"*64, targets=["private-a", "private-b"])
        last = dict(first, action="update", operation_id="three", version=3, after="c"*64)

        def verify(targets):
            self.p.save("engineering/dml.json", {"operations": [first, dict(last, targets=targets)]})
            stats = dict(executed=2, failed=0, cases=dict.fromkeys(files, "passed"),
                         artifacts={k: checksum(self.p.local(v)) for k,v in files.items()})
            self.send("test", [PY, "-c", f"print({json.dumps(stats)!r})"])

        for bad in (None, [], ["private-a"], ["private-a"]*2, ["private-b", "private-a"],
                    ["private-a", "private-c"], ["private-a", {}]):
            with self.assertRaisesRegex(ValueError, "trace"):
                verify(bad)
        verify(first["targets"])
        render(self.p, load_run(self.p))
        page = self.p.state("dashboard.html").read_text()
        self.assertIn("2 records", page)
        self.assertNotIn("private-a", page)

    def test_invalid_trace_contract(self):
        self.begin("change", "release", "security")
        self.reach("ci")
        for invalid in [{}, {"x":{}}, {"a":{"actions":["read"],"target_count":True}},
                        {"a":{"actions":["design"],"target_count":2}}, {"a":{"actions":[]}}, {"a":{"actions":["read"],"after":"a"}},
                        {"a":{"actions":["read"],"after":"b"}, "b":{"actions":["read"],"after":"a"}}]:
            with self.assertRaisesRegex(ValueError, "trace"):
                self.send("ci", required_cases=["a","b"], case_artifacts={"a":"a","b":"b"},
                          operation_traces=invalid)

    def test_dashboard_renders_verified_visual_frames(self):
        import hashlib
        import struct
        self.begin("change", "release", "security")
        self.reach("ci")
        frames, files, digests = {}, {}, {}
        for name in ("icon", "logo"):
            image = (ROOT / f"assets/{name}.png").read_bytes()
            files[name] = f".ingenify/{name}.png"
            self.p.local(files[name]).write_bytes(image)
            digests[name] = hashlib.sha256(image).hexdigest()
            frames[name] = dict(viewport=list(struct.unpack(">II", image[16:24])),
                                boxes={"title":[8, 8, 40, 20]}, tolerance=1)
        self.send("ci", required_cases=list(files), case_artifacts=files, visual_frames=frames)
        measured = {k:dict(f, reduced_motion_checked=True, keyboard_checked=True, overflow_px=0)
                    for k,f in frames.items()}
        result = json.dumps(dict(executed=2, failed=0, cases=dict.fromkeys(files,"passed"),
                                 artifacts=digests, visual_frames=measured))
        with self.assertRaisesRegex(ValueError, "Stale screenshot"):
            self.send("test", [PY, "-c", f"print({result!r})"], surface="ui", visual_checked=True)
        capture = f"from pathlib import Path\nfor p in {list(files.values())!r}: Path(p).write_bytes(Path(p).read_bytes())"
        self.send("test", [PY, "-c", f"{capture}\nprint({result!r})"], surface="ui", visual_checked=True)
        render(self.p, load_run(self.p))
        snapshot = self.p.state("dashboard.html").read_text()
        self.assertIn("Responsive layout", snapshot)
        self.assertEqual(snapshot.count("0 CSS px"), 2)
        self.p.local(files["logo"]).write_bytes(b"edited")
        self.assertEqual(next_step(load_run(self.p))["id"], "test")

    def test_visual_capture_size_matches_the_declared_viewport(self):
        import struct
        from runtime.evidence import verify_capture
        logo = ROOT / "assets/icon.png"
        size = list(struct.unpack(">II", logo.read_bytes()[16:24]))
        verify_capture(logo, size)
        with self.assertRaisesRegex(ValueError, "PNG"):
            verify_capture(logo, [size[0]+1, size[1]])
        with self.assertRaisesRegex(ValueError, "PNG"):
            verify_capture(ROOT / "README.md", size)

    def test_mockup_requires_the_full_design_set(self):
        from runtime.evidence import check_report
        report = dict(summary="Design", journey="Choose", accessibility="Focus",
                      direction="Booking for commuters", decisions=["Total before action", "Persistent time"],
                      states=dict(ideal="Done", empty="No slots", loading="Pending", error="Retry", overflow="Wrap"),
                      audit_passed=True, inputs=["structure.md", "tokens.css", "other"])
        for path in report["inputs"]:
            (self.root / path).write_text("demo")
        with self.assertRaisesRegex(ValueError, "design audit"):
            check_report(self.p, {}, "interface", report)
        report["inputs"][-1] = "mockup.html"
        (self.root / "mockup.html").write_text("<main>Demo</main>")
        check_report(self.p, {}, "interface", report)
        for change in (dict(states="Ready"), dict(decisions=["same", " Same "]), dict(direction="")):
            with self.assertRaisesRegex(ValueError, "design audit"):
                check_report(self.p, {}, "interface", dict(report, **change))

    def test_responsive_frame_contract(self):
        from runtime.evidence import check_report, visual_result
        frames = {name: dict(viewport=[width, 800], boxes={"panel": [8, 24, width-16, 200]}, tolerance=1)
                  for name, width in [("wide", 1366), ("small", 390)]}
        report = dict(summary="Visual", pipeline="local", build="web", tests="Chrome", inputs=["browser.cjs"],
                      required_cases=list(frames), case_artifacts={k:k+".png" for k in frames}, visual_frames=frames)
        check_report(self.p, {}, "ci", report)
        with self.assertRaisesRegex(ValueError, "narrow"):
            check_report(self.p, {}, "ci", dict(report, visual_frames={"wide":frames["wide"]}))
        valid = {k:dict(f, reduced_motion_checked=True, overflow_px=0, keyboard_checked=True) for k,f in frames.items()}
        self.assertEqual(visual_result(frames,valid)["wide"]["max_delta"], 0)
        for change in [dict(viewport=[390, 800]), dict(boxes={"panel":[8, 26, 1350, 200]}),
                       dict(reduced_motion_checked=False), dict(keyboard_checked=False), dict(overflow_px=1),
                       dict(boxes={"panel":[float("nan"), 24, 1350, 200]})]:
            with self.assertRaises(ValueError):
                visual_result(frames, dict(valid,wide={**valid["wide"], **change}))

    def test_case_source_is_bound_to_matching_input(self):
        from runtime.storage import checksum
        self.begin("change", "release", "security")
        self.reach("ci")
        src, path = ".ingenify/engineering/input.csv", ".ingenify/engineering/receipt.json"
        self.p.save("engineering/input.csv", "code,qty\n003,4")
        self.send("ci", inputs=["stage.py", src], required_cases=["host"],
                  case_artifacts={"host": path}, case_sources={"host": src})

        def command(sha):
            self.p.save("engineering/receipt.json", {"source_sha256": sha})
            payload = json.dumps(dict(executed=1, failed=0, cases={"host": "passed"},
                                      artifacts={"host": checksum(self.p.local(path))}))
            return [PY, "-c", f"print({payload!r})"]

        with self.assertRaisesRegex(ValueError, "Receipt source"):
            self.send("test", command("0" * 64))
        self.send("test", command(checksum(self.p.local(src))))
        render(self.p, load_run(self.p))
        self.assertIn("Source verified", self.p.state("dashboard.html").read_text())
        self.p.save("engineering/input.csv", "code,qty\n003,5")
        self.assertEqual(next_step(load_run(self.p))["id"], "ci")

    def test_multi_source_order_and_staleness(self):
        from runtime.storage import checksum
        self.begin("change", "release", "security")
        self.reach("ci")
        paths = [".ingenify/engineering/parent.csv", ".ingenify/engineering/child.csv"]
        for path, content in zip(paths, ("id\n1", "id,parent\n2,1")):
            self.p.save(path.removeprefix(".ingenify/"), content)
        artifact = ".ingenify/engineering/view.json"
        self.send("ci", inputs=["stage.py", *paths], required_cases=["view"],
                  case_sources={"view": paths}, case_artifacts={"view": artifact})
        digests = [checksum(self.p.local(p)) for p in paths]

        def verify(values):
            self.p.save("engineering/view.json", {"source_sha256": values})
            result = json.dumps(dict(executed=1, failed=0, cases={"view": "passed"},
                                     artifacts={"view": checksum(self.p.local(artifact))}))
            self.send("test", [PY, "-c", f"print({result!r})"])

        for changed in [digests[0], digests[::-1], digests[:1], digests + digests, [digests[0]] * 2]:
            with self.assertRaisesRegex(ValueError, "Receipt source"):
                verify(changed)
        verify(digests)
        render(self.p, load_run(self.p))
        self.assertIn("2 sources verified", self.p.state("dashboard.html").read_text())
        self.p.save("engineering/child.csv", "id,parent\n3,1")
        self.assertEqual(next_step(load_run(self.p))["id"], "ci")

    def test_case_source_contract(self):
        self.begin("change", "release", "security")
        self.reach("ci")
        for sources in [{}, ["stage.py"], {"other":"stage.py"}, {"host":"missing"}, {"host":[]},
                        {"host":"./stage.py"}, {"host":"receipt.json"}, {"host":["stage.py"]},
                        {"host":["stage.py", "stage.py"]}, {"host":["stage.py", None]},
                        {"host":["stage.py", "receipt.json"]}, {"host":["stage.py", "other"]}]:
            with self.assertRaisesRegex(ValueError, "source"):
                self.send("ci", inputs=["stage.py", "receipt.json"], required_cases=["host"],
                          case_artifacts={"host": "receipt.json"}, case_sources=sources)

    def test_native_receipts_are_bound_to_the_executed_case(self):
        import hashlib
        self.begin("change", "release", "security")
        self.reach("ci")
        path = ".ingenify/engineering/receipt.json"
        self.send("ci", required_cases=["host"], case_artifacts={"host": path})
        def result(digest):
            payload = json.dumps(dict(executed=1,failed=0,cases={"host": "passed"},artifacts={"host": digest}))
            return [PY, "-c", f"print({payload!r})"]
        sha = hashlib.sha256(b'{"id":"one"}').hexdigest()
        with self.assertRaisesRegex(ValueError, "artifact"):
            self.send("test", result(sha))
        self.p.save("engineering/receipt.json", '{"id":"one"}')
        with self.assertRaisesRegex(ValueError, "artifact"):
            self.send("test", result("wrong"))
        self.send("test", result(sha))
        run = load_run(self.p)
        render(self.p, run)
        self.assertEqual(self.p.state(f"runs/{run['id']}/dashboard.html").read_bytes(),
                         self.p.state("dashboard.html").read_bytes())
        self.p.save("engineering/receipt.json", '{"id":"two"}')
        self.assertEqual(next_step(load_run(self.p))["id"], "test")

    def test_receipt_contract_rejects_reuse_and_paths_outside_the_project(self):
        self.begin("change", "release", "security")
        self.reach("ci")
        for invalid in [{"other":"one"}, {"a":"../file"}, {"a":""}, {"a":"one","b":"./one"}]:
            with self.assertRaises(ValueError):
                self.send("ci", required_cases=["a","b"], case_artifacts=invalid)

    def test_change_ui_always_needs_visual_evidence(self):
        self.begin("change", "release", "security")
        self.reach("test")
        with self.assertRaisesRegex(ValueError, "UI verification"):
            self.send("test", PASS, surface="ui", visual_checked=False)
        with self.assertRaisesRegex(ValueError, "visual_frames"):
            self.send("test", PASS, surface="ui", visual_checked=True)

    def test_change_ui_declared_before_ci(self):
        self.begin("change", "bug", "security")
        self.send("repro", BAD, needs_ui=True)
        self.send("cause")
        self.send("red", BAD)
        self.reach("ci")
        with self.assertRaisesRegex(ValueError, "visual_frames"):
            self.send("ci", surface="ui")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            self.send("ci", surface="cli")
        control(self.p, "invalidate", load_run(self.p), step="repro")
        self.assertIsNone(load_run(self.p)["needs_ui"])

    def test_capture_rejects_header_only_and_corrupt_png(self):
        from runtime.visual import verify_capture
        import struct
        png = (ROOT / "assets/icon.png").read_bytes()
        viewport = list(struct.unpack(">II", png[16:24]))
        path = self.root / "frame.png"
        for data in (png[:24], png[:-1], png + b"oops", png[:56] + bytes([png[56]^1]) + png[57:]):
            path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "PNG"):
                verify_capture(path, viewport)

    def test_required_cases_cannot_be_skipped_or_claimed_by_report(self):
        self.begin("change", "release", "security")
        self.reach("ci")
        for invalid in [[], [" "], ["client", "client"], "client"]:
            with self.assertRaisesRegex(ValueError, "case"):
                self.send("ci", required_cases=invalid)
        required = ["native-a", "native-b", "viewer"]
        self.send("ci", required_cases=required)
        complete = dict.fromkeys(required, "passed")

        def result(n, cases):
            payload = json.dumps(dict(executed=n, failed=0, cases=cases))
            return [PY, "-c", f"print({payload!r})"]

        for cmd in (PASS, result(3, {"viewer": "passed"}), result(3, dict(complete, viewer="skipped")),
                    result(2, complete), result(3, dict(complete, viewer=True))):
            with self.assertRaisesRegex(ValueError, "case"):
                self.send("test", cmd, cases=complete)
        self.send("test", result(3, complete))
        render(self.p, load_run(self.p))
        self.assertIn("native-b", self.p.state("dashboard.html").read_text())

    def test_customer_discovery(self):
        self.begin(route="explore")
        with self.assertRaises(ValueError):
            self.send("idea", options=["x"] * 20)
        self.send("idea", options=[f"Approach {i}" for i in range(20)])
        self.reach("experiment")
        with self.assertRaises(ValueError):
            self.send("experiment", demand_status="unknown")
        self.send("experiment")
        self.reach("architecture")
        self.assertEqual(step_for(load_run(self.p), "interface")["status"], "skipped")

    def test_expanding_experiment_requires_new_decision(self):
        self.begin(route="evaluate", until="experiment")
        self.reach("experiment")
        self.send("experiment", decision="test", demand_status="unknown")
        run = load_run(self.p)
        self.assertEqual(run["status"], "completed")
        control(self.p, "resume", run, until="scope")
        self.assertEqual(next_step(load_run(self.p))["id"], "experiment")
        with self.assertRaises(ValueError):
            self.send("strategy")
        self.send("experiment")
        self.send("strategy")

    def test_missing_memory_record(self):
        self.begin()
        self.send("idea")
        self.p.state(f"runs/{self.run_data['id']}/decisions/idea.json").unlink()
        self.assertEqual(next_step(load_run(self.p))["id"], "idea")

    def test_ui_gate(self):
        self.begin()
        self.reach("outcome")
        self.send("outcome", needs_ui=True)
        with self.assertRaises(ValueError):
            self.send("architecture")

    def test_board_waits_for_implementation(self):
        self.begin()
        self.reach("implement")
        with self.assertRaises(ValueError):
            self.send("implement", tasks=[TASK])

    def test_removal_requires_a_planned_deletion(self):
        self.begin()
        self.reach("implement")
        (self.root / "boxes.py").unlink()
        with self.assertRaisesRegex(ValueError, "Plan changed"):
            self.send("implement", tasks=[dict(TASK, removed=True, status="passed")])

    def test_planned_removal_must_actually_happen(self):
        self.begin()
        self.reach("plan")
        self.send("plan", tasks=[dict(TASK, removed=True)])
        tasks = [dict(TASK, removed=True, status="passed")]
        with self.assertRaisesRegex(ValueError, "Incomplete deletion"):
            self.send("implement", tasks=tasks)
        (self.root / "boxes.py").unlink()
        self.send("implement", tasks=tasks)
        (self.root / "boxes.py").write_text("restored")
        self.assertEqual(next_step(load_run(self.p))["id"], "implement")

    def test_missing_implementation_reopens_before_ci(self):
        self.begin()
        self.reach("security")
        (self.root / "boxes.py").unlink()
        run = load_run(self.p)
        self.assertEqual(next_step(run)["id"], "implement")
        self.assertEqual(step_for(run, "review")["status"], "stale")

    def test_missing_and_failed_tests(self):
        self.begin()
        self.reach("test")
        with self.assertRaises(ValueError):
            self.send("test")
        with self.assertRaises(ValueError):
            self.send("test", BAD)
        with self.assertRaises(ValueError):
            self.send("review")
        self.assertEqual(next_step(load_run(self.p))["status"], "failed")
        self.send("test", GOOD)
        with self.assertRaises(ValueError):
            self.send("review", independent=False)
        self.send("review")
        with self.assertRaises(ValueError):
            self.send("security", critical=1)

    def test_pr_note_cannot_pass(self):
        self.begin(pr=True)
        self.reach("pr")
        with self.assertRaises(ValueError):
            self.send("pr", url="https://example.org/pr/1")
        with self.assertRaises(ValueError):
            self.operation("prepare")

    def test_stale_worktree_and_reports(self):
        self.begin()
        self.reach("deploy")
        (self.root / "boxes.py").write_text("# changed")
        run = load_run(self.p)
        self.assertEqual(next_step(run)["id"], "test")
        self.assertEqual(step_for(run, "review")["status"], "stale")
        self.p.state(step_for(run, "scope")["evidence"]).unlink()
        self.assertEqual(next_step(load_run(self.p))["id"], "scope")

    def test_bug_replay(self):
        self.begin("change", "bug", "test")
        original = (self.root / "boxes.py").read_text()
        (self.root / "boxes.py").write_text("raise SystemExit(1)")
        self.send("repro", GOOD)
        self.send("cause")
        with self.assertRaises(ValueError):
            self.send("red", OK)
        self.send("red", GOOD)
        self.send("plan")
        (self.root / "boxes.py").write_text(original)
        self.send("implement")
        self.send("ci")
        with self.assertRaises(ValueError):
            self.send("test", OK)
        with self.assertRaises(ValueError):
            self.send("test", PASS, rerun=[GOOD])
        self.send("test", PASS, rerun=[GOOD], allow=["repro"])
        self.assertEqual(load_run(self.p)["status"], "completed")

    def test_read_only_no_mutation(self):
        for route in ("review", "investigate", "catch-up", "explain"):
            with self.assertRaises(ValueError):
                self.begin("change", route)
        self.assertFalse(self.p.state("run.json").exists())

    def test_resume_and_project_boundary(self):
        self.begin()
        self.send("idea")
        run = load_run(self.p)
        control(self.p, "pause", run)
        with self.assertRaises(ValueError):
            self.send("strategy")
        control(self.p, "archive", run)
        self.begin("change", "feature")
        control(self.p, "cancel", self.run_data)
        control(self.p, "archive", self.run_data)
        old = restore(self.p, run["id"])
        control(self.p, "resume", old)
        self.assertEqual(next_step(load_run(self.p))["id"], "strategy")
        self.p.save("project.json", dict(self.p.load("project.json"), id="someone-else"))
        with self.assertRaises(ValueError):
            load_run(self.p)

    def test_lock_and_sequence(self):
        self.begin()
        with self.p.writer():
            with self.assertRaises(ValueError):
                with self.p.writer():
                    self.fail("Concurrent write")
        with self.assertRaises(ValueError):
            load_run(self.p, expect=0)

    def test_legacy_preserves_backup(self):
        data = {"flow": "change", "goal": "fix", "steps": [{"id":"test", "status":"done"}]}
        self.p.save("run.json", data)
        run = migrate(self.p)
        self.assertEqual(self.p.load(run["legacy"]), data)
        self.assertEqual(run["status"], "paused")
        self.assertEqual(next_step(run)["id"], "repro")

    def test_safe_paths(self):
        with self.assertRaises(ValueError):
            self.p.state("../secret")
        (self.root / "link").symlink_to(self.root.parent)
        with self.assertRaises(ValueError):
            self.p.local("link/other")


class Releases(Sandbox):
    def test_release_snapshot_cannot_change_environment_or_drop_receipts(self):
        token = self.prepare()
        for action in ("preview", "apply", "verify"):
            self.operation(action, token)
        original = self.p.load("run.json")
        for mutation in ({"environment": "production"}, {"checks": []},
                         {"approvals": []}, {"release_version": "other"}):
            with self.subTest(mutation=mutation):
                self.p.save("run.json", dict(original, release={**original["release"], **mutation}))
                current = load_run(self.p)
                self.assertEqual(next_step(current)["id"], "deploy")
                self.assertTrue(current["release"]["invalidated"])

    def test_full_journey(self):
        token = self.prepare()
        self.operation("preview", token)
        with self.assertRaises(ValueError):
            self.operation("apply")
        result = self.operation("apply", token)
        self.assertEqual(result["status"], "deployed_unverified")
        with self.assertRaises(ValueError):
            self.operation("apply", token)
        self.operation("verify", token)
        self.reach(None)
        run = load_run(self.p)
        self.assertEqual(run["status"], "completed")
        self.assertEqual(run["release"]["status"], "staging_verified")
        render(self.p, run)
        html = self.p.state("dashboard.html").read_text()
        self.assertIn("staging_verified", html)
        self.assertNotIn("<b>pickup", html)

    def test_changed_target_and_config(self):
        token = self.prepare()
        self.operation("preview", token)
        self.p.save("infrastructure.json", dict(profile(), target="other"))
        with self.assertRaises(ValueError):
            self.operation("apply", token)
        self.assertFalse(self.p.state("staging/boxes.py").exists())

    def test_regenerated_proof_revokes_approval(self):
        token = self.prepare()
        self.operation("preview", token)
        control(self.p, "invalidate", load_run(self.p), step="security")
        self.send("security")
        replacement = self.operation("prepare")
        self.assertNotEqual(token, replacement["id"])
        self.operation("preview", replacement["id"])
        with self.assertRaises(ValueError):
            self.operation("apply", token)

    def test_changed_revision(self):
        token = self.prepare()
        self.operation("preview", token)
        (self.root / "other.py").write_text("x=2")
        with self.assertRaises(ValueError):
            self.operation("apply", token)

    def test_failure_and_recovery(self):
        token = self.prepare()
        self.operation("preview", token)
        self.operation("apply", token)
        self.p.save("staging/boxes.py", "print('wrong version')")
        with self.assertRaises(ValueError):
            self.operation("verify", token)
        self.assertEqual(load_run(self.p)["release"]["status"], "verification_failed")
        with self.assertRaises(ValueError):
            self.operation("rollback")
        self.assertEqual(self.operation("rollback", token)["status"], "rolled_back")

    def test_migrations_require_plan(self):
        self.begin()
        self.p.save("infrastructure.json", dict(profile(), migrations=True))
        with self.assertRaises(ValueError):
            candidate(self.p, self.run_data)

    def test_adapter_contracts(self):
        self.begin()
        for name in ADAPTERS:
            self.p.save("infrastructure.json", profile(name))
            cfg, adapter, spec = candidate(self.p, self.run_data)
            self.assertEqual(cfg["adapter"], name)
            self.assertEqual(len(spec["id"]), 64)


class Scheduling(unittest.TestCase):
    def test_passed_cycles_and_internal_paths(self):
        for task in (dict(TASK, depends=["T1"], status="passed"), dict(TASK, files=[".Git/config"]),
                     dict(TASK, files=[".INGENIFY/run.json"])):
            with self.assertRaises(ValueError):
                waves(dict(BOARD, tasks=[task]))

    def test_equivalent_path_spellings_are_serial(self):
        tasks = [dict(TASK, files=["Café.py"]), dict(TASK, id="T2", files=["./cafe\u0301.py"])]
        self.assertEqual(waves(dict(BOARD, tasks=tasks), 2), [["T1"], ["T2"]])

    def test_budget_and_shared_resources(self):
        a = dict(TASK, id="a")
        b = dict(TASK, id="b", files=["api.py"])
        c = dict(TASK, id="c", depends=["a"])
        board = dict(BOARD, tasks=[a,b,c])
        self.assertEqual(waves(board, 2), [["a","b"],["c"]])
        self.assertEqual(waves(board), [["a"],["b"],["c"]])
        b["resources"] = a["resources"] = ["db"]
        self.assertEqual(waves(board, 2)[0], ["a"])
        a["depends"] = ["c"]
        with self.assertRaises(ValueError):
            waves(board, 2)


class Verification(Sandbox):
    def test_existing_product_release(self):
        self.begin("change", "release", "deploy")
        self.assertEqual(next_step(load_run(self.p))["id"], "plan")
        self.reach("deploy")
        self.assertEqual(self.operation("prepare")["status"], "prepared")

    def test_false_positive_commands(self):
        self.begin()
        self.reach("test")
        for cmd in (OK, [PY, "-c", """print('{"executed":0,"failed":0}')"""],
                    [PY, "-c", """print('{"executed":1,"failed":1}')"""]):
            with self.assertRaises(ValueError):
                self.send("test", cmd)
        self.assertEqual(next_step(load_run(self.p))["id"], "test")

    def test_real_head_and_mock_remote(self):
        def git(*args):
            res = self.p.git("-c", "user.email=fixture@example.org", "-c", "user.name=Fixture",
                             "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args)
            res.check_returncode()
            return res.stdout.decode().strip()

        git("init", "-q")
        git("add", "stage.py", "boxes.py", "Dockerfile", ".dockerignore")
        git("commit", "-qm", "Fixture")
        self.begin(pr=True)
        self.reach("pr")
        pr = dict(url="https://example.org/pull/1", state="OPEN", isDraft=False, headRefOid=git("rev-parse","HEAD"))
        def show(**changes):
            return [PY, "-c", f"print({json.dumps(dict(pr, **changes))!r})"]
        for invalid in [show(state="CLOSED"), show(isDraft=True), show(headRefOid="previous")]:
            with self.assertRaises(ValueError):
                self.send("pr", invalid, url=pr["url"])
        self.send("pr", show(), url=pr["url"])
        self.assertEqual(next_step(load_run(self.p))["id"], "deploy")
        (self.root / "boxes.py").write_text("# new change")
        self.assertEqual(next_step(load_run(self.p))["id"], "test")

    def test_performance_requires_matched_workload(self):
        bench = self.root / "bench.py"
        def sample(n, data="stable"):
            result = dict(samples=[n-1,n,n+1], workload=data, result="same", executed=3, failed=0)
            bench.write_text(f"print({json.dumps(result)!r})")
        cmd = [PY, "-B", "bench.py"]
        sample(100)
        self.begin("change", "performance", "test")
        self.send("baseline", cmd, threshold=70, direction="lower")
        self.reach("test")
        with self.assertRaises(ValueError):
            self.send("test", cmd)
        sample(40, "half the rows")
        with self.assertRaises(ValueError):
            self.send("test", cmd)
        sample(90)
        with self.assertRaises(ValueError):
            self.send("test", cmd)
        sample(60)
        self.assertEqual(self.send("test", cmd)["checks"][0]["median"], 60)

    def test_compatibility_and_equivalence(self):
        for route in ("migration", "refactor"):
            self.begin("change", route, "test")
            self.send("baseline", GOOD)
            self.reach("test")
            with self.assertRaises(ValueError):
                self.send("test", GOOD, target_met=False)
            self.send("test", GOOD)
            control(self.p, "archive", load_run(self.p))

    def test_unreachable_probe(self):
        cfg = profile()
        cfg["commands"]["health"] = BAD
        self.p.save("infrastructure.json", cfg)
        token = self.prepare()
        self.operation("preview", token)
        self.operation("apply", token)
        with self.assertRaises(ValueError):
            self.operation("verify", token)
        self.assertEqual(load_run(self.p)["release"]["status"], "deployed_unverified")
        self.operation("rollback", token)

    def test_budget(self):
        with self.assertRaises(ValueError):
            waves(BOARD, budget=0)
        board = dict(BOARD, tasks=[dict(TASK, cost=10)])
        with self.assertRaises(ValueError):
            waves(board, budget=9)
        self.assertEqual(waves(board, budget=10), [["T1"]])

    def test_release_attempt_cannot_reuse_old_consent(self):
        token = self.prepare()
        self.operation("preview", token)
        self.operation("apply", token)
        self.operation("verify", token)
        control(self.p, "invalidate", load_run(self.p), step="deploy")
        another = self.operation("prepare")
        self.assertNotEqual(token, another["id"])
        self.assertEqual(self.p.load(f"releases/{token}.json")["status"], "staging_verified")
        with self.assertRaises(ValueError):
            self.operation("preview", token)

    def test_migration_requires_transition_before_running(self):
        self.begin("change", "migration")
        with self.assertRaises(ValueError):
            self.send("baseline", GOOD, transition={})
        self.assertEqual(next_step(load_run(self.p))["status"], "pending")

    def test_profile_is_an_untrusted_draft(self):
        from runtime.release import init_profile
        self.p.state("infrastructure.json").unlink()
        (self.root / "pyproject.toml").write_text("[project]")
        draft = init_profile(self.p, "container")["profile"]
        self.assertEqual(draft["runtime"], "Python")
        self.assertEqual(draft["markers"], ["Dockerfile"])
        self.assertFalse(draft["target"])
        with self.assertRaises(ValueError):
            init_profile(self.p, "custom")
        self.begin()
        with self.assertRaises(ValueError):
            candidate(self.p, self.run_data)

    def test_cohort_rates_and_invalidated_input(self):
        from runtime.evidence import cohort
        source = dict(eligible=10, activated=4, retained=2, source="Fixture", window="7 days", retention_window="week 4")
        self.assertEqual(cohort(source), {"activation": 0.4, "retention": 0.5})
        self.assertEqual(cohort(dict(source, eligible=0, activated=0, retained=None)),
                         {"activation": None, "retention": None})
        with self.assertRaises(ValueError):
            cohort(dict(source, retained=5))
        token = self.prepare()
        for action in ("preview", "apply", "verify"):
            self.operation(action, token)
        self.p.save("product/cohort.json", source)
        name = ".ingenify/product/cohort.json"
        self.send("launch", cohort=name, inputs=[name])
        render(self.p, load_run(self.p))
        self.assertIn("40.0%", self.p.state("dashboard.html").read_text())
        self.p.save("product/cohort.json", dict(source, activated=5))
        self.assertEqual(next_step(load_run(self.p))["id"], "launch")

    def test_pilot_is_confined_to_local_staging(self):
        self.begin(route="evaluate", until="deploy")
        self.reach("experiment")
        self.send("experiment", decision="pilot", demand_status="pilot_only", basis="Local test only")
        self.reach("deploy")
        for field, value in [("hosting","cloud"), ("target","public"), ("environment","production")]:
            cfg = dict(profile(), target="local-staging", hosting="local")
            cfg[field] = value
            self.p.save("infrastructure.json", cfg)
            with self.assertRaises(ValueError):
                self.operation("prepare")
        self.p.save("infrastructure.json", dict(profile(), target="local-staging", hosting="local"))
        token = self.operation("prepare")["id"]
        for action in ("preview", "apply", "verify"):
            self.operation(action, token)
        self.assertEqual(load_run(self.p)["release"]["status"], "staging_verified")
        render(self.p, load_run(self.p))
        html = self.p.state("dashboard.html").read_text()
        self.assertIn("Private pilot", html)
        self.assertIn("Demand remains unverified", html)
        self.assertIn("Executed tests", html)
        self.assertIn("Release checks", html)
        self.assertNotIn("boxes.py", html)
        control(self.p, "resume", load_run(self.p), until="launch")
        self.assertEqual(next_step(load_run(self.p))["id"], "experiment")

    def test_ignored_child_uses_its_own_sources(self):
        self.p.git("init", "-q").check_returncode()
        (self.root/".gitignore").write_text("private/\n")
        folder = self.root / "private" / "beta"
        folder.mkdir(parents=True)
        project = Project(folder)
        source = folder / "app.py"
        source.write_text("a = 1")
        rev = project.revision()
        source.write_text("a = 2")
        self.assertNotEqual(project.revision(), rev)
        self.assertEqual(project.revision()["head"], "")

    def test_explicit_environment(self):
        token = self.prepare()
        config = profile()
        config.pop("environment")
        self.p.save("infrastructure.json", config)
        with self.assertRaises(ValueError):
            self.operation("prepare")
        self.p.save("infrastructure.json",dict(config, environment="production", target="fixture"))
        changed = self.operation("prepare")["id"]
        self.assertNotEqual(changed, token)
        for action in ("preview", "apply", "verify"):
            self.operation(action, changed)
        self.assertEqual(load_run(self.p)["release"]["status"], "live_verified")

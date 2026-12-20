"""Run the bundled OpenAI runtime and Chrome against a disposable UI project."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IG = ROOT / "plugins/openai/skills/ingenify/scripts/ingenify.py"
FIXTURE = ROOT / "tests/fixtures/web/booking.html"
RUNNER = ROOT / "tests/hosts/frames.cjs"
# Layout targets in CSS pixels. The browser runner receives only the fixture.
TARGETS = {
    "view-390": ([390, 844], [16, 24, 358, 56], [16, 475, 358, 48]),
    "view-768": ([768, 1024], [16, 24, 736, 56], [16, 475, 736, 48]),
    "view-1440": ([1440, 900], [160, 24, 1120, 56], [920, 318, 360, 48]),
}


def check(root):
    def cli(*args):
        return json.loads(subprocess.check_output([sys.executable, "-B", IG, *args], cwd=root))
    for file in (FIXTURE, RUNNER):
        shutil.copyfile(file, root / file.name)
    run = cli("run", "start", "change", "release", "Check existing schedule UI only", "--until", "test",
              "--scope-reason", "complex", "--approved-through", "test")
    def submit(step, fields, *args):
        report = Path(".ingenify/runs") / run["id"] / "reports" / (step + ".json")
        (root / report).write_text(json.dumps({"summary": step, **fields}))
        return cli("evidence", step, report, *args)

    task = dict(id="booking", requirement="Recover from lost slot", decision="Keep valid data",
                acceptance="Choose another slot by keyboard", files=["booking.html"], depends=[])
    for step, status in (("plan", "pending"), ("implement", "passed")):
        submit(step, dict(version=1, tasks=[dict(task, status=status)]))
    artifacts = {case: f".ingenify/qa/{case}.png" for case in TARGETS}
    frames = {name: dict(viewport=viewport, boxes={"header": header, "#book": button}, tolerance=1)
              for name, (viewport, header, button) in TARGETS.items()}
    submit("ci", dict(pipeline="local", build="html", tests="Chrome and axe-core",
                      inputs=["booking.html", "frames.cjs"], surface="ui", required_cases=list(frames),
                      case_artifacts=artifacts, visual_frames=frames))
    evidence = submit("test", dict(behaviors={"booking": task["acceptance"]}, surface="ui", visual_checked=True),
                      "--", "node", "frames.cjs")
    assert cli("validate")["run"]["status"] == "completed"
    output = ROOT / "build" / "booking"
    output.mkdir(parents=True, exist_ok=True)
    for path in artifacts.values():
        shutil.copyfile(root / path, output / Path(path).name)
    (root / artifacts["view-768"]).write_bytes(b"edited")
    assert cli("run", "status")["next"]["id"] == "test"
    print(json.dumps({name: frame["max_delta"] for name, frame in evidence["checks"][0]["visual_frames"].items()}))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run with assertions enabled")
    with tempfile.TemporaryDirectory() as work:
        check(Path(work))

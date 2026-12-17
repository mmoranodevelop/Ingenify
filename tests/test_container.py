"""Opt-in disposable, network-isolated Docker release scenario."""
import os
import subprocess
import unittest
import uuid

from test_runtime import Sandbox, profile


@unittest.skipUnless(os.environ.get("INGENIFY_DOCKER_TEST") == "1", "requires Docker and the fixture image")
class DockerRelease(Sandbox):
    def test_isolated_container(self):
        image = subprocess.check_output(
            ["docker", "image", "inspect", "ingenify-boxes:local-test", "--format", "{{.Id}}"], text=True
        ).strip()
        tag = "ingenify-test-" + uuid.uuid4().hex[:12]
        self.p.save("image.txt", image)
        config = profile("container")
        config.update(target=tag, artifact=".ingenify/image.txt", packaging="image", hosting="local")
        run = ["docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp"]
        config["commands"] = {
            "preview": [*run, image, "smoke"],
            "apply": [*run, "-d", "--name", tag, "--entrypoint", "python", image,
                      "-c", "import time; time.sleep(90)"],
            **{op: ["docker", "exec", tag, "python", "-B", "/app/boxes.py", op]
               for op in ("health", "smoke", "version")},
            "rollback": ["docker", "stop", "-t", "1", tag],
        }
        self.p.save("infrastructure.json", config)
        token = self.prepare()
        self.operation("preview", token)
        try:
            self.operation("apply", token)
            self.assertEqual(self.operation("verify", token)["status"], "staging_verified")
        finally:
            subprocess.run(config["commands"]["rollback"], check=False)

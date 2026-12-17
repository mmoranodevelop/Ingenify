"""Local demo only. Never contacts a deployment provider."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

dest = Path(".ingenify/staging")
dest.mkdir(exist_ok=True)
target = dest / "boxes.py"
op = sys.argv[1]
if op == "preview":
    subprocess.run([sys.executable, os.environ["INGENIFY_ARTIFACT"], "smoke"], check=True)
elif op == "apply":
    shutil.copyfile(os.environ["INGENIFY_ARTIFACT"], target)
elif op == "rollback":
    target.unlink(missing_ok=True)
elif op in ("health", "version", "smoke"):
    subprocess.run([sys.executable, str(target), op], check=True)
else:
    sys.exit(1)

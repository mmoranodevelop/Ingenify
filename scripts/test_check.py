"""Run behavior tests and, with --repo, validate the checkout too."""
import json
import sys
import unittest
from pathlib import Path

from check_plugin import check

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    executed = result.testsRun - len(result.skipped)
    if not result.wasSuccessful() or not executed:
        sys.exit(1)
    if "--repo" in sys.argv:
        errors = check(ROOT)
        if errors:
            sys.exit("\n".join(errors))
        print("Source checks passed")
    print(json.dumps({"executed": executed, "failed": 0, "skipped": len(result.skipped)}))

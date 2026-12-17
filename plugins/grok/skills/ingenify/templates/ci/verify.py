"""Standard library Python service example. Adapt to the project runner."""
import subprocess
import json
import sys
import unittest

subprocess.run([sys.executable, "-m", "compileall", "-q", "src"], check=True)
suite = unittest.defaultTestLoader.discover("tests")
result = unittest.TextTestRunner().run(suite)
executed = result.testsRun - len(result.skipped)
print(json.dumps({"executed": executed, "failed": len(result.failures) + len(result.errors)}))
if not executed or not result.wasSuccessful():
    raise SystemExit(1)

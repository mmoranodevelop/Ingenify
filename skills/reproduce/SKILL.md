---
metadata: {internal: "true"}
name: reproduce
description: "Observe the reported bug before editing production code."
---

# Reproduce

Run the failure on the matching surface. Record observed and expected behavior. Verify that a nonzero exit represents this symptom, not environment failure. If it already works stop and block the bug run with not-reproduced. Capture the precise trusted reproduction command with evidence repro. Do not edit production code.

For a UI defect set needs_ui true on the reproduction report and capture the starting state. Carry the expected correction into the visual contract.

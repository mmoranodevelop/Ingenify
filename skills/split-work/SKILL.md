---
metadata: {internal: "true"}
name: split-work
description: "Run independent task waves while respecting dependencies, resources and seat limits."
---

# Split work

Read setup and validated board. Run waves with the smaller of max_parallel and available seats. Respect ownership of files and shared resources. Use a separate working area per worker where available. Run only one wave at a time. Each worker gets the frozen contract, file boundaries, done condition and resource ceiling. Record status and evidence in the lead's seats record. A missing result blocks dependent work. Reconcile contracts and test integration before continuing. On retry pass --retry after addressing the blockage, preserving passed tasks. Stop at the agreed budget even if there are tasks left.

Use waves --budget with the remaining cost allowance when a ceiling is set. The lead checks actual spend after each batch.

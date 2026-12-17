---
metadata: {internal: "true"}
name: setup
description: "Plan confirmed workers within the task's budget and host capabilities."
---

# Setup

Write .ingenify/setup.json only for requested scale work. Set mode to design-contest or split-work, run_id to the current run or an isolated contest id, max_parallel to the supported limit and budget to the approved cost or time ceiling. Set seats to unique id, cli, agent and model entries. Use only confirmed capabilities. Fallback host, maker, host-default omits overrides. Use project models when supported. Never execute an arbitrary CLI from configuration.

Reuse still-valid seats. Save .ingenify/seats.json with run_id, seats, status, evidence and cost or elapsed time. Only the lead writes it. Keep evidence for finished slices and retry failed slices after the prerequisite changes. Cap concurrency and projected total usage before each dispatch. Without delegation serialize the work. Isolate proposals and never launch extra seats.

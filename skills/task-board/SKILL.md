---
metadata: {internal: "true"}
name: task-board
description: "Turn accepted requirements into executable tasks with explicit dependency and resource ownership."
---

# Task board

Build a version 1 JSON board with summary and tasks. Each task contains id, requirement, decision, files, depends, acceptance, status and optional resources. Use project-relative paths and stable ids. Reserve shared resources such as migrations and generated clients. Keep implementation status pending until the acceptance check passes. Validate waves with the runtime before delegating. Preserve this plan report and issue a separate implementation report.

With an agreed budget, record a nonnegative integer cost for each task in consistent units. Plan an authorized deletion as a separate task with `removed: true` while the files still exist. Keep that flag in the implementation report and mark the task passed only after verifying all listed paths are absent.

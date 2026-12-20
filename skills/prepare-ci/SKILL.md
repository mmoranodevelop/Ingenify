---
metadata: {internal: "true"}
name: prepare-ci
description: "Prepare the customer's verification pipeline before final tests and PR."
---

# Prepare ci

Inspect the existing workflow, runtime versions, lockfiles, runner and release policy. Reuse the customer's approved system. If missing, adapt the appropriate example under `templates/ci/` to install dependencies deterministically and run real build and behavior checks. Use minimal permissions and no production credentials in pull request jobs. Preserve existing jobs. Validate from a clean checkout. For a project with no hosted CI, supply a repeatable local verification script. Report pipeline, build, tests and input paths. Commit the candidate before final verification when a PR is requested.

Use a reviewed wrapper that emits the test counts required by `skills/ingenify/references/operations.md`. See `templates/ci/verify.py` for a Python example.

For all UI changes declare surface ui and visual_frames. For responsive handoffs freeze narrow and wide viewport rectangles before integration. Bind each visual_frames entry to a viewport PNG and follow `skills/interface-design/references/measurement.md`.

For imported data, cross-device delivery or recorded host actions, apply “Freeze the cases before integration” in `skills/ingenify/references/data-workflows.md`.

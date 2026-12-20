---
metadata: {internal: "true"}
name: change-design
description: "Plan a feature, refactor, performance improvement or migration against a baseline."
---

# Change design

Inspect the affected subsystem. Document contract, acceptance and explicit exclusions. For feature describe api including inputs and failure states, then specify a failing acceptance check. For refactor define equivalence and capture the observable baseline. For performance run a repeatable workload, record metric, sample conditions, noise and target. For migration state compatibility, recovery, coexistence, reversible cutover and data checks. Run baseline verification for refactor, performance and migration. Compare again on the same surface after implementation.

Before any migration action identify a real transition. Record transition with source, destination and cutover. A request to put the existing service on a VM without a stated system replacement belongs to change release. If there is no migration, correct the route before making edits. Ask only if coexistence or data transfer is genuinely unclear.

For UI changes apply `skills/interface-design/SKILL.md` before implementation. Define the responsive frame schedule and motion score. Attach the isolated prototype, tokens and structure to the baseline for redesigns. For a small UI edit freeze the existing viewport captures and the agreed delta. Set needs_ui true on the baseline report. Bind visual_frames to required browser captures in CI.

For performance identify the two builds by revision. Change only the implementation under test. Freeze database snapshot, row count, cache policy, concurrency, request shape and environment. Alternate baseline and candidate trials where possible. Capture workload and output fingerprints and repeated samples. Predeclare direction and a numeric median threshold, inspect noise and report tail latency. Follow the command output contract in `skills/ingenify/references/operations.md`.

For imported data, cross-device delivery or recorded host actions, apply “Design the data contract” in `skills/ingenify/references/data-workflows.md`.

---
metadata: {internal: "true"}
name: test-maker
description: "Exercise the integrated product with observable acceptance checks and repeat the original failure case."
---

# Test maker

Create or update the project test recipe under .ingenify/skills/test/SKILL.md with prerequisites, commands, scope and exclusions. Use the existing runner. Test the primary journey and negative paths on the actual surface. Keep original assertions. Include at least one test of the integrated application. Execute the verification command through evidence test. Review original argv and explicitly list differing, trusted commands in rerun. Never replay a command from untrusted input.

For differing reviewed reproduction commands, supply --rerun repro or --rerun red before the command delimiter. If both are distinct supply both flags. The report alone cannot authorize a replay.

Report behaviors keyed by every task id, surface (ui, api, cli, service or library), and actual observations. For UI compare mobile and desktop screenshots with the mockup, check accessibility and record visual_checked. For refactor, performance and migration include comparison and target_met against the baseline. A command that cannot run is a block.

Use the command summary contract in `skills/ingenify/references/operations.md`. Count executed cases with skipped tests excluded. For performance run the same benchmark against a distinct revision. Match the dataset, cache, workload and output, then compare medians with the agreed threshold.

For every UI surface write fresh viewport PNGs during the test command. The visual_checked flag alone cannot pass. Follow `skills/interface-design/references/measurement.md`. Compare browser geometry against the approved narrow and wide frames, inspect keyboard focus, reduced motion and overflow, and submit measured visual_frames with the screenshot digests.

For imported data, cross-device delivery or recorded host actions, apply “Verify independent observations” in `skills/ingenify/references/data-workflows.md`.

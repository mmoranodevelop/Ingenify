---
metadata: {internal: "true"}
name: start
description: "Route the current purpose and limit the run to the requested deliverable."
---

# Start

Before acting apply `skills/clarify-request/SKILL.md` to the current request. Pause for a complex, ambiguous or high-impact request unless the same scope is already approved. Restate it in the user's language. Translate only on request. When paused, wait for explicit approval of the latest scope before project or run changes. Proceed directly for clear low-impact tasks. A request to explain or plan alone ends in chat. Do not repeat a settled check.

Resolve the requested outcome first. Comparing multiple technical designs or implementations goes to design-contest, even for a new product. Reserve evaluate for commercial viability of a product idea. Deploying a current build onto a specified host is release regardless of packaging. Use migration when the request involves a transition from a previous system, data conversion or compatibility during a cutover. A destination by itself does not imply a migration.

Match intent before inspecting a previous goal. Explain, investigate, review, status and catch-up are read-only unless the user separately requests an edit. Return findings in chat, no file writes or pending run. For investigation trace the call path and separate hypotheses from measured facts. For review rank concrete risks by severity with file, impact and verification. For a contest or split use `skills/ingenify-scale/SKILL.md`.

For a new product choose explore when no idea is fixed, evaluate for a proposed idea, execute for a chosen solution with evidence or explicitly accepted risk. For a change use bug, feature, refactor, performance or migration based on the requested behavior. Use existing infrastructure unless the user requests a change. For a release-only request inspect an existing candidate and its evidence. When a matching run is unavailable, choose change release. Map existing behaviors to tasks and verify the current implementation without adding features.

Use the active run only for a matching goal. Leave unrelated work untouched. Only switch a writable run when the user requests the switch. Explain the effect, pause and archive the previous run, then start the new one. Never switch for a read-only request. Resume by id. Clarify only when two objectives genuinely fit. Cancel on request. Do not consume unrelated conversation. A standalone lesson, model setup, explanation, cleanup or dashboard stops after its requested operation.

Stop at the requested milestone. A vague startup request normally ends at experiment. A scope request ends at scope. A code request ends at security, an explicitly requested PR at pr, a production request at deploy or improve if launch follow-up is included. Never expand a planning request into implementation.

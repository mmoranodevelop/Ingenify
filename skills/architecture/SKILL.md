---
metadata: {internal: "true"}
name: architecture
description: "Compose the project's technical layers, contracts and release constraints."
---

# Architecture

Read `skills/stacks/SKILL.md` and `templates/architecture/decision.md`. Detect existing project conventions and infrastructure. Respect the customer's explicit constraints including cost, operations, data boundaries, cloud, hybrid or on-premise and container or native packaging. Ask only about consequential ambiguity. Freeze external contracts before delegating dependent work.

Report profiles by layer, API contracts and errors, domain shape and its owner, persistence, consistency, migration and restoration plan, tradeoffs, decision and why. Name an invalid state the types should prevent. Separate architectural decisions from deployment target credentials. When alternatives genuinely remain use `skills/ingenify-scale/SKILL.md`. Defer source edits to implementation. Do not create empty modules.

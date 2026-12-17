---
metadata: {internal: "true"}
name: security-check
description: "Review applicable defensive controls, sensitive data boundaries and recovery evidence."
---

# Security check

Use the relevant OWASP ASVS controls for this product. Record evidence or an explicit reason for exclusions for authentication, tenant and object authorization, input validation, secrets, dependency state, personal data, logs, backups and restoration. For billing verify retries, idempotency, webhook authenticity and duplicate events in the test environment. Include negative tenant isolation tests. Review CI permissions and external data transfers. Escalate unresolved legal questions to a qualified reviewer.

Report controls, risks, critical and blocking counts. Unresolved critical or blocking issues stop release. Never claim formal certification.

For imported data, cross-device delivery or recorded host actions, apply “Check disclosure and authorization” in `skills/ingenify/references/data-workflows.md`.

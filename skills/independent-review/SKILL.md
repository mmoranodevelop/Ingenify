---
metadata: {internal: "true"}
name: independent-review
description: "Review the actual candidate in a fresh context after implementation."
---

# Independent review

Provide the reviewer with the exact revision, requirements, contract, test outputs and diff, withholding the implementer's preferred verdict. Check each acceptance criterion, unexpected scope, regressions, missing tests, failure paths and migration effects. Rank findings by impact and cite file and line. Record reviewer, findings, independent and numeric blocking count. A self-review must disclose its limitations. When independent review is unavailable, request human review before passing. After a fix rerun affected checks.

Apply `skills/writing/SKILL.md` to the prose you produce. Preserve technical facts and label unverified claims.

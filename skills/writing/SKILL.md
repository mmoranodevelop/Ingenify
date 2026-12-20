---
metadata: {internal: "true"}
name: writing
description: "Draft or edit clear, factual prose, README instructions, review comments, PR summaries and UI copy. Use for text unslop."
---

# Writing and revision

For code cleanup use `skills/plain-code/SKILL.md`. For prose, work only on the requested text. In a mixed diff preserve code and commands. If “unslop” could mean either behavior, ask which material to change. Apply `skills/clarify-request/SKILL.md` before edits when appropriate.

## Establish the reader's task

For a draft, name the reader, the decision or action, the medium, the length limit and the central claim. For an edit, inventory the original meaning, tone, exclusions and facts first. Use the requested language or preserve the source language when editing. Keep names, quotations, links, citations, values, units, dates, version ranges, flags, code fences, interpolation keys and technical negations intact. Flag contradictions instead of guessing.

## Edit for the medium

- README and guides. Lead with the outcome, then prerequisites, command, expected result and recovery. Keep runnable examples separate from unverified suggestions.
- PR and commit summaries. Name the affected behavior and why it changed. State what was tested and what remains unchecked. Do not invent a successful run.
- Review comments. Start with the triggering condition and consequence. Point to a specific location and propose a test or correction. Address the objection directly.
- Interface copy. Name the action or resulting state. On failure say what happened, whether anything was saved when known, and how to recover. Preserve accessible labels, plural forms and placeholders.
- Product writing. Tie promises to observable behavior. Keep the author's voice and distinguish a proposal from a measured outcome.

## Review both drafts and edits

Apply `references/editorial.md` to the whole passage. Verify each material claim against available evidence. Open accessible citations and confirm they support the exact assertion. Mark inaccessible or unsupported claims separately, request missing evidence when essential, or omit incidental unsupported claims with a note. Never invent replacement figures or sources. Check cadence, repeated structures, required facts and formatting once more. Leave sound passages alone.

Return clean copy by default. For critique only, provide a short diagnosis with specific fixes. For an audit, include before/after excerpts, reasons and unresolved evidence gaps. Only write a file when requested. A revision never authorizes sending or publishing.

For two existing UTF-8 files in an authorized project, optionally run `python3 "$IG" writing-check original.md revision.md` using the installed `scripts/ingenify.py`. Check review_required and inspect the diff for every changed literal. The tool reports counts only. It can miss semantic changes, negation, reordered arguments and complex Markdown. Always check meaning, source support and tone manually. Never create files just to run it on a chat request.

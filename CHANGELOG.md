# Changelog

## 1.3.0 · 20 December 2026

- Find 31 skills in your client or search the local catalog with `npx ingenify skills`. Portable shortcuts use the Ingenify prefix.
- Use `clarify-request` to confirm complex, ambiguous or high-impact work in the user's language. Translate only when asked.
- Review documentation and interface copy with `writing`. Use `plain-code` to clean up code. Check literal changes separately from factual accuracy.
- Use `interface-design` to plan responsive mockups and interactions. UI verification now requires fresh screenshots and measured layouts at two or more widths. Repeat older checks that relied on a flag alone.
- Fix portable uninstall on macOS when two paths point to the same skills directory.

## 1.2.0 · 17 December 2026

- Choose several clients in one terminal session. Select all detected native clients with A or `--all`, or list specific clients with `--only codex,claude`.
- Check each selected installation with `doctor`, register shared Grok and Cursor installations once and keep portable skills separate.
- Install from npm with `npx ingenify` or copy the assistant prompt in the [README](README.md#install-with-an-ai-assistant).

## 1.1.0 · 17 December 2026

- Install the full engineering workflow from one dependency-free Node CLI. Choose a native client or shared portable installation. Verify the registration, update or uninstall with the same manager.
- Expose a single `setup-ingenify` guide through skills.sh. Keep the two operating entry points inside the product.
- Use `run next` to hand the next eligible step to the right role after rechecking the revision and evidence. Include nine role briefs even in clients without a native agent registry.
- Publish a verified installer tarball alongside the six client packages and their SHA-256 checksums.

- Install both portable skills from GitHub without a marketplace. Check integrity, update or remove the pair in a shared, Claude, project or custom directory.
- Add a [copyable workflow](docs/chat.md) for assistants without a skill loader.
- Separate [GitHub adoption signals](docs/adoption.md) from read-only counts of saved local workflows. No background telemetry.

## 1.0.1 · 17 December 2026

- Install from the public GitHub catalog in Codex, import a ZIP in ChatGPT or sync the catalog in a managed workspace.
- Compare designs, plan experiments and review pasted code in chat without setting up a project or changing a pending run.
- Publish verified archives automatically on version tags. Provide a stable OpenAI download, versioned packages and SHA-256 checksums, then verify the published files.
- Add the MIT terms link and brand color for light and dark themes to the OpenAI listing metadata.

## 1.0.0 · Release candidate

- Start with an open problem, a specific idea or a validated product. Connect customer evidence, pricing, MVP scope and launch measurement.
- Design responsive prototypes with measurable layouts, interaction states, motion and accessibility checks.
- Preserve project decisions, pause and resume runs, migrate 0.1.0 records and invalidate evidence after relevant changes.
- Plan independent tasks with explicit ownership, dependencies and budgets. Verify planned removals and reject invalid task graphs.
- Reproduce defects, compare performance, run behavior checks and require independent review before a release.
- Check linked data, batch integrity, offline reconciliation and authorization when a product uses them.
- Prepare an approved artifact for existing infrastructure. Record staging, production, recovery and unverified outcomes separately.
- Install six generated host variants from one Git repository. The three root catalogs point to self-contained plugins with two public skills each.
- Automate Git updates and draft GitHub Releases with versioned OpenAI and host ZIPs. Verify the archive bytes, extracted trees, local catalogs and prospective Git contents.

See [installation and verification](docs/portability.md) for supported surfaces and open checks.

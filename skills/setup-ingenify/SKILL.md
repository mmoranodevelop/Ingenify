---
name: setup-ingenify
description: "Install, verify, update or remove the complete Ingenify engineering plugin for a coding assistant. Use only when the user requests Ingenify setup or troubleshooting."
---

# Set up Ingenify

Reply in the user's language. This skill guides installation. It contains no project workflow, agent team or installer hooks. Never start a project, delegate work, send analytics or change a client profile just because the skill loaded.

1. Identify the requested client, user account, existing copies and available terminal. Do not read credentials or change workspace policies. Explain what will be installed. If the user only wants instructions, stop after giving them.
2. On the user's machine with Node.js 22.20+ and npm, use the official [npm installer](https://www.npmjs.com/package/ingenify) from a clean directory. Review the [GitHub release](https://github.com/mmoranodevelop/Ingenify/releases). Check the version with `npx ingenify@latest --version`. For 1.2.0+ use `--only codex,claude` for multiple clients or use a single name from codex, claude, cursor, grok, antigravity and gemini. On 1.1.0 run one command per client. Select `--all` only if requested for all detected native clients. Use `--only portable` separately for the shared user skills folder.
3. Preview the selected targets with `npx ingenify@latest install --only TARGET --dry-run`, replacing the target or using `--all` as authorized. For a requested install, check the plan and repeat without `--dry-run`. In a non-interactive terminal use `npx --yes ingenify@latest install --only TARGET --yes` for authorized targets. Do not send confirmation keystrokes to a host. Never replace a client-managed copy. Update or uninstall only on an explicit request.
4. Without Node, prefer the existing GitHub catalogs. In a shell use `claude plugin install ingenify --marketplace mmoranodevelop/Ingenify` or `codex plugin marketplace add mmoranodevelop/Ingenify` followed by `codex plugin add ingenify@ingenify-tools`. For other hosts use the [host guide](https://github.com/mmoranodevelop/Ingenify/blob/main/docs/portability.md). With only chat access, provide the [chat workflow](https://github.com/mmoranodevelop/Ingenify/blob/main/docs/chat.md) and disclose the limits.
5. Check the client inventory or CLI doctor, version and enabled state. Distinguish files present from successful activation. Explain any missing requirements. Local verification needs Python 3.12+. Report how to update or uninstall with the same manager. Restart the client and suggest a first read-only request such as “Use Ingenify to review this diff for regressions without editing files.” Do not claim a model session or a live deployment was tested.

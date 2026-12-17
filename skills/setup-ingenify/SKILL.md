---
name: setup-ingenify
description: "Install, verify, update or remove the complete Ingenify engineering plugin for a coding assistant. Use only when the user requests Ingenify setup or troubleshooting."
---

# Set up Ingenify

Reply in the user's language. This skill guides installation. It contains no project workflow, agent team or installer hooks. Never start a project, delegate work, send analytics or change a client profile just because the skill loaded.

1. Identify the requested client, user account, existing copies and available terminal. Do not read credentials or change workspace policies. Explain what will be installed. If the user only wants instructions, stop after giving them.
2. Use the official [GitHub release](https://github.com/mmoranodevelop/Ingenify/releases). On a trusted machine with Node 22.20+ and npm, preview the selected host with `npx https://github.com/mmoranodevelop/Ingenify/releases/download/v1.1.0/ingenify.tgz doctor`. Inspect the release and checksum before running downloaded code. Choose one supported target from codex, claude, cursor, grok, antigravity, gemini or portable. The portable target uses the shared user skills folder. Native plugins may have additional permissions. Keep other installations intact.
3. For an authorized install, run the same command with `install --only TARGET` in place of doctor. Use `--yes` only for an explicitly confirmed target when no interactive terminal is available. For maintenance, select update or uninstall only on an explicit request. Use the latest reviewed release for updates. Do not send confirmation keystrokes to a host. Do not replace a client-managed copy.
4. Without Node, prefer the existing GitHub catalogs. In a shell use `claude plugin install ingenify --marketplace mmoranodevelop/Ingenify` or `codex plugin marketplace add mmoranodevelop/Ingenify` followed by `codex plugin add ingenify@ingenify-tools`. For other hosts use the [host guide](https://github.com/mmoranodevelop/Ingenify/blob/main/docs/portability.md). With only chat access, provide the [chat workflow](https://github.com/mmoranodevelop/Ingenify/blob/main/docs/chat.md) and disclose the limits.
5. Check the client inventory or CLI doctor, version and enabled state. Distinguish files present from successful activation. Explain any missing requirements. Local verification needs Python 3.12+. Report how to update or uninstall with the same manager. Restart the client and suggest a first read-only request such as “Use Ingenify to review this diff for regressions without editing files.” Do not claim a model session or a live deployment was tested.

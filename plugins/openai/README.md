# Ingenify

**Build features, fix bugs, and know what the tests actually covered.**

Ingenify gives developers engineering skills for new and existing codebases. Ask it to trace a bug, compare architectures, or review a pull request. On supported platforms, specialized agents can split the work and review the result independently.

For a bug fix, Ingenify starts by reproducing the failure. It checks the fix against the original case and records the results for that revision. If a relevant input changes, it flags the checks you need to repeat.

## Get started

In Codex, run `codex plugin marketplace add mmoranodevelop/Ingenify` and then `codex plugin add ingenify@ingenify-tools`. Check `codex plugin list`.

On ChatGPT web, open **Plugins → Add ZIP file** where available and select [the release ZIP](https://github.com/mmoranodevelop/Ingenify/releases/latest/download/ingenify-openai.zip). Personal copies need manual updates. Workspace administrators can [import the GitHub catalog](https://github.com/mmoranodevelop/Ingenify#chatgpt-workspaces).

Open a new conversation in your project and choose a skill. Ask in your own language.

- **ingenify** — “Two requests can reserve the last item. Find the cause without editing any files.”
- **ingenify-scale** — “Compare a conditional database update with row locking. Consider correctness, throughput, and implementation cost.”

Search for **Ingenify** or ask “List the Ingenify skills for my task.” Select **clarify-request** to confirm the brief, **interface-design** for a prototype, **writing** for editing prose or **plain-code** for code cleanup. Standalone requests stop at the chosen result. A project workflow reuses these procedures and checks the evidence before advancing.

Starting a product? Ask **ingenify** to test a demand assumption, scope an MVP, or prototype the first user journey.

## Requirements and control

Discovery and planning work in chat. Local verification needs Python 3.12+, a writable project and your build tools. Use the [operator guide](skills/ingenify/references/operations.md) for the CLI. Keep `.ingenify/` private. Review project commands before execution. Production requires explicit confirmation. No separate Ingenify account or backend is required.

See [privacy](PRIVACY.md) and [license](LICENSE). For support, use the [project issues](https://github.com/mmoranodevelop/Ingenify/issues) with a minimal, redacted reproduction when reporting a problem.

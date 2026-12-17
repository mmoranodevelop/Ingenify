![Ingenify](assets/Ingenify-2160x720.png)

# Ingenify

**Turn a customer problem into a tested first release.**

Ingenify is a plugin for developers building startups with AI. Start with a rough idea, a validated product or a repository you already maintain. Ask in your own language. Ingenify helps you decide what to build, tests the result and keeps a record of what still needs your attention.

[Install](#install) · [Try a prompt](#try-a-prompt) · [Run the demo](#run-the-demo) · [Host compatibility](docs/portability.md) · [MIT license](LICENSE)

## Try a prompt

> I want to help bakeries sell leftover bread. What should I test this week before writing code?

Get a proposed customer segment, the riskiest assumption and a small experiment with a measurable threshold. If you already have evidence, share it and go straight to the next decision.

| Your next request | What you get |
|---|---|
| “Three shops agreed to a pilot. Scope a first version for pickup only.” | A one-page brief with the core journey, exclusions, costs and an activation metric. |
| “Design the pickup screen for phone and desktop.” | An interactive prototype, component states, motion rules and checks for keyboard use. |
| “Build the reservation API. Two people might claim the last box.” | An implementation plan, a concurrency test and evidence of who actually got the box. |
| “Review release readiness. Stop before deployment.” | Findings tied to the candidate, missing checks and a recovery plan for your infrastructure. |

You control where work stops. Ask for an investigation to stay read-only. Ask Ingenify to resume a project to pick up from its last verified step.

## Install

**1.0.0 release candidate.** One repository contains ready-to-install plugins for six clients. You can try Ingenify directly from a trusted checkout. Access to the Git repository is required while listings are pending.

```sh
git clone https://github.com/mmoranodevelop/Ingenify.git
cd Ingenify
```

Choose **one** client. Run its commands from the repository root and review the plugin before confirming installation.

| Client | Install |
|---|---|
| Claude Code | `claude plugin install ingenify --marketplace "$PWD"` |
| OpenAI Codex | `codex plugin marketplace add "$PWD"` then `codex plugin add ingenify@ingenify-tools` |
| Google Antigravity | `agy plugin install "$PWD/plugins/antigravity"` |
| Cursor with the unified CLI | `cursor-agent plugin install "$PWD/plugins/cursor"` |

For Grok Build, Gemini CLI, Git catalogs, removal and tested versions, see the [host guide](docs/portability.md). Keep your checkout in place when using a local catalog or linked plugin.

Open a fresh conversation in your project and select **ingenify**. In Claude Code type `/ingenify:ingenify` followed by your goal. Use **ingenify-scale** to compare approaches or divide work across available agents with a shared budget. You can start safely with “Show me what Ingenify can do here without changing anything.”

## What stays under your control

- **Your data.** Discovery works in chat. Ingenify requires no separate account or backend. Your AI host and tools process the context you share. See [privacy](PRIVACY.md).
- **Your project.** Local verification needs a writable project, Python 3.12+ and your own build tools. Decisions and evidence live in `.ingenify/`. Keep it private. Changing relevant inputs reopens checks.
- **Your release.** Review commands before execution. An independent reviewer must clear the candidate. Production needs explicit approval for that artifact and target. A successful staging check establishes staging readiness only.

## Releases

Each folder under `plugins/` is generated from shared sources. GitHub Actions rebuilds and checks the bundles on every branch push and pull request. A matching version tag prepares a draft release with the OpenAI ZIP, the other host archives and SHA-256 checksums. The maintainer reviews the draft and submits each listing separately.

For contributors, edit the shared sources and run `python3 -B scripts/package.py --sync` to refresh the Git catalogs and plugin directories. See [how releases work](docs/portability.md#build-and-release).

## Run the demo

From the checkout run `python3 -B scripts/demo.py` and open `build/demo.html`. The example uses synthetic bakery data and two competing reservations. The application runs locally and stages in a temporary directory. Business assumptions and the reviewer verdict are illustrative.

[Workflow reference](docs/reference.md) · [Design decisions](docs/explanation.md) · [Measurements and limitations](docs/benchmark.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

For help, include your host, version, expected result and a minimal example in [GitHub Issues](https://github.com/mmoranodevelop/Ingenify/issues) when accessible. Keep private data and security reports out of public issues.

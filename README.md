![Ingenify](assets/Ingenify-2160x720.png)

# Ingenify

**Build features, fix bugs, and know what the tests actually covered.**

Ingenify gives developers engineering skills for new and existing codebases. Ask it to trace a bug, compare architectures, or review a pull request. On supported platforms, specialized agents can split the work and review the result independently.

For a bug fix, Ingenify starts by reproducing the failure. It checks the fix against the original case and records the results for that revision. If a relevant input changes, it flags the checks you need to repeat.

[Install](#install) · [Try a prompt](#try-a-prompt) · [Run the demo](#run-the-demo) · [Host compatibility](docs/portability.md) · [MIT license](LICENSE)

## Try a prompt

> Two customers can reserve the last item at the same time. Find the cause without changing the code.

Once you understand the failure, ask for a regression test and a fix. Use the same skills for everyday engineering work or to take a new product from an idea to its first release.

| Try asking | What to expect |
|---|---|
| “Compare a conditional update with row locking for this API.” | A recommendation based on correctness, throughput, and the cost of changing your stack. |
| “Fix the race and prove only one request can succeed.” | A failing case before the fix and the result of rerunning it afterward. |
| “Refactor this module without changing its public API.” | A behavioral baseline and a comparison after the change. |
| “Review this diff. Focus on permissions and test coverage.” | Findings tied to the code, their impact, and missing tests. |
| “What should I test before building a bakery pickup app?” | A customer segment, a demand experiment, and a threshold for deciding whether to build an MVP. |
| “Review release readiness. Stop before deployment.” | Evidence for this revision, outstanding risks, and a recovery plan. |

You control where work stops. Ask for an investigation to stay read-only. Ask Ingenify to resume a project to pick up from its last verified step.

## Install

**1.0.0 release candidate.** One repository contains ready-to-install plugins for six clients. You can try Ingenify directly from a trusted checkout. Choose the client you use below.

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

For help, include your host, version, expected result and a minimal example in [GitHub Issues](https://github.com/mmoranodevelop/Ingenify/issues). Keep private data and security reports out of public issues.

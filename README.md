![Ingenify](https://raw.githubusercontent.com/mmoranodevelop/Ingenify/main/assets/Ingenify-2160x720.png)

# Ingenify

**Give your coding assistant an engineering workflow, from the first question to a verified release.**

Describe a goal in your own language. Ingenify works out what to do next, coordinates the right specialists and keeps decisions and evidence in your project. You can investigate a bug, build a feature, compare architectures or test a product idea before writing code.

> Two customers can reserve the last item at the same time. Find the cause, fix it and prove that only one reservation succeeds.

Ingenify starts with a reproduction, adds a regression test and checks the fix against the original failure. If the code changes after review, it reopens the checks that no longer cover the candidate. A different reviewer must clear it before release. You decide when to stop.

[Install](#install) · [Native commands](#native-plugins) · [ChatGPT ZIP](#chatgpt) · [Any chat](docs/chat.md) · [Run the demo](#run-the-demo)

## Install

Choose **one** method. With Node.js 22.20+ and npm, run the installer directly from [GitHub Releases](https://github.com/mmoranodevelop/Ingenify/releases). No catalog registration or Ingenify account is required.

```sh
npx https://github.com/mmoranodevelop/Ingenify/releases/latest/download/ingenify.tgz
```

Select your client, review the plan and confirm. Restart the client and ask **“Use Ingenify to review this diff without editing files.”** For an explicit target, append `--only codex`, `--only claude`, `--only grok`, `--only cursor`, `--only antigravity` or `--only gemini`. Use `--only portable` for other clients that load shared Agent Skills.

The installer registers the complete plugin with the selected client. Its two entry points are **ingenify** for everyday work and **ingenify-scale** for comparing approaches or coordinating complex tasks. Both use the same project history. The nine specialist roles run as separate agents where supported and authorized. Other clients use the role instructions locally. Verification against a checkout needs Python 3.12+ and the project's tools.

| Need | Choose |
|---|---|
| Inspect, update or remove | [Installer commands](docs/portability.md#ingenify-installer) |
| Use an existing plugin manager | [Codex](#codex) · [Claude Code](#claude-code) · [Other clients](#other-clients) |
| Set up a team | [Managed workspaces](#chatgpt-workspaces) |
| Install offline or for a single project | [Portable setup from a checkout](docs/portability.md#portable-skills) |
| Work without a terminal | [ChatGPT](#chatgpt) or [a workflow to paste in chat](docs/chat.md) |

### Guided setup through skills.sh

```sh
npx skills add mmoranodevelop/Ingenify --skill setup-ingenify
```

Invoke **setup-ingenify** and ask it to set up Ingenify for your client. This installs a guide that helps you select, install and verify the full product. The [skills CLI](https://skills.sh/docs/cli) may count this step even if you stop there. The installer above works independently.

## Try a prompt

> Review the reservation API for concurrency risks. Leave the code unchanged.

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

## Native plugins

Choose one of these alternatives if you prefer the host's plugin manager, specialized agents where supported, or a managed workspace. GitHub hosts the source, catalogs and release files.

### Codex

Run these commands in a terminal with the Codex CLI installed. No manual clone is needed.

```sh
codex plugin marketplace add mmoranodevelop/Ingenify
codex plugin add ingenify@ingenify-tools
codex plugin list
```

Look for `ingenify@ingenify-tools` marked `installed, enabled`. Open a new conversation and ask Ingenify to review a diff or compare two designs. See [updates and removal](docs/portability.md#update-or-remove-ingenify).

### Claude Code

Run one command in a terminal.

```sh
claude plugin install ingenify --marketplace mmoranodevelop/Ingenify
```

Or use these commands inside Claude Code.

```text
/plugin marketplace add mmoranodevelop/Ingenify
/plugin install ingenify@ingenify-tools
```

Start a new session and use `/ingenify:ingenify` followed by your goal.

### ChatGPT

1. [Download ingenify-openai.zip](https://github.com/mmoranodevelop/Ingenify/releases/latest/download/ingenify-openai.zip) from the latest GitHub Release. Keep it zipped. GitHub's **Source code** downloads contain the entire repository.
2. On ChatGPT web, open **Plugins → Add ZIP file** and select the downloaded ZIP. Availability depends on your account and workspace permissions.
3. Open a new chat, select Ingenify and try “Compare two ways to reserve the last item in stock. Keep the comparison in chat.”

A personal import is a copy. To update it, download the latest ZIP and import the new version. Chat can review pasted code and plan work. Running tests against your local checkout requires a host with project and terminal access. [OpenAI's plugin guide](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) explains availability.

### ChatGPT workspaces

Workspace administrators with import access can open **Admin Console → Plugins → Add → Import marketplace** and enter the following settings.

| Field | Value |
|---|---|
| Source | `https://github.com/mmoranodevelop/Ingenify` |
| Path | Leave empty. The catalog is at the repository root. |
| Branch, tag or commit | Use `main` for daily sync or pin `v1.1.0` for a reviewed release. |

Authorize GitHub when prompted. Check **Import results**, then choose which members can install Ingenify. Review the repository before enabling sync, as future catalog additions can be imported automatically. See [OpenAI's workspace import guide](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

### Other clients

Clone with `git clone https://github.com/mmoranodevelop/Ingenify.git`, run `cd Ingenify` and choose **one** client. Review the plugin before confirming installation.

| Client | Install |
|---|---|
| Grok Build | `grok plugin install "$PWD/plugins/grok"` |
| Gemini CLI | `gemini extensions install "$PWD/plugins/gemini"` |
| Google Antigravity | `agy plugin install "$PWD/plugins/antigravity"` |
| Cursor with the unified CLI | `cursor-agent plugin install "$PWD/plugins/cursor"` |

For Git catalogs, removal and tested versions, see the [host guide](docs/portability.md). Keep your checkout in place when using a local catalog or linked plugin.

Open a fresh conversation in your project and select **ingenify**. In Claude Code type `/ingenify:ingenify` followed by your goal. Use **ingenify-scale** to compare approaches or divide work across available agents with a shared budget. You can start safely with “Show me what Ingenify can do here without changing anything.”

## What stays under your control

- **Your data.** Discovery works in chat. Ingenify requires no separate account or backend. Your AI host and tools process the context you share. See [privacy](PRIVACY.md).
- **Your project.** Local verification needs a writable project, Python 3.12+ and your own build tools. Decisions and evidence live in `.ingenify/`. Keep it private. Changing relevant inputs reopens checks.
- **Your release.** Review commands before execution. An independent reviewer must clear the candidate. Production needs explicit approval for that artifact and target. A successful staging check establishes staging readiness only.

## Help us measure adoption

The installer and runtime send no usage events. If you want to share a public signal, react on the [release you tried](https://github.com/mmoranodevelop/Ingenify/releases/latest). Use 👍 after installation, 🚀 after your first real task and ❤️ if you came back for another task. Reactions are optional, linked to your GitHub profile and removable. Skip them to keep your use private.

See [how counts work](docs/adoption.md) for the public report and a local-only project summary. A star helps others find Ingenify.

## Releases

Each [GitHub release](https://github.com/mmoranodevelop/Ingenify/releases) from 1.1.0 includes the standalone installer, a versioned ZIP for each client and [SHA-256 checksums](https://github.com/mmoranodevelop/Ingenify/releases/latest/download/SHA256SUMS). The stable `ingenify-openai.zip` download is identical to the versioned OpenAI ZIP in that release.

GitHub Actions rebuilds and tests the bundles on pushes and pull requests. A matching release tag on a verified commit from `main` publishes the archives and checksums, then downloads and checks them again. Marketplace submissions are separate.

For contributors, edit the shared sources and run `python3 -B scripts/package.py --sync` to refresh the Git catalogs and plugin directories. See [how releases work](docs/portability.md#build-and-release).

## Run the demo

From the checkout run `python3 -B scripts/demo.py` and open `build/demo.html`. The example uses synthetic bakery data and two competing reservations. The application runs locally and stages in a temporary directory. Business assumptions and the reviewer verdict are illustrative.

[Workflow reference](docs/reference.md) · [Design decisions](docs/explanation.md) · [Measurements and limitations](docs/benchmark.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

For help, include your host, version, expected result and a minimal example in [GitHub Issues](https://github.com/mmoranodevelop/Ingenify/issues). Keep private data and security reports out of public issues.

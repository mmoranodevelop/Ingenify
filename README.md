![Ingenify](https://raw.githubusercontent.com/mmoranodevelop/Ingenify/main/assets/Ingenify-2160x720.png)

# Ingenify

**Give your coding assistant an engineering workflow, from the first question to a verified release.**

Describe a goal in your own language. Ingenify works out what to do next, coordinates the right specialists and keeps decisions and evidence in your project. You can investigate a bug, build a feature, compare architectures or test a product idea before writing code.

[Install](#install) · [Find a skill](#find-a-skill) · [Copy an AI prompt](#install-with-an-ai-assistant) · [Native commands](#native-plugins) · [ChatGPT ZIP](#chatgpt) · [Run the demo](#run-the-demo)

## Install

Run this in your terminal with Node.js 22.20+ and npm. The [installer](https://www.npmjs.com/package/ingenify) includes the complete plugin. No marketplace account or repository clone is required.

```sh
npx ingenify
```

1. **Choose your clients.** In version 1.2.0 or later, move with **↑ ↓**, press **Space** to toggle clients or **A** to select all detected native clients.
2. **Review and confirm.** Press **Enter** to see the plan. Confirm once for your user account across projects. Some clients also ask you to trust the plugin.
3. **Restart the selected clients.** Open a project and ask **“Use Ingenify to review this diff without editing files.”**

| Install for | Command |
|---|---|
| Every detected native client | `npx ingenify --all` |
| Codex and Claude Code together (1.2.0+) | `npx ingenify --only codex,claude` |
| One client | `npx ingenify --only cursor` |
| Other assistants that load shared Agent Skills | `npx ingenify --only portable` |

Supported client names are `codex`, `claude`, `grok`, `cursor`, `antigravity` and `gemini`. **All** uses the client CLIs found on your machine. Choose **portable** separately to avoid duplicate skills. If the menu offers a single choice, check `npx ingenify@latest --version`. On 1.1.0, use `--all` or run `--only` once per client.

### Install with an AI assistant

Paste this into any assistant. With terminal access on your machine it can install Ingenify for you. In a web chat it can guide you through setup.

```text
Install Ingenify (https://github.com/mmoranodevelop/Ingenify) for the coding client I'm using. Reply in my language. Without terminal access on my machine, show me how to run npx ingenify locally and stop.

Check Node.js 22.20+, npm and the client CLI. Work in a clean temporary directory. Replace CLIENT with codex, claude, grok, cursor, antigravity or gemini. Ask me only if the target is unclear.

Run npx --yes ingenify@latest install --only CLIENT --dry-run. If the plan matches, replace --dry-run with --yes and run it. Verify with npx --yes ingenify@latest doctor --only CLIENT. Use --all instead of --only CLIENT only if I ask for every client. Preserve existing installs, credentials and trust prompts. Report the verified version, any failures and how to get started.
```

### Other installation options

To download the installer directly from [GitHub Releases](https://github.com/mmoranodevelop/Ingenify/releases), use `npx https://github.com/mmoranodevelop/Ingenify/releases/latest/download/ingenify.tgz` instead.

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

## Find a skill

Open a new conversation and search for **Ingenify**. Pick a specific task or ask “Show me the Ingenify skills for improving an existing app.” The main **ingenify** skill coordinates a complete workflow when your request crosses several steps.

| Pick this skill | Try it |
|---|---|
| `clarify-request` | “Restate this brief in Italian. Explain what you would change and wait for approval.” |
| `interface-design` | “Prototype mobile and desktop booking. Preserve the visitor’s details if a slot sells out.” |
| `writing` | “Tighten this README. Flag unsupported claims and preserve every command.” |
| `plain-code` | “Remove boilerplate from this diff without changing the public API.” |
| `code-review` | “Review my diff for regressions and missing tests. Keep the files untouched.” |
| `market-research` | “Find evidence of demand for a pickup service. Mark assumptions.” |

In Codex, look for `ingenify:writing`. In Claude Code, use `/ingenify:writing`. Portable installations use `ingenify-writing` to avoid collisions. Clients without a selector can use the same tasks in chat.

In Ingenify 1.3.0 and later, search the 31 skills from your terminal. Each result includes an example prompt. Searching leaves your client settings and project untouched.

```sh
npx ingenify skills
npx ingenify skills mockup
npx ingenify skills unslop
```

Already using the npm installer? Run `npx ingenify@latest update --only codex,claude` with the clients you installed, then restart them. For other installation methods, use the [update guide](docs/portability.md).

For complex, ambiguous or high-impact requests, Ingenify restates the outcome, exclusions and acceptance checks in your language. Approve, correct or cancel before work starts. Translation is optional. A simple, precise edit can proceed immediately. Scope approval never grants permission to publish or deploy.

## Try a prompt

> Two customers can reserve the last item at the same time. Find the cause, fix it and prove that only one reservation succeeds.

Ingenify starts with a reproduction, adds a regression test and checks the fix against the original failure. If the code changes after review, it reopens the affected checks. A different reviewer must clear it before release.

Use **ingenify** for everyday work and **ingenify-scale** to compare approaches or coordinate complex tasks. Both use the same project history. The nine specialist roles run as separate agents where supported and authorized. Other clients use the role instructions locally. Verification against a checkout needs Python 3.12+ and the project's tools.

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

GitHub Actions tests the bundles on pushes and pull requests. For new stable tags, the [release workflow](https://github.com/mmoranodevelop/Ingenify/actions/workflows/release.yml) publishes to GitHub Releases and [npm](https://www.npmjs.com/package/ingenify) in parallel after the checks pass. Both channels receive the same `ingenify.tgz`. The workflow downloads both copies and checks them against the tested archive. Marketplace submissions are separate.

For contributors, edit the shared sources and run `python3 -B scripts/package.py --sync` to refresh the Git catalogs and plugin directories. See [how releases work](docs/portability.md#build-and-release).

## Run the demo

From the checkout run `python3 -B scripts/demo.py` and open `build/demo.html`. The example uses synthetic bakery data and two competing reservations. The application runs locally and stages in a temporary directory. Business assumptions and the reviewer verdict are illustrative.

[Workflow reference](docs/reference.md) · [Design decisions](docs/explanation.md) · [Measurements and limitations](docs/benchmark.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

For help, include your host, version, expected result and a minimal example in [GitHub Issues](https://github.com/mmoranodevelop/Ingenify/issues). Keep private data and security reports out of public issues.

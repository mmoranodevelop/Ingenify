![Ingenify](assets/Ingenify-2160x720.png)

# Ingenify

**Build features, fix bugs, and know what the tests actually covered.**

Ingenify is a free, open-source engineering toolkit for coding assistants. **Start from GitHub with no marketplace approval or Ingenify account.** Install two skills in your CLI, use the workflow in chat, or choose a native plugin for supported hosts.

For a bug fix, Ingenify starts by reproducing the failure. It checks the fix against the original case and records the results for that revision. If a relevant input changes, it flags the checks you need to repeat.

[Install from GitHub](#install) · [Paste into any chat](docs/chat.md) · [Native plugins](#native-plugins) · [Run the demo](#run-the-demo)

## Install

**Prefer to ask your coding assistant?** If it has terminal access, paste this request into the client you want to use.

> Install Ingenify from https://github.com/mmoranodevelop/Ingenify for this client without a marketplace. Review the installer and check for existing copies first. Use the supported user-level skills folder, verify both skills and tell me how to invoke them. Leave my project and other skills untouched. If this client cannot load skills, show me the chat workflow instead.

### One setup for multiple CLIs

Run these commands **outside your work project** with Git and Python 3.12+. The installer uses only the standard library. Review the [installer](scripts/install.py) before running it.

```sh
git clone --depth 1 https://github.com/mmoranodevelop/Ingenify.git
python3 Ingenify/scripts/install.py
```

This installs **ingenify** and **ingenify-scale** in `~/.agents/skills` for compatible clients including Codex, Gemini CLI, GitHub Copilot CLI, Grok Build, Antigravity and OpenCode. One copy can serve several clients. On Windows, use `py -3.12` in place of `python3` if needed.

| Your setup | What to do |
|---|---|
| Claude Code | After cloning, use `python3 Ingenify/scripts/install.py --claude` for `~/.claude/skills`. |
| One project only | Add `--project /path/to/project` to the install command. The skills will be visible in the project files. |
| Another skills directory | Use `python3 Ingenify/scripts/install.py --dir /path/to/skills`. |
| No Python or Git | [Download the source](https://github.com/mmoranodevelop/Ingenify/archive/refs/heads/main.zip), extract it and copy **both** folders inside `plugins/openai/skills/` to your client's skills folder. Keep the license. |
| CLI with file access but no skills | Ask it to read `plugins/openai/skills/ingenify/SKILL.md` in the clone. Use `plugins/openai/` as the plugin root and your project as the working directory. |
| Any text chat or model API | [Copy the short workflow](docs/chat.md) into a message. This provides guidance without installing software or running tests. |

Restart your client and look for both skills. Try **“Use Ingenify to review this diff without editing files.”** Select **ingenify-scale** to compare alternatives. The portable install includes procedures, templates and the local runtime. Native agent registration and rules depend on the plugin and host.

Check an installer-managed copy with `python3 Ingenify/scripts/install.py status`. For [updates, removal and client paths](docs/portability.md#portable-skills), repeat the same destination options. Avoid activating duplicate copies in one client. Already have a native plugin? You can keep it.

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
| Branch, tag or commit | Use `main` for daily sync or pin `v1.0.1` for a reviewed release. |

Authorize GitHub when prompted. Check **Import results**, then choose which members can install Ingenify. Review the repository before enabling sync, as future catalog additions can be imported automatically. See [OpenAI's workspace import guide](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

### Other clients

Use the clone from [Install](#install). Run `cd Ingenify` and choose **one** client. Review the plugin before confirming installation.

| Client | Install |
|---|---|
| Claude Code | `claude plugin install ingenify --marketplace "$PWD"` |
| Google Antigravity | `agy plugin install "$PWD/plugins/antigravity"` |
| Cursor with the unified CLI | `cursor-agent plugin install "$PWD/plugins/cursor"` |

For Grok Build, Gemini CLI, Git catalogs, removal and tested versions, see the [host guide](docs/portability.md). Keep your checkout in place when using a local catalog or linked plugin.

Open a fresh conversation in your project and select **ingenify**. In Claude Code type `/ingenify:ingenify` followed by your goal. Use **ingenify-scale** to compare approaches or divide work across available agents with a shared budget. You can start safely with “Show me what Ingenify can do here without changing anything.”

## What stays under your control

- **Your data.** Discovery works in chat. Ingenify requires no separate account or backend. Your AI host and tools process the context you share. See [privacy](PRIVACY.md).
- **Your project.** Local verification needs a writable project, Python 3.12+ and your own build tools. Decisions and evidence live in `.ingenify/`. Keep it private. Changing relevant inputs reopens checks.
- **Your release.** Review commands before execution. An independent reviewer must clear the candidate. Production needs explicit approval for that artifact and target. A successful staging check establishes staging readiness only.

## Help us measure adoption

The installer and runtime send no usage events. If you want to share a public signal, react on the [release you tried](https://github.com/mmoranodevelop/Ingenify/releases/latest). Use 👍 after installation, 🚀 after your first real task and ❤️ if you came back for another task. Reactions are optional, linked to your GitHub profile and removable. Skip them to keep your use private.

See [how counts work](docs/adoption.md) for the public report and a local-only project summary. A star helps others find Ingenify.

## Releases

Each [GitHub release](https://github.com/mmoranodevelop/Ingenify/releases) includes a versioned ZIP for each client and [SHA-256 checksums](https://github.com/mmoranodevelop/Ingenify/releases/latest/download/SHA256SUMS). The stable `ingenify-openai.zip` download is identical to the versioned OpenAI ZIP in that release.

GitHub Actions rebuilds and tests the bundles on pushes and pull requests. A matching release tag on a verified commit from `main` publishes the archives and checksums, then downloads and checks them again. Marketplace submissions are separate.

For contributors, edit the shared sources and run `python3 -B scripts/package.py --sync` to refresh the Git catalogs and plugin directories. See [how releases work](docs/portability.md#build-and-release).

## Run the demo

From the checkout run `python3 -B scripts/demo.py` and open `build/demo.html`. The example uses synthetic bakery data and two competing reservations. The application runs locally and stages in a temporary directory. Business assumptions and the reviewer verdict are illustrative.

[Workflow reference](docs/reference.md) · [Design decisions](docs/explanation.md) · [Measurements and limitations](docs/benchmark.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

For help, include your host, version, expected result and a minimal example in [GitHub Issues](https://github.com/mmoranodevelop/Ingenify/issues). Keep private data and security reports out of public issues.

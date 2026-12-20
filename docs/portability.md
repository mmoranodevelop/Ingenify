# Installation and verified compatibility

Ingenify combines standalone skills with two workflow entry points, **ingenify** for product and engineering work and **ingenify-scale** for comparing options or coordinating tasks. Replies follow the user's language. The host controls file access, subagents, network access and command execution.

## Ingenify installer

Use Node.js 22.20+ and npm. Run `npx ingenify` for the interactive installer. It registers the complete plugin in your user profile across projects. The installer ships six native distributions, their local catalogs and a portable option.

In 1.2.0 or later use **↑ ↓** to move, **Space** to toggle a client, **A** to select or clear all detected native clients, **Enter** to review and **Esc** to cancel. A basic terminal accepts numbers or names separated by commas, or `all`. To automate the same operations use one command at a time.

```sh
npx ingenify doctor
npx ingenify install --only codex,claude --dry-run
npx ingenify install --only codex,claude
npx ingenify doctor --only codex,claude
npx ingenify@latest update --only codex,claude
npx ingenify uninstall --only codex,claude
```

Use `--only codex --only claude` for the same selection, or `--all` for all detected native clients. On 1.1.0, use one client per command or install with `--all`. For a GitHub download, replace `npx ingenify` with `npx https://github.com/mmoranodevelop/Ingenify/releases/latest/download/ingenify.tgz`. In a reviewed checkout use `node cli/ingenify.mjs`.

- **Choose clients.** Select any combination of codex, claude, cursor, grok, antigravity and gemini. Select portable on its own to link the complete workflow to `~/.agents/skills`. It includes nine role briefs. Codex and Gemini also receive these briefs where native agent registration is unavailable. The other four bundles include nine native agent definitions.
- **Review first.** Use `--dry-run` for a plan. The installer needs the client CLI on PATH or the macOS Gemini app's Antigravity helper. `--all` selects detected native clients, grouping the unified Grok and Cursor registry. A failed client does not undo successful installations. Check the client names in the final error and retry just those clients. Use `--yes` only after you have reviewed the client, source and permissions. Host-specific trust dialogs may still appear.
- **Inspect the result.** `doctor` reads inventories. `doctor --only CLIENT` checks the selected clients. In 1.2.0 or later, `doctor --all` verifies every detected native client. Missing or externally managed copies return a nonzero exit code. Verify activation by opening a fresh session. The installer never issues a model prompt. Python 3.12+ is needed for workflows that execute local checks.
- **Keep one owner.** The client may depend on the files in `~/.ingenify-tools/CLIENT/source`. Keep them in place. The installer checks local hashes and refuses to replace unmanaged installations. Use the original manager to remove a conflicting copy. Updates use the version of the installer you launch. If a replacement fails, the CLI tries to restore the previous source and registration. Check any retained backup before retrying. Uninstallation leaves project records intact.
- **Check the release.** Pin a reviewed version, for example `npx ingenify@1.3.0` or `releases/download/v1.3.0/ingenify.tgz`. Download the file and SHA256SUMS from the same GitHub release to verify the digest before running `npx file:./ingenify.tgz`.

### Guided discovery

`npx skills add mmoranodevelop/Ingenify --skill setup-ingenify` offers the setup guide. The full catalog, all procedures and agent definitions ship together. Internal source documents and Claude catalog entries carry discovery metadata so the default skills.sh search only exposes setup. The guide never silently installs, starts work or sends events.

## Direct access

Use `node cli/ingenify.mjs skills` in a checkout or `npx ingenify skills` with version 1.3.0 or later. Append a term such as `review`, `mockup`, `unslop` or `prodotto`. The catalog is read locally and never starts a run. Native clients provide their own namespace. For example, Codex lists `ingenify:interface-design` and Claude Code accepts `/ingenify:interface-design`. The installers prefix portable shortcuts with `ingenify-` and preserve `ingenify` and `ingenify-scale`. Manual copies retain the native directory names. A host controls how it renders the source label.

## Portable skills

For a Python-only installation, run the following outside your work project.

```sh
git clone --depth 1 https://github.com/mmoranodevelop/Ingenify.git
cd Ingenify
python3 scripts/install.py
```

For Claude Code use `python3 scripts/install.py --claude` instead of the last command. The portable skills are independent of any model API. Discovery, available tools and credentials belong to the client. The installer uses the same packaging code as the six hosts and takes its input from the local checkout. No provider login, package registry, background process or marketplace is involved in this step.

| Client documentation | Destination under your home folder | Option |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) | `.agents/skills` | Default |
| [Grok Build](https://docs.grok.com/build/agents-window/skills), [Antigravity](https://antigravity.google/docs/skills/), [OpenCode](https://opencode.ai/docs/skills/) | `.agents/skills` | Default |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills` | `--claude` |
| [Cursor](https://cursor.com/docs/skills) clients using the Cursor-specific path | `.cursor/skills` | `--dir "$HOME/.cursor/skills"` |

Use the default once for shared user-level discovery. For a project, pass `--project /existing/project` (optionally with `--claude`). Check project support and trust settings in that client's documentation. Grok CLI and the Agents Window have different project search paths. Remote hosts need files in their own environment. For custom paths choose a real directory named `skills`, with no symlink in the path. Review project-level files before committing them.

### Maintain a portable install

From the clone, repeat your original location options after each command. For example, use `python3 scripts/install.py status --claude` for Claude Code. The following example is for the default destination.

```sh
python3 scripts/install.py status
git pull --ff-only
python3 scripts/install.py update
```

Inspect the upstream changes before running the updater. Use `python3 scripts/install.py remove` to uninstall. Status verifies the managed skill folders against local checksums. It cannot verify that a client loaded them. The installer refuses unmanaged copies, partial installs, links and edited trees. Back up affected folders and move them aside before reinstalling. If interrupted, inspect any retained backups and confirm no install is active before clearing a leftover `.ingenify-install.lock` directory. Project history stays in place.

For manual installation use the [full catalog](../plugins/openai/skills) from one trusted revision. Keep all folders side by side under `skills/` and include the [license](../LICENSE). The top-level source `skills/` contains internal authoring files and lacks the packaged runtime. Update manual copies together and remove them manually. No Python is needed for chat or prompt-only use. For clients without skill discovery, follow the [plain text and file instructions](chat.md).

On 17 December 2026, temporary user profiles exposed both portable skills through Codex CLI 0.147.0 (`skills/list`), Grok 2.0.15 and the unified `cursor-agent` (`inspect --json`). The latter two used the same implementation. The other portable paths above are based on client documentation. Native plugin checks are listed separately below.

## Install from a trusted checkout

The checkout already contains complete plugins in `plugins/<host>/`. The catalog files at the root make only the intended host variant discoverable. Each distribution includes the [direct skill catalog](../skills/ingenify/references/catalog.json). Entries with a workflow prerequisite remain internal. You need Python 3.12+ to run local workflow commands or rebuild a bundle.

Run the command for your client. These commands install into the current profile. Keep the generated directory in place for clients using local catalogs or symlinks.

| Client | Install | Remove |
|---|---|---|
| Codex | `codex plugin marketplace add "$PWD"` then `codex plugin add ingenify@ingenify-tools` | `codex plugin remove ingenify@ingenify-tools` |
| Claude Code | `claude plugin install ingenify --marketplace "$PWD"` | `claude plugin uninstall ingenify@ingenify-tools` |
| Antigravity | `agy plugin validate "$PWD/plugins/antigravity" --strict` then `agy plugin install "$PWD/plugins/antigravity"` | `agy plugin uninstall ingenify` |
| Cursor format, unified CLI | `cursor-agent plugin install "$PWD/plugins/cursor"` | `cursor-agent plugin uninstall ingenify` |
| Grok Build | `grok plugin install "$PWD/plugins/grok"` | `grok plugin uninstall ingenify` |
| Gemini CLI | `gemini extensions install "$PWD/plugins/gemini"` | `gemini extensions uninstall ingenify` |

## Use a Git catalog

With repository access you can use the Claude Code command `/plugin install ingenify --marketplace mmoranodevelop/Ingenify`. Codex users can run `codex plugin marketplace add mmoranodevelop/Ingenify` and then `codex plugin add ingenify@ingenify-tools`. For Cursor's unified CLI, `cursor-agent plugin marketplace add "$PWD"` indexes the catalog. Use the plugin picker or pass the specific folder to `plugin install`. The desktop extension installer expects a different format.

| Catalog in the repository | Target |
|---|---|
| `.claude-plugin/marketplace.json` | `./plugins/claude` |
| `.agents/plugins/marketplace.json` | `./plugins/openai` |
| `.cursor-plugin/marketplace.json` | `plugins/cursor` |

For Antigravity, use the local checkout command above. Support for selecting a remote subdirectory during partner review remains unconfirmed.

## ChatGPT and managed workspaces

The [installation guide](../README.md#install) covers ChatGPT web and workspace import. The OpenAI ZIP has `plugin.json` at its root and the full skill catalog. It includes local utilities and no remote MCP server. [OpenAI limits public skills-only submissions to selected publishers](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt). Ingenify distributes through GitHub. Installing a catalog or importing a ZIP does not publish a public OpenAI listing.

For workspace import use the repository URL with an empty Path. The root catalog already points to `./plugins/openai`. Choose a tag or commit to freeze the code, or a branch to follow updates. Check the import report and roles before inviting members. See [marketplace sync](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

## Update or remove Ingenify

- **Codex Git catalog.** Run `codex plugin marketplace upgrade ingenify-tools` to refresh the catalog and `codex plugin list` to check the installed version. To reinstall, run `codex plugin remove ingenify@ingenify-tools` followed by `codex plugin add ingenify@ingenify-tools`. To stop using the catalog, remove the plugin first, then run `codex plugin marketplace remove ingenify-tools`.
- **Personal ChatGPT imports.** Import the current [OpenAI release ZIP](https://github.com/mmoranodevelop/Ingenify/releases/latest/download/ingenify-openai.zip) manually. Review the installed version and use the plugin menu to remove an obsolete copy.
- **Managed workspace.** Administrators can check the daily sync or select **Sync now** for a GitHub catalog. Move pinned versions explicitly. For a manually uploaded plugin use **Upload new version** where available.

## First use

Start a fresh conversation, choose the skill and ask “Review this diff for regressions and missing tests. Leave the code unchanged.” In Claude Code use `/ingenify:ingenify` or `/ingenify:ingenify-scale`. Help, status and read-only review should leave the project untouched.

Chat can compare designs, review pasted code or plan a product experiment. Current research needs access to relevant sources. Implementation needs an authorized project. Verification requires trusted tools and a separate reviewer. Production needs additional approval. See [runtime instructions](reference.md) and [privacy](../PRIVACY.md).

If discovery fails, verify the host version, installation path and active profile. Remove a duplicate development install, reload the client and search for Ingenify and confirm the expected skill names. When moving a project, protect `.ingenify/` with the same access controls as the project. Uninstalling the plugin leaves these records in place.

## Local verification on 17 December 2026

On 17 December 2026 the packed 1.2.0 CLI installed and verified Codex and Claude together in a temporary macOS profile. Selecting all detected clients added Antigravity and one registration for the unified Grok and Cursor CLI. Removal left no installation receipts. Gemini CLI was unavailable for this run.

For the 1.3.0 catalog, isolated CLI profiles detected 31 skills in Codex CLI 0.147.0, Claude Code 2.1.352, Grok and Cursor 2.0.15 (shared executable), Antigravity 1.5.31 and Gemini CLI 0.74.0. Both portable installers upgraded a trusted 1.2.0 copy from two to 31 skills, then removed only their own entries. These are local inventory checks. The appearance of desktop selectors, hosted chat behavior and public listings remain unverified.

The 1.1.0 installer was exercised with isolated profiles for Codex CLI 0.147.0, Claude Code 2.1.346, the unified Cursor/Grok 2.0.15 CLI, Antigravity 1.5.27, Gemini CLI 0.74.0 and portable links. These checks cover installation, inventory and removal. They do not establish hosted model behavior, desktop activation, remote Windows paths or a paid subscription. Earlier native bundle checks follow.

All six bundles were generated twice, checked for matching bytes and exercised with read-only plugin files. An automated handoff starts in the Codex bundle, adds evidence through Claude, pauses through Grok and resumes through Antigravity. Gemini and Cursor read the same next step. This test invokes the bundled runtimes outside model sessions.

| Target | Observed in a disposable profile | Remaining coverage |
|---|---|---|
| OpenAI | Agent Plugins schema, Codex CLI 0.147.0 catalog, install, list, remove and reinstall from synthetic 0.9.9 to 1.0.1 | ChatGPT web import, managed workspace sync, remote refresh and public directory eligibility |
| Claude | Claude Code 2.1.346 strict directory and catalog checks, install, list, update from synthetic 0.9.9 and uninstall | Hosted Claude, remote catalog and directory review |
| Google | Antigravity 1.5.32 strict validation, two skills, nine agents, one rule, install, list and uninstall | Desktop use, remote upgrades and marketplace review |
| Cursor | Root marketplace discovery, Cursor-only validation, installation, details, update command and uninstall with `cursor-agent` reporting Grok 2.0.15 unified | Independent IDE activation, remote updates and listing |
| Grok Build | 2.0.15 dual manifest validation, installation, details, update command and uninstall | Actual remote version transition and Agents Window |
| Gemini CLI | 0.74.0 local install, context, two listed skills and uninstall | Remote installation and upgrades |

The native demo uses temporary staging. The Docker case uses an isolated container. Other deployment profiles require validation against the customer's infrastructure. The [benchmark](benchmark.md) explains the scope of the product tests. No hosted approval follows from these checks.

## Build and release

Edit the source material in `skills/`, `agents/`, `scripts/`, `templates/` and `manifests/`. The Git snapshots and three catalog files are generated. Keep manual changes out of those paths. Run `python3 -B scripts/package.py --sync` and review the generated changes together with the source. It replaces generated files, prunes obsolete clean tracked files and refuses to delete unexpected local files.

- **Branch pushes and pull requests** run [Check Ingenify](../.github/workflows/check.yml) with read-only repository permissions. The build produces `ingenify-packages` with the npm tarball, six versioned ZIPs, the stable OpenAI copy and checksums, and `ingenify-git` with the catalog tree and a patch. Branch builds report outdated snapshots. Pull requests fail if the checked-in catalogs or plugin directories differ from a fresh build. Run `python3 -B scripts/package.py --sync` and commit the reviewed changes to the PR branch.
- **Run [Release](../.github/workflows/release.yml) on main** to generate a review branch if the snapshots have changed. Open the comparison link in the job summary, review and merge before tagging. With no drift the job creates no branch.
- **Push a new stable tag** in the form `vX.Y.Z` on a reviewed commit from `main` to publish on both channels. First bump `package.json` and all five source manifests, sync the generated distributions, and commit and push those changes. The workflow checks the tag against the version, verifies the snapshots and rejects npm conflicts before publishing. A branch push, pull request or manual workflow run only rehearses npm publication.

### Publish and verify

Both jobs download the same tested artifact. GitHub Releases receives the six versioned ZIPs, the stable OpenAI copy, `ingenify.tgz` and `SHA256SUMS`. npm receives that exact tarball with provenance and the `latest` tag. The jobs run in parallel and can finish at different times. Release runs queue to avoid racing over `latest`.

The npm package trusts [GitHub Actions through OIDC](https://docs.npmjs.com/trusted-publishers/). The configured repository is `mmoranodevelop/Ingenify`, workflow filename `release.yml`, environment `npm-release`, with direct publication enabled. Keep the environment restricted to version tags. Only the npm job can request an identity token. No npm secret or manual approval is needed per release. Update the trust configuration if you rename the workflow, environment or repository.

Check both jobs in [Release](https://github.com/mmoranodevelop/Ingenify/actions/workflows/release.yml). GitHub re-downloads every asset. After publication the npm job waits up to 10 minutes for the version, tarball and `latest` tag to propagate. It retries only registry reads and finishes as soon as the tag, SHA-512 integrity and downloaded bytes match. A conflicting payload or newer `latest` fails immediately.

If one channel fails, inspect the logs and re-run the failed jobs for the same tag. A published npm version with matching bytes is verified without another publish. A different payload under the same version, an older candidate or an existing GitHub draft requires investigation. Never move a tag to different code. For a corrected build, use a new version. Marketplace submissions remain separate.

## Reproduce the checks

```sh
node --test tests/cli.test.mjs
python3 -B scripts/test_check.py --repo
python3 -B scripts/package.py --check
python3 -B scripts/validation/publication.py
python3 -B tests/hosts/smoke.py claude codex cursor-agent agy
```

Use a fresh `dist/` directory per version. It holds a staging copy of the catalogs and host trees, the archives and checksums. To keep an older build use `--out PATH` on the generator and `--dist PATH` on the publication check. Demo output and benchmark files go under `build/`. The offline publication check needs full Git history. It compares release directories, catalogs and ZIPs with a fresh build on the same Python and zlib versions. It also checks the index, prospective source and Git history for known local paths and credential patterns. Manual review remains necessary.

The smoke script uses temporary profiles. Named clients are mandatory. Without arguments it reports unavailable clients and exercises those found on PATH. Only the test profiles use automatic trust for the locally built copies. For development-only schema checks install PyYAML and jsonschema in an isolated environment, then run `python3 -B scripts/validation/schemas.py --official` after packaging. This fetches the [Agent Plugins](https://agent-plugins.org/specification) and [Antigravity](https://antigravity.google/docs/build-plugins/) schemas.

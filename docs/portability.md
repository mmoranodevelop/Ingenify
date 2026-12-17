# Installation and verified compatibility

Ingenify has two entry points, **ingenify** for product and engineering work and **ingenify-scale** for comparing options or coordinating tasks. Replies follow the user's language. The host controls file access, subagents, network access and command execution.

## Install from a trusted checkout

The checkout already contains complete plugins in `plugins/<host>/`. The catalog files at the root make only the intended host variant discoverable. Each distribution offers two public skills. You need Python 3.12+ to run local workflow commands or rebuild a bundle.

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

For Antigravity, use the local checkout command above. Support for selecting a remote subdirectory during partner review remains unconfirmed. The OpenAI directory takes the ZIP with `plugin.json` at its root. The Codex catalog is separate from that upload.

## First use

Start a fresh conversation, choose the skill and ask “Review this diff for regressions and missing tests. Leave the code unchanged.” In Claude Code use `/ingenify:ingenify` or `/ingenify:ingenify-scale`. Help, status and read-only review should leave the project untouched.

Chat can compare designs, review pasted code or plan a product experiment. Current research needs access to relevant sources. Implementation needs an authorized project. Verification requires trusted tools and a separate reviewer. Production needs additional approval. See [runtime instructions](reference.md) and [privacy](../PRIVACY.md).

If discovery fails, verify the host version, installation path and active profile. Remove a duplicate development install, reload the client and confirm the two skills. When moving a project, protect `.ingenify/` with the same access controls as the project. Uninstalling the plugin leaves these records in place.

## Local verification on 17 December 2026

All six bundles were generated twice, checked for matching bytes and exercised with read-only plugin files. An automated handoff starts in the Codex bundle, adds evidence through Claude, pauses through Grok and resumes through Antigravity. Gemini and Cursor read the same next step. This test invokes the bundled runtimes outside model sessions.

| Target | Observed in a disposable profile | Remaining coverage |
|---|---|---|
| OpenAI | Agent Plugins schema, Codex CLI 0.147.0 catalog, install, list, remove and reinstall from synthetic 0.9.9 to 1.0.0 | ChatGPT, remote refresh, desktop classification and directory review |
| Claude | Claude Code 2.1.346 strict directory and catalog checks, install, list, update from synthetic 0.9.9 and uninstall | Hosted Claude, remote catalog and directory review |
| Google | Antigravity 1.5.32 strict validation, two skills, nine agents, one rule, install, list and uninstall | Desktop use, remote upgrades and marketplace review |
| Cursor | Root marketplace discovery, Cursor-only validation, installation, details, update command and uninstall with `cursor-agent` reporting Grok 2.0.15 unified | Independent IDE activation, remote updates and listing |
| Grok Build | 2.0.15 dual manifest validation, installation, details, update command and uninstall | Actual remote version transition and Agents Window |
| Gemini CLI | 0.74.0 local install, context, two listed skills and uninstall | Remote installation and upgrades |

The native demo uses temporary staging. The Docker case uses an isolated container. Other deployment profiles require validation against the customer's infrastructure. The [benchmark](benchmark.md) explains the scope of the product tests. No hosted approval follows from these checks.

## Build and release

Edit the source material in `skills/`, `agents/`, `scripts/`, `templates/` and `manifests/`. The Git snapshots and three catalog files are generated. Keep manual changes out of those paths. Run `python3 -B scripts/package.py --sync` and review the generated changes together with the source. It replaces generated files, prunes obsolete clean tracked files and refuses to delete unexpected local files.

- **Branch pushes and pull requests** run [Check Ingenify](../.github/workflows/check.yml) with read-only repository permissions. The build produces `ingenify-packages` with six ZIPs and checksums, and `ingenify-git` with the catalog tree and a patch. Branch builds report outdated snapshots. Pull requests fail if the checked-in catalogs or plugin directories differ from a fresh build. Run `python3 -B scripts/package.py --sync` and commit the reviewed changes to the PR branch.
- **Run [Release](../.github/workflows/release.yml) on main** to generate a review branch if the snapshots have changed. Open the comparison link in the job summary, review and merge before tagging. With no drift the job creates no branch.
- **Push a version tag** such as `v1.0.0` on a reviewed commit from main. The workflow verifies the tag against the manifest versions, requires matching snapshots and creates a draft GitHub Release from the verified archives. Publishing and marketplace submission are separate owner actions.

## Reproduce the checks

```sh
python3 -B scripts/test_check.py --repo
python3 -B scripts/package.py --check
python3 -B scripts/validation/publication.py
python3 -B tests/hosts/smoke.py claude codex cursor-agent agy
```

Use a fresh `dist/` directory per version. It holds a staging copy of the catalogs and host trees, the archives and checksums. To keep an older build use `--out PATH` on the generator and `--dist PATH` on the publication check. Demo output and benchmark files go under `build/`. The offline publication check needs full Git history. It compares release directories, catalogs and ZIPs with a fresh build on the same Python and zlib versions. It also checks the index, prospective source and Git history for known local paths and credential patterns. Manual review remains necessary.

The smoke script uses temporary profiles. Named clients are mandatory. Without arguments it reports unavailable clients and exercises those found on PATH. Only the test profiles use automatic trust for the locally built copies. For development-only schema checks install PyYAML and jsonschema in an isolated environment, then run `python3 -B scripts/validation/schemas.py --official` after packaging. This fetches the [Agent Plugins](https://agent-plugins.org/specification) and [Antigravity](https://antigravity.google/docs/build-plugins/) schemas.

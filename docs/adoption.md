# How to measure Ingenify usage

Ingenify works offline after installation. No central service receives an installation ID, project name, file, prompt or automatic usage event. A successful install is observable on that machine. The maintainer can see GitHub activity and any feedback people choose to share.

## What the public counters mean

The [public report](https://github.com/mmoranodevelop/Ingenify/actions/workflows/adoption.yml) runs daily at approximately 07:27 UTC or on manual dispatch. Open a successful run and read **Summary**. The report reads public GitHub figures with a read-only token and requests the public npm total without credentials. It never requests private repository traffic. Nothing is committed by the workflow.

| Signal | Interpretation | Limit |
|---|---|---|
| Stars and forks | Interest in the repository | Anyone can star without installing. |
| GitHub installer archive | Requests for `ingenify.tgz` | Downloaded by the CLI and release checks. npm registry downloads have a separate counter. |
| [skills.sh](https://skills.sh/mmoranodevelop/Ingenify) | Setup guide acquisitions where CLI telemetry is enabled | The user may stop before setup. [Telemetry can be disabled](https://skills.sh/docs/cli). |
| [npm downloads](https://api.npmjs.org/downloads/point/last-week/ingenify) | Requests across all versions over the [last seven available days](https://github.com/npm/registry/blob/main/docs/download-counts.md) | The dates roll forward. Never sum overlapping reports. Missing or invalid data appears as unavailable. Caches, automation and repeat requests affect the count. |
| ZIP downloads by release and filename | [GitHub release asset requests](https://docs.github.com/en/rest/releases/assets) | Verification bots, retries, updates and both OpenAI filenames count. A source clone, GitHub's automatic source ZIP or manual copy can bypass these assets. |
| 👍 on a release | Voluntary installation signal | A reaction can also mean approval. |
| 🚀 on a release | Voluntary first-task signal | A task can be a chat review or a local run. |
| ❤️ on a release | Voluntary repeat-use signal | No information on frequency or retention. |

If you used the GitHub checkout, use the [latest release](https://github.com/mmoranodevelop/Ingenify/releases/latest) as the feedback thread. If you used a tagged build, use that specific release. [Reactions](https://docs.github.com/en/rest/reactions/reactions#list-reactions-for-a-release) are public and associated with your GitHub account. Click a selected reaction again to remove it. Historical totals may remain in earlier reports. No need to open an issue or supply project data. The installer and skills never react for you.

Treat each signal separately. A person can select several emojis and react to multiple releases. People may also react for unrelated reasons. There is no reliable conversion rate, unique-install count or daily active-user count from these signals.

## Maintainer report with private traffic

In a trusted checkout, use Python 3.12+ and an authenticated GitHub CLI with access to this repository's traffic. Run the following from the repository root.

```sh
python3 scripts/adoption.py
```

Open `build/adoption/report.md`. A daily UTC snapshot in `build/adoption/YYYY-MM-DD.json` includes the public totals and daily GitHub traffic. Both stay in the Git-ignored build directory. Repeating the command on one date refreshes that snapshot. To print just public counters without local writes use `python3 scripts/adoption.py --public`.

[GitHub traffic](https://docs.github.com/en/rest/metrics/traffic) covers the most recent 14 days. The report marks inaccessible traffic as unavailable. Refresh at least weekly to keep a local history, and back it up privately. For overlapping snapshots use the most recent observation per UTC date. Avoid adding rolling totals or daily unique counts. Compare cumulative counters by taking the difference for the same release and file. A decrease can reflect removal of an asset or reaction. A checkout can come from development, automated tests or curiosity.

## Local verification for a user or team

From the checkout, run `python3 scripts/install.py status` with the original location flags. It verifies the installed files. Restart the client and confirm it lists the expected Ingenify skills. To see the saved run counts for a project you control, run this command.

```sh
python3 scripts/usage.py --project /path/to/project
```

This command reads the current run and archives for that project. It checks record structure and project ownership and prints counts by saved status. It never starts or resumes work, revalidates the code, scans other projects, contacts GitHub or sends the result to the maintainer. A restored run counts once. Read-only conversations, abandoned legacy backups and deleted records are outside the count. Projects copied between devices may contain the same history.

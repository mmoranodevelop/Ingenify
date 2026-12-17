# Privacy and project data

Ingenify is a set of instructions and local tools. It has no hosted Ingenify database, account system or built-in telemetry. Your AI host processes conversations and any context or files you provide under its own settings and retention policies.

The optional local runtime stores decisions, evidence, file digests, command arguments, release records and a dashboard in the selected project's `.ingenify/` folder. These records remain there until you remove them. A paused or archived run still has records. Keep them out of source control, shared logs and public support requests. Never put secrets in command arguments or reports.

Project commands, web research, connected tools, delegated sessions, repository operations and deployments can send information to other services. Review their scope and permissions before use. Share only the inputs needed for the task.

To remove local records, stop active work, reconcile any pending release and retain any evidence you need. Remove the selected project's `.ingenify/` folder only when you no longer need resume, recovery or audit information. Uninstalling the plugin leaves project records in place. Copies in backups, host history or other services follow their respective controls.

For questions, contact the maintainer through the [project](https://github.com/mmoranodevelop/Ingenify) without posting personal information, tokens or private records.

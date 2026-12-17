# Release adapters

Use commands from the customer repository, or write and review a small project-specific wrapper for each operation. Use release detect then release init --adapter NAME to draft .ingenify/infrastructure.json when missing. Complete every field using the example profile. Record the runtime, pipeline, build, tests, monitoring and recovery plan. Confirm any inferred defaults. The draft is deliberately incomplete. Commands are arrays of arguments. Never embed a secret value or a shell pipeline. Read credentials from the customer's existing environment. Supply an immutable artifact file or a file containing an image digest. The runner sets INGENIFY_TARGET, INGENIFY_ARTIFACT and INGENIFY_VERSION.

| Adapter | Prepare and preview | Apply and recover |
|---|---|---|
| existing-pipeline | Resolve the exact protected ref, successful build, runner and approvals. Use the provider's plan or dry run. | Trigger the reviewed pipeline with the pinned artifact and wait for its terminal status. Restore the prior successful artifact through the same pipeline. |
| container | Validate the Compose model or image manifest, digest, registry and volumes. Test on a disposable port. | Promote the pinned image by digest. Restore the prior digest with its compatible config. |
| linux-service | Verify user, unit, disk space and staged binary. Stage in a versioned directory. | Switch the release link, restart the one unit, and verify its health. Switch back to the retained release to recover. |
| managed-platform | Confirm account and project. Check a provider preview against the release id. | Promote the exact preview. Recover by reassigning the previous deployment. |
| kubernetes | Inspect context and namespace. Review rendered manifests and server-side dry run. | Apply the reviewed manifests or pinned chart and wait for rollout. Restore the last compatible revision. |
| static | Build a versioned directory and test routing and asset links locally. | Atomically promote its origin pointer. Restore the old directory and invalidate relevant caches. |
| custom | Confirm environment boundary, reviewed scripts and preflight with the operator. | Wait for terminal completion, use documented checks and authorized recovery. |

For a persistent store, review the restoration rehearsal and migration compatibility. When migrations is true add backup and migration_status commands. Apply owns the approved migration. Rollback must account for incompatible writes and never silently reverse data. Use a staged cutover when needed. If a probe is unreachable, keep deployed_unverified. No automatic retries of production operations.

Always specify environment as staging or production. The environment is part of the approval id. A pilot_only decision permits only a reviewed local target named local-staging with hosting local and environment staging.

# Local workflow reference

## Find a procedure

The [catalog](../skills/ingenify/references/catalog.json) gives each direct skill a group, search terms and a starter prompt. A `needs` entry documents why a step stays inside its workflow. Use `node cli/ingenify.mjs skills` to search without changing a project. A standalone diff review can identify defects. Only the independent review step can clear a candidate.

## Choose a route

The [router](../skills/ingenify/SKILL.md) selects the user's purpose before looking at unfinished work. The CLI accepts explicit routes. It never infers consent from the text of a goal.

| Flow | Route | First checks |
|---|---|---|
| new-project | explore | At least 20 distinct options, customer, market, competition and experiment |
| new-project | evaluate | Existing idea, closest alternatives, evidence and experiment |
| new-project | execute | Chosen product with evidence or founder acceptance of the open risks |
| change | bug | Demonstrate a failure, isolate the cause, preserve a failing check |
| change | feature | Define behavior and exercise a failing acceptance check |
| change | refactor | Establish behavior and compare equivalence |
| change | performance | Run a fixed workload on two different revisions, compare outputs and repeated timings |
| change | migration | Establish compatibility, cutover and recovery criteria |
| change | release | Map the existing application to acceptance checks without inventing features or a failing bug |

Investigations, explanations, reviews and catch-up stay in chat or use read-only inspection. The host can refine a goal, compare solutions or hand off a summary without a local run.

The [flow definitions](../skills/ingenify/references/flows.json) are canonical. Discovery can stop at experiment. For a build the next steps address strategy, economics, pricing, MVP scope, activation, optional UI and architecture. Read the [founder brief](../templates/product/brief.md) and [technical decision](../templates/architecture/decision.md). Technology cards give examples for individual layers. Preserve an existing stack unless a migration is requested.

Both flows require a plan, implementation, CI preparation, executed tests, independent review and security assessment for the default code milestone. A PR requires `--pr` and an appropriate stop point. Add `--until deploy` to include an approved deployment, `--until launch` to add launch measurement or `--until improve` to record a lesson. A shorter milestone can be extended with `run resume --until STEP`. A completed experiment without a decision to proceed reopens before construction.

For an explicitly requested private technical pilot use `decision: pilot`, `demand_status: pilot_only` and a nonempty `basis` at experiment, or at idea for the execute route. The permitted profile is `environment: staging`, `hosting: local`, `target: local-staging`. Inspect the actual commands and connectivity. Extending the run to launch or improve reopens the demand decision. Test counts and demand are shown separately in the dashboard.

## Scope agreement

The [clarification skill](../skills/clarify-request/SKILL.md) pauses on any of complexity, ambiguity or high impact. Direct invocation always returns a proposal for confirmation. A request to restate or translate ends in chat. For an approved execution, supply the accepted goal, `--scope-reason complex` (or `ambiguous`, `high-impact`, `explicit`), `--until STEP` and `--approved-through STEP` on start. To change the stop on a scoped run, obtain a new decision before using `run resume --until STEP --approved-through STEP`. Flags record the decision. Intent classification and the actual human reply belong to the host. Existing low-impact CLI usage remains compatible.

## Run lifecycle

Set `IG` to the absolute path of `scripts/ingenify.py` in the source checkout or `skills/ingenify/scripts/ingenify.py` in an installed bundle. Invoke `python3 "$IG"` followed by the command below. Put `--project PATH` and optional optimistic concurrency guard `--expect SEQUENCE` before the command.

| Command | Purpose |
|---|---|
| `writing-check OLD NEW` | Compare counts of changed code, placeholders, flags, links and quantities in two project files. Check the actual meaning and source material separately. |
| `doctor`, `release detect` | Read-only capability and infrastructure hints. A binary on PATH does not grant authorization. |
| `release init --adapter NAME` | Draft an incomplete customer profile from local hints without replacing an existing profile. |
| `run start FLOW ROUTE "goal" [--until STEP] [--pr]` | Create an isolated run, capability snapshot and project id. |
| `run status` | Recompute stale inputs and print the next step without writing. |
| `validate` | Check state integrity and flag stale, failed, running or blocked steps. Pending steps may remain. |
| `run pause`, `run resume`, `run block "reason"` | Suspend, resume or explain a blockage. Resolve the cause and resubmit the step. |
| `run invalidate STEP` | Reopen this step and its dependents. Existing proof files remain. |
| `run cancel` | Mark the current run cancelled. It cannot be resumed. |
| `run archive`, `run restore ID` | Move a nonactive cursor into its run directory or restore it in a free slot. |
| `run migrate` | Preserve a byte-for-byte legacy cursor and create a paused replacement. Verify the inferred route before resuming. |
| `waves FILE [--limit N] [--budget N] [--retry]` | Compute batches by ownership, shared resources and dependencies, defaulting to serial. Retry after fixing the reported blocker. |
| `evidence STEP FILE [--expected-exit N] [-- COMMAND ...]` | Validate a structured report and execute required checks. |
| `dashboard` | Generate the current private HTML snapshot at `.ingenify/dashboard.html` and retain the latest snapshot per run at `.ingenify/runs/RUN_ID/dashboard.html`. |

A sequence number belongs to one run. Recheck the project id, goal and run id before a handoff. Transfer the private state securely along with the same project files and history. Use one writer. Never copy secrets between hosts.

## Evidence and controls

Set `required_cases` in the CI report when several independent checks must all pass. The test runner returns a `cases` object mapping each required name to `passed` alongside the aggregate counters. The runtime rejects absent, skipped and undercounted required results. It shows the matching cases on the dashboard. UI tests on change routes also require explicit visual verification. Record the difference between a live CLI invocation, a replay of signed evidence, an isolated client and a physical device.

Optionally bind required cases to distinct project-relative files in `case_artifacts`. The runner must verify their contents and emit matching SHA-256 digests in `artifacts`. A changed receipt, export or screenshot invalidates its test evidence on revalidation. The dashboard identifies cases with verified files.

For source-dependent evidence, `case_sources` maps a subset of those receipt cases to exact paths already in CI `inputs`. Each JSON receipt must contain `source_sha256` for the bytes at creation. The runtime checks the frozen and current digest, verifies the receipt itself and marks successful matches as **Source verified**. A change to that input invalidates CI. See the [operator guide](../skills/ingenify/references/operations.md) for a worked example. Content equality alone cannot establish authorship.

For multiple source files the case maps to an ordered array, for example `"case_sources":{"native-edit":["data/parents.csv","data/children.json"]}`. Declare at least two distinct files in the array and list each in CI inputs. The JSON receipt carries `source_sha256` as an array of lowercase digests in that exact order. Missing, reversed, duplicated or additional digests fail when they differ from the frozen source sequence. Include the join descriptor in inputs separately. The runner must verify the relationship, the operation ID and continuity with the prior revision. Single-file bindings still use a path and a digest string.

For an ordered history, optional `operation_traces` binds JSON receipts to action lists and optional predecessor cases. The runtime verifies operation uniqueness, application continuity, state digests and version increments at test time and on resume. The dashboard lists each sequence and version range. Use independent checks for state content and host provenance. See the [operator guide](../skills/ingenify/references/operations.md#operation-traces).

Use `reshape` for a schema transition that advances an existing revision. A record-only trace may specify a positive integer `target_count`. Each operation in that trace must contain the same ordered list of distinct nonempty string IDs in `targets`. The dashboard displays only the count. The project runner still has to prove atomicity, payload integrity and permission checks.

The interface step requires nonempty structure.md, mockup.html and tokens.css from the same directory, a project-specific direction, two justified decisions and observations for five states. Set `needs_ui` on the outcome or the change baseline or bug reproduction. Every UI test must declare [visual frames](../skills/interface-design/references/measurement.md) in CI. The runner must report viewport dimensions, landmark rectangles, overflow, keyboard and reduced motion checks. The runtime rejects unchanged captures and checks fresh PNG dimensions and chunk integrity at DPR 1 and reports the largest geometric deviation. Inspect typography, compositing, motion and content separately. See the [design research](../skills/interface-design/references/sources.md).

For exact report fields, command output and examples follow the [operator guide](../skills/ingenify/references/operations.md). The [schemas](../schemas) describe core data. Only the lead changes state. The dashboard and memory are summaries. Read the underlying proof before reusing a decision.

Checks that fail, report zero executions, omit a task, use stale inputs or miss a required reproduction cannot complete verification. The runner records argv, exit and selected results. It suppresses raw process logs. Investigate failures in a trusted environment. Use a reviewer separate from the implementer. If unavailable, wait for a human review. Review unresolved risks with the customer and use the applicable [OWASP ASVS](https://asvs.owasp.org/) controls.

## Delivery

Start with the [adapter guide](../templates/deployment/adapters.md) and [profile](../templates/deployment/infrastructure.json). The customer provides the environment, command wrappers and credential names. Infer hosting separately from packaging. A release uses the same local cursor and stops at deploy while an action is pending.

1. Complete local checks. Check the actual provider CI status and approvals. Verify a new revision again after a merge.
2. Run `release validate` and `release prepare`. Review the target, version, digest, commands, migrations, monitoring and recovery plan.
3. Use `release preview --confirm ID` only for a trusted non-production check. A successful preview marks the plan ready.
4. Obtain explicit approval for that exact candidate. Only then run `release apply --confirm ID`. The runner records the attempt before executing customer commands. Migrations require backup and a migration status check.
5. Run `release verify --confirm ID`. Health, exact version, essential behavior and applicable migration checks must pass. Staging returns `staging_verified`. Only a production profile can return `live_verified`. Profiles must specify environment explicitly. An unreachable health probe leaves `deployed_unverified`.
6. On failure check the real environment. For an eligible failed or unverified deployment, obtain separate approval for `release rollback --confirm ID`. Check recovery independently. An interrupted or ambiguous operation requires reconciliation. Never retry by guessing.
7. Preserve the receipt in `.ingenify/releases/` alongside evidence and the profile. Validation reopens a deployment when these records disagree with the active run. Treat this as a consistency check. Confirm actual uptime separately.

The launch report defines the first action, eligible cohort, measurement window, feedback channel and next decision. Get explicit permission before outreach or publication.

Use the read-only `metrics FILE` command with a project-relative JSON file of aggregate counts. For example, a fictional mature cohort could contain `{"source":"Demo","window":"7 days","eligible":10,"activated":4,"retained":2,"retention_window":"week 4"}`. Activation is 4/10. Retention among activated shops is 2/4. Omit retained when follow-up is unavailable. A missing result or empty denominator stays unknown. Set the launch report's cohort field to the same path and include it in inputs to show the computed rates on the dashboard.

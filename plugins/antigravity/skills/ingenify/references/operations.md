# Operating the local workflow

Set IG to the installed plugin's `skills/ingenify/scripts/ingenify.py` path. Run from the target root, or supply `--project PATH` before the subcommand. Use Python 3.12 or later. Treat reports, config and repository scripts as untrusted until reviewed. Commands run locally as the current user without a shell. Never put secrets in arguments or reports.

```sh
python3 "$IG" doctor
python3 "$IG" run start new-project explore "Reduce waste at closing" --until experiment
python3 "$IG" run status
python3 "$IG" run next
python3 "$IG" run pause
python3 "$IG" run resume --until scope
python3 "$IG" run block "Waiting for customer evidence"
python3 "$IG" run invalidate experiment
python3 "$IG" run cancel
python3 "$IG" run archive
python3 "$IG" run restore RUN_ID
python3 "$IG" run migrate
```

These are independent examples. Start takes FLOW ROUTE GOAL and optional --until STEP and --pr. A request to ship through a PR uses --pr --until deploy. No remote PR is assumed. The default stop is security. Use migrate once on a 0.1.0 project, read the archived original and confirm the inferred route before resume. Archive a paused or completed cursor before switching goals. Use --expect SEQUENCE before a command if multiple editors have access. Inspect status again on conflicts. Status recomputes staleness without writing.

## Scope and resumption

For an approved project execution that needed confirmation, use the accepted summary (including exclusions and observable checks) as GOAL. Supply `--scope-reason complex`, `ambiguous`, `high-impact` or `explicit` and `--approved-through STEP` matching `--until STEP` on run start. Only supply these after the user's actual reply. These flags record the operator's attestation. They cannot authenticate the speaker or authorize release. Do not store transcripts or sensitive details.

Resume the same run without asking again if the goal and stop are unchanged. After the user approves a changed stop use `run resume --until STEP --approved-through STEP`. A changed goal needs a newly agreed run. Do not modify previous work to force a match. Clear low-impact starts and older unscoped runs keep their original syntax. For a clarification, plan or chat-only request, use no runtime commands.

## Editorial comparison

`python3 "$IG" writing-check before.md after.md` reads two UTF-8 files within the project. It returns counts of additions and removals for code blocks, inline literals, links, placeholders, flags and common numeric quantities. Inspect `review_required` in the output. A zero exit means comparison completed. Confirm wording, negations, links and sources separately.

## Evidence

Use `run next` to read the next assignment without changing state. It rechecks evidence, provides the installed procedure and role paths, the revision, sequence and report destination, and withholds assignments when the run is paused, cancelled, complete or needs intervention. A stale step needs new evidence. Role instructions in a client without native agents are local guidance. For an independent check use a different authorized reviewer. Only the lead can submit a report, for example `python3 "$IG" --expect 1 evidence idea .ingenify/runs/RUN_ID/reports/idea.json`.

Use the next step from status. Read its procedure and produce a distinct UTF-8 JSON object at .ingenify/runs/RUN_ID/reports/STEP.json. Always include a nonempty summary plus the fields named below. Use strings, lists or objects for narrative fields. Include inputs as project-relative file paths for all artifacts that must remain unchanged. Never reuse a previous run's report. For a corrected decision invalidate that step and regenerate dependent proofs. Do not edit old proof snapshots.

| Step | Additional fields |
|---|---|
| idea | recommendation, buyer, problem, evidence (observed, documented, assumed or unknown), decision, why. In explore include 20 distinct options. In execute include demand_status and basis. |
| market, customer, competitors | Respectively segment/demand/unknowns, behavior/interview_plan, direct/indirect/differentiation |
| experiment | hypothesis, method, metric, threshold, duration, decision. Before building, demand_status supported or risk_accepted, and basis |
| strategy, economics, price | Respectively customer/value/channel, revenue/costs/scenarios, payer/unit/hypothesis |
| scope, outcome | included/excluded/backlog/acceptance, then user/task/metric/activation/needs_ui (boolean) |
| interface | journey, accessibility, direction, decisions (two or more distinct design choices), states (observations keyed by ideal, empty, loading, error and overflow), audit_passed true and nonempty structure.md, tokens.css and mockup.html together in inputs |
| architecture | profiles, contracts, persistence, tradeoffs, decision, why, optional shape and valid_while |
| repro, red, cause | observed and expected for both failing checks. location and mechanism for cause |
| baseline | contract, acceptance and route-specific fields from change-design. For migration supply transition with source, destination and cutover |
| plan, implement | version 1 and tasks per skills/ingenify/schemas/board.json in the plugin. Preserve the plan file unchanged |
| ci | pipeline, build, tests, inputs containing the workflow or local verification script. For all UI work declare surface ui and bind visual_frames per `skills/ingenify/references/procedures/interface-design/references/measurement.md` |
| test | behaviors keyed by task id, surface, visual_checked for UI, comparison and target_met for measured changes. List differing reproduction commands in rerun as an array of argv arrays. After review pass --rerun repro and/or --rerun red before the command delimiter |
| review | independent true, reviewer, findings, blocking count |
| security | controls, risks, critical and blocking counts |
| pr | url and command printing JSON with url, headRefOid, state and isDraft |
| deploy | Only release verify can advance this step |
| launch | onboarding, channel, event, denominator, window, feedback, next_decision. Optional cohort file path in inputs |
| improve | lesson, action, decision, why |

```sh
python3 "$IG" evidence idea "$REPORTS/idea.json"
python3 "$IG" evidence red "$REPORTS/red.json" --expected-exit 1 -- npm test
python3 "$IG" waves "$REPORTS/plan.json" --limit 2
python3 "$IG" evidence test "$REPORTS/test.json" -- python3 verify.py
python3 "$IG" evidence pr "$REPORTS/pr.json" -- gh pr view --json url,headRefOid,state,isDraft
python3 "$IG" validate
python3 "$IG" dashboard
```

Supply a reviewed command after -- for repro, red, test, pr and non-feature baseline only. Capture and diagnose failures before retry. A nonzero repro or red exit counts only when the observed error is the intended symptom. If a scope finishes at experiment without evidence, invalidate experiment and submit an updated decision before proceeding. Validate checks state integrity, not completion. Check run status for the actual finish line.

## Command results

For a journey across hosts or devices declare `"required_cases":["native-create","viewer-read","revoke"]` in the CI report before testing. The runner must emit `{"executed":3,"failed":0,"cases":{"native-create":"passed","viewer-read":"passed","revoke":"passed"}}` for that example. The report alone cannot pass a case. UI results require visual_checked and measured visual_frames for both the CI target and test output even on change routes. A boolean alone fails. Declare needs_ui true in change baselines or bug reproduction reports for screens. Recapture all PNGs in the command. Keep per-frame keyboard and reduced-motion checks, PNGs, viewport geometry and digests for the tested revision. Reopen CI to add missing targets.

To bind the native result to a file, also declare `"case_artifacts":{"native-create":".ingenify/receipts/creation.json"}` in CI. Use distinct project-relative paths for any subset of required cases. After checking their contents, add `artifacts` to the runner's final JSON with the same keys and lowercase SHA-256 hex digests of the exact bytes. Missing, empty or mismatched files fail verification. Later file changes reopen the test. Digest checks establish continuity. The runner must still check the host, request, result and expected behavior. Never include credentials in a receipt.

When a receipt depends on one input file, optionally set `"case_sources":{"native-create":"data/trial.csv"}` in CI. List `data/trial.csv` in inputs with the same spelling. Its required case_artifacts entry must be a JSON receipt with a top-level `source_sha256` string containing the lowercase SHA-256 of the original file bytes. A visual frame cannot double as a receipt. The runtime compares the embedded digest with the input frozen at CI and the current file, then records the digest under sources in the test check. Modifying the input reopens CI. Modifying the receipt reopens its test. Keep trust anchors and private data outside distributed packages. Verify signatures and field-level projection in the project runner.

For multiple source files the case maps to an ordered array, for example `"case_sources":{"native-edit":["data/parents.csv","data/children.json"]}`. Declare at least two distinct files in the array and list each in CI inputs. The JSON receipt carries `source_sha256` as an array of lowercase digests in that exact order. Missing, reversed, duplicated or additional digests fail when they differ from the frozen source sequence. Include the join descriptor in inputs separately. The runner must verify the relationship, the operation ID and continuity with the prior revision. Single-file bindings still use a path and a digest string.

A test command must return zero and print a JSON object as the last line of stdout. Use real runner totals. For example, {"executed":12,"failed":0} means twelve tests actually ran with no failures. Exclude skipped tests from executed. Treat a skipped required acceptance case as a blocker. A shell success or a build alone cannot pass. Adapt the supplied skills/ingenify/templates/ci/verify.py for the customer's runner. The runtime keeps selected fields and suppresses raw logs. Preserve diagnostic evidence privately where required.

For performance, baseline sets metric, target, direction (lower or higher) and a numeric threshold for the median. Run the exact same command for baseline and test. Both commands must emit workload and result fingerprints and at least three finite nonnegative samples. The candidate must use a different source revision, improve the median and meet the threshold. A candidate result could be {"executed":4,"failed":0,"workload":"fixture-v2-warm-1000","result":"rows-v2","samples":[41,40,43,42]}. Use fingerprints computed from the actual workload and observable results. Specify units, warmup and noise separately.

Use waves --budget N when the operator sets a cost ceiling. Put cost estimates on each task in one declared integer unit, such as minutes or cents. Recalculate the remaining budget after each wave. A board that exceeds it needs replanning.

## Controlled pilot

For an explicitly requested private pilot with untested demand use decision pilot, demand_status pilot_only and a basis quoting the authorized scope at experiment (or idea for execute). Stop at deploy at the latest. This permits only environment staging, hosting local and target local-staging. No public release or launch. Check all commands independently of the profile labels. A change to commercial scope must reopen the demand decision.

## Release

Follow `skills/ingenify/templates/deployment/adapters.md`. Run release detect and, when there is no profile, release init --adapter NAME. Complete the draft .ingenify/infrastructure.json with reviewed commands, dependency and monitoring details using the provided example. Inspect every command and script including preview, diagnostics and the recovery path. Verify the customer pipeline has succeeded. Use release detect, release validate and release prepare. Inspect the complete plan. Run release preview --confirm ID using the returned id. Obtain explicit human approval for the specific deployment before release apply --confirm ID. Declare environment as staging or production. Only release verify --confirm ID may establish staging_verified or, for production, live_verified. The version check must print the exact expected build id. For a failure, reconcile actual remote state and offer release rollback --confirm ID with separate approval. Never replay a production action on session resume. If the deployed revision, target or artifact has changed, prepare a new candidate after verification. An interrupted or failed recovery requires manual reconciliation.

## Operation traces

Use `operation_traces` in the CI report when final state alone cannot establish intermediate actions. Each key must also be a required case with its own JSON artifact. A screenshot cannot double as a trace. The following fragment links a new application to a later session.

```json
{
  "operation_traces": {
    "layout": {"actions": ["design"]},
    "trial": {"after": "layout", "actions": ["create", "read", "update", "read", "delete"]}
  }
}
```

Each receipt contains an ordered, top-level `operations` array. For each entry supply `action`, a unique nonempty `operation_id`, a stable nonempty `app_id`, integer `base` and `version`, and lowercase SHA-256 digests `before` and `after` of the versioned state. Use null for `before` only at creation. A `design` goes from 0 to 1. A `read` preserves both version and digest. A `create`, `update`, `delete` or `restore` advances a positive version by one and changes the digest. A predecessor case must end at the same app, version and digest where its successor begins. Cycles are invalid.

The runner must also compare journal snapshots, projected inputs, arithmetic and returned values with independent expectations. Verify the actual host session and signature against a trusted pin. Record a lost acknowledgement and its read-only recovery separately. Do not retry a committed write to get a cleaner transcript. Keep access credentials, private records and active databases out of these artifacts.

### Schema changes and batches

Use `reshape` for an existing app when the schema changes. The version advances by one. Chain a batch after the schema receipt, for example with the following trace entries.

```json
{
  "structure": {"actions": ["reshape"], "after": "layout"},
  "rows": {"actions": ["create", "read", "update", "read", "delete"], "after": "structure", "target_count": 2}
}
```

Define `layout` in the same trace map. A positive integer `target_count` is optional and applies only to sequences of record operations. Each event then needs a `targets` array of that many distinct nonempty string IDs, in the same slot order across the entire trace. The dashboard shows the number of records without exposing IDs. Check each slot's actual values, links and authorization in the project runner. Exercise rollback of the full batch if any member fails validation.

# Data and collaboration checks

Use the sections that match the product. Read the report fields in `skills/ingenify/references/operations.md`. Run failure scenarios only in a disposable, authorized environment.

## Design the data contract

For many-to-many data, document both foreign keys, uniqueness of the pair and whether quantity applies per edge or per source record. Specify the aggregation grain before joining. Define the schema migration, defaults for existing rows and the order, units and rounding of derived values. State exactly which identities may edit rows, change the schema, restore history or delegate access.

For versioned records define each transition, its precondition and observable postcondition. Distinguish application identity, operation identity, base version and committed version. A read preserves the current head. Plan how to reconcile an interrupted host with the journal before authorizing a retry. Specify the precision, units, rounding point, null behavior and domain of each expression. Define offline retention, expiry, queue order and the user's choices on conflict.

For linked tables specify the parent key, child foreign key, cardinality, duplicate handling, null policy and delete rule. Define the measure's precision, grouping key and filter domain. Keep design revisions separate from record versions. Specify atomicity, conflict granularity, retry identity, reconnect behavior and the authoritative store.

For schema-driven features specify the input grammar, size limits, null semantics, type inference, projection boundary and allowed component types. Separate source selection, schema inspection, plan validation and rendering. Map each control to its field type and each metric to an aggregation domain. Define a held-out dataset with unrelated column names and a different interaction. State which decisions the request fixes and which the host may make.

## Freeze the cases before integration

Use reshape for a committed structural change. In each fixed batch trace, predeclare target_count and a stable slot order. Bind junction tables alongside the other inputs. Record separate cases for an invalid member rolling back the whole transaction, data preservation across migration, live delivery, stale forms, authorization denial and revocation.

For stateful host workflows declare operation_traces on JSON receipt cases. Freeze the exact action order and link the first operation to its predecessor case with after. Require a consistent app ID, unique operation IDs, contiguous versions and matching state digests. Plan independent checks of intermediate values, the final record set, recovery after an interrupted acknowledgement and cross-client convergence. Keep the interrupted result separate from the recovery receipt.

When a native operation uses multiple files, freeze an ordered path array per case_sources entry. Keep parent before child throughout the trial. Include the relationship descriptor and each revision's prompt, connector build, field projection and plan as CI inputs. Predeclare two independent client identities, a stale draft, a lost acknowledgement and selective revocation.

For input-dependent host trials declare case_sources keyed by the native receipt case. Use the exact project-relative source path from inputs. Require a JSON receipt with a top-level source_sha256 computed from the original bytes at creation. Keep the connector, original request, field selection and accepted plan as local inputs. Store the generated page and screenshots under separate cases. Never retrofit a digest into a receipt to make an old trial pass.

For shared apps declare separate cases for an editor's write scope, data projection, invite redemption, replay denial and revocation without affecting a second reader.

For multi-host or cross-device delivery, set required_cases to a list of distinct case names in the CI report. Separate native host creation, isolated viewer access and revocation. Include a physical device only when requested and available. A connector simulation cannot certify a native client. Check the effective tool list after installation, especially when two manifest formats coexist.

For host receipts, screenshots or exports, declare case_artifacts in advance. Map each applicable required case to a distinct project-relative file. Keep credentials and transcripts out of evidence. Preserve the tested connector and input fixtures as CI inputs. For natural-language trials give each host the user's goals and constraints, let it choose the tool arguments and compare its output with an independent reading of the source.

## Verify independent observations

For editable collections, inject an invalid final member and check that all original rows, edges and the version remain unchanged. Independently compute each stage from projected source values. Check stable IDs across a batch even after deletion. Observe a second client receiving a committed change without reload, then interrupt the transport and reconcile missed versions. Exercise a schema change during editing and verify that stale input survives without overwriting newer values.

A create followed by delete can leave the initial row set unchanged. Check every transition in the declared operation_traces against the actual journal and re-evaluate formulas from original values using independent arithmetic. Assert both reads, including the record identity and relationships. Simulate disconnection, queue multiple writes, reload, reconnect, lose a response and reuse the operation ID. For a service-worker-controlled page, verify isolation during reload at the transport boundary. Check the server revision from a second connected client before restoring connectivity. Exercise a concurrent edit on that isolated client. Require explicit conflict resolution and verify both clients converge. Restore an older version as a new head and recheck the original history.

For linked data, independently parse each file, resolve foreign keys and compute group totals in integer minor units. Check both row movement and chart deltas after reparenting. Keep two clients open with independent grants. Verify propagation in each direction without a manual refresh. Race a stale draft against a committed edit. Drop a successful response and retry with the same operation ID, then restart the service and check for duplicate effects. Verify deletion and selective revocation. Distinguish an immutable snapshot, a live replica and an offline queue.

For schema-driven generation, read source bytes with an independent parser. Compare the projected columns and all row values with the export. Test invariance under column renaming and permutation with the equivalent binding. Exercise unknown columns, absent values, duplicate keys, type conflicts and out-of-scope fields. Independently compute aggregates before and after filtering, selection or regrouping. Check keyboard focus, reload and reset. For case_sources try a different file under the same name and reject the stale receipt even if the schema matches. Label locally authored control fixtures separately from native model output.

Read required_cases from the accepted CI report. Include a cases object in the runner's final JSON when present. Record each required case as passed only after observing the expected behavior. Count independent cases once. For a live host verify the returned identifier against the stored result. Reuse receipts with their original date and version for read-only rechecks. A fresh creation needs an authorized session. Distinguish mobile emulation, an isolated OS and physical hardware.

For case_artifacts, inspect the actual receipt, export or screenshot and emit its SHA-256 digest under artifacts keyed by case. Check provenance, source values and user actions separately. For data-driven UI, exercise malformed input, loss of a source, recovery and an independent refresh. Use a disposable instance for fault tests. Keep originals when fixing the renderer and verify the resulting UI again.

Inspect structured tool results as well as visible summaries for data sent to each host. Check that the documented sharing scope matches both. Change underlying data during a refresh and verify active filters, recalculated values and invalidated selections when records disappear and return. Exercise the in-memory fallback when browser storage is restricted.

## Check disclosure and authorization

Distinguish a schema administrator from a record editor and a reader. Check permissions at every commit as well as when opening a live stream. Revalidate expiry and revocation on existing connections. Verify that notifications and presence cannot disclose unrelated workspaces. Reject partial batch authority and out-of-scope targets. Treat grants as bearer credentials, keep invitation files private and retain separate revocation handles.

For chat mutations test the server-side row scope independently of the prompt. Verify that recovery cannot repeat a mutation. Reject executable expressions, foreign keys outside the authorized projection and stale base versions. Inspect HTTP caches, service worker routes and browser storage separately. Keep grant material outside content caches. Check concurrent tabs, expiration during disconnection and selective revocation on reconnect. State how offline copies, pending edits and historical snapshots survive or expire.

For a live collaborative view, scope every grant to an application, permitted operations and expiry. Check permissions again when committing a write. Exercise a reader attempting to mutate, a credential used against another app and revocation during polling. Remove stale content on denial and prevent a delayed response from repopulating it. Do not copy launch links, QR images or active databases into reports. Test read and write authority separately from the chat tool's ability to edit presentation metadata.

For unfamiliar data, authorize a column projection before invoking a model. Treat headers, values and model responses as untrusted input. Review whether schema summaries, distinct counts, request text and filenames can identify people. Validate the plan against a closed component schema with type-compatible bindings. Render text as text. Test hostile literals, expiry, replay and source substitution. Account for all rows retained in downloadable files and browser storage. A matching digest does not authenticate a host or authorize disclosure.

Trace data across file selection, schema projection, structured tool responses, logs, exports and recipient sessions. Verify that an excluded sentinel field is absent from every downstream representation. Exercise object-level authorization, optimistic concurrency and replay rejection independently. Bind each read grant to an immutable version, audience and expiry. Check revocation from the recipient network and record what remains available in copies already downloaded.

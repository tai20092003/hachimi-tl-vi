# Post-aggregation QA corrections (manual only)

The retrospective review plan is for the frozen legacy coverage. A later,
already-aggregated parallel translation can become stale when a verified term
changes. Do not translate or aggregate its shard a second time, overwrite its
worker result, fabricate a claim, or increase progress to count a correction.

Use a committed manifest under
`work/post_aggregate_corrections/manifests/<correction_id>.json` containing an
explicit owner authorization reference, reviewer, immutable original snapshot,
current glossary/src/QA scripts/context Git identities, exact source pin, immutable
aggregate marker and source-batch blob identities for each affected task, and
complete semantic revision decisions. Each revision pins source UID, index,
kind, source/JSON path, original source text/fingerprint, existing target
SHA-256, replacement SHA-256, old current structural/native/semantic QA flags, and a specific reason.

Validate in an isolated serial maintenance checkout with
`python scripts/correct_post_aggregate.py --manifest <repo-relative-path> --expected-sha256 <digest>`.
This is read-only by default. The digest uses canonical LF JSON file bytes,
without changing escaped/runtime newline tokens. Apply only during an
authorized serial integration, with the exact existing active finalizing
maintenance claim and explicit `--apply --claim-id <id>`. All affected rows must
validate before any target is changed. Commit the manifest first; target,
policy, source, legacy and retrospective state must be clean. Repeat review if
policy or current targets change, or a previous guard finding is no longer
present.

Reject legacy overlap, unknown/unaggregated tasks, missing or changed prior
aggregate markers, overlapping retrospective review items, active task claims,
duplicate paths/UIDs, source mismatches, stale policy/baselines, or invalid
current structural/terminology/semantic QA. Only the existing localized target
documents and a new exact receipt under
`work/post_aggregate_corrections/applied/<correction_id>.json` change.
Overlap is checked from committed Git paths, so a sparse or hidden tracked claim,
legacy marker, aggregate marker, or reviewed index cannot appear absent.
The receipt records zero coverage delta. No aggregate/completion/claim data,
origin artifacts, workflow settings or releases are changed. Never schedule
or enable this command automatically. Final serial publication still requires
the production validate/index and review/sync checks, tests, immutable
readback, and ordinary no-force Git publication by the current maintenance
owner.

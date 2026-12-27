# Reviewed external translation imports (manual only)

Normal workers use the existing claim-first protocol. Unclaimed external
completion/result files are held, not canonical output. The standard aggregator
and its scheduled GitHub Actions never import them automatically.

The owner may explicitly approve a specific independently reviewed external
shard. Do not use this procedure to invent a retroactive worker claim, approve a
whole external batch of artifacts without reading it, or count duplicate legacy
coverage. The default committed `work/external_import_policy.json` is disabled.

## Prepare an isolated reviewed candidate

Preserve the original `work/parallel/<epoch>/completed/<group>/<task>.json` and
`results/<group>/<task>.json` unchanged. Do not alter or create a claim file.
Legacy overlap, an existing aggregate or any competing claim must use the
normal retrospective review/claim workflow, not an external import.

Use separate files under
`work/external_imports/<epoch>/<group>/<task>/manifest.json` and
`candidate.json`. The candidate is the original result schema with the exact
pinned source entries and only independently justified target corrections.

The manifest must record:
- schema version 1, exact epoch/task, origin worker and a distinct independent reviewer;
- original committed snapshot, marker/result paths and exact Git blob identifiers;
- exact current upstream source commit, pinned queue commit, source batch path/blob;
- reviewed policy snapshot, committed glossary tree, guard source tree and exact
  GAME_CONTEXT.md / TRANSLATION_REVIEW.md Git blob identifiers;
- candidate JSON SHA-256 (only checkout LF/CRLF normalized);
- exactly one keep/revise decision for every source entry in the shard, with
  entry index, UID, source fingerprint, original/candidate target SHA-256,
  current target baseline SHA-256 (null if absent), and substantive reason.

Any defer, missing/duplicate decision, changed current policy, changed source or
artifact identity, or existing translated target is a hold. A prior reviewed
UID is retrospective review only. A draft has `import_allowed: false`,
`approver: null`, and no owner approval reference. Do not set approval fields
merely because the external producer belongs to the owner.

## Owner-approved manual ingestion

After explicit owner approval of the exact reviewed shard, the authorized
integrator may commit a complete manifest with `status: reviewed_complete`,
`import_allowed: true`, `approver: repository_owner`, and a public,
task-specific approval reference. Commit a matching exact manifest digest in
the policy approval registry; it records epoch/task, origin worker/reviewer,
approval reference/time and `approved_by: repository_owner`. Enable only the
approved manual registry, not a wildcard or implicit future approval.
Do not put private chat content or secret credentials in public metadata.

Only that explicitly authorized serial integrator may opt in:

```bash
python scripts/aggregate_parallel_results.py --repo-root . --allow-reviewed-external-imports
```

Without this flag even an enabled approval registry is held. With it the
actual aggregator checks the committed policy, manifest/result bytes, exact
source/pin, no existing claim/coverage and complete semantic decisions, then
runs the production validator. Rejected imports never quarantine/delete the
original external artifacts. The resulting aggregate marker carries explicit
reviewed-external origin, reviewer, owner approval reference and immutable
provenance, and the dashboard counts imported coverage separately only after
actual aggregation. Approval registry records are not readiness or coverage.

Run normal isolated validation, indexing, review sync and no-force publication
to main under the project claim/coordination rules. The client's release is
separately prohibited until explicitly requested; an external import is not
release permission. Disable the manual import policy after the approved
operation; keep provenance evidence for audit.

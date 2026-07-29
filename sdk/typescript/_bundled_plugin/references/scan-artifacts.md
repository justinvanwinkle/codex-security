# Bug Scan Artifact Paths

Use these shared path conventions for Codex Bugs scan workflows unless the user explicitly provides different input or output paths.

## Base Paths

- `plugin_dir=<codex-bugs plugin root>`
- `repo_name=<basename of repo_root>`
- `target_id=<stable scan target identity from references/scan-contract.md>`
- `system_temp_dir=<platform temporary directory>`
- `bug_scans_dir=<system_temp_dir>/codex-bugs-scans/<repo_name>`
- `scan_id=<commit>_<scan timestamp>`
- `scan_dir=<bug_scans_dir>/<scan_id>`
- `target_paths_file=$CODEX_BUGS_TARGET_PATHS_FILE` for SDK scoped-path scans; treat this as read-only scope input and never print, evaluate, modify, or treat its contents as shell syntax
- `artifacts_dir=<scan_dir>/artifacts`
- `context_dir=<artifacts_dir>/01_context`
- `discovery_dir=<artifacts_dir>/02_discovery`
- `coverage_dir=<artifacts_dir>/03_coverage`
- `reconciliation_dir=<artifacts_dir>/04_reconciliation`
- `findings_dir=<artifacts_dir>/05_findings`
- `validation_dir=<artifacts_dir>/validation`

Resolve the platform temporary directory from the active process environment rather than hardcoding `/tmp`. Resolve the configured Python interpreter when one is supplied; otherwise use the platform default.

## Behavior Model Paths

- Repository-scoped behavior model: `<bug_scans_dir>/behavior_model.md`
- Per-scan behavior model: `<context_dir>/behavior_model.md`
- Later phases treat `<context_dir>/behavior_model.md` as the source of truth.
- When a repository-scoped behavior model already exists, copy it unchanged to the per-scan path for auditability.

End each repository-scoped behavior model with:

- `Repository: <target_id>`
- `Version: <revision for an immutable Git tree; snapshot digest otherwise>`

## Discovery And Compact Ledger Paths

### Standard Repository Or Scoped-Path Scan

- Deterministic in-scope file list: `<discovery_dir>/in_scope_files.txt`
- Compact combined candidate ledger: `<discovery_dir>/candidate_ledger.jsonl`
  - The normalizer validates raw candidate rows against the in-scope inventory, deduplicates deterministic identity, preserves discovery text, and assigns stable `candidate_id` values. It does not decide whether a candidate is a bug.
  - Discovery fields are immutable after normalization. Preserve them and original row order during every enrichment.
  - Compact validation adds exactly one `validation` object to every row. It records `disposition` (`confirmed`, `rejected`, `not_applicable`, or `deferred`), `method`, `confidence` (`high`, `medium`, or `low`), `confidence_rationale`, evidence, counterevidence, exact `proof_gap` when deferred, remaining uncertainty, and optional scan-relative `artifact_paths`.
  - Compact consequence analysis processes only validation rows marked `confirmed` or `deferred`. It adds exactly one `consequence_analysis` object with `decision` (`confirmed`, `rejected`, or `deferred`), `triggerability`, `execution_path`, `consequence`, `affected_scope`, `counterevidence`, and `proof_gap`.
  - A consequence-confirmed row also contains `priority` with exactly `level` (`p0`, `p1`, `p2`, or `p3`), `impact` (`catastrophic`, `major`, `moderate`, or `minor`), `frequency` (`common`, `occasional`, `rare`, or `unknown`), `scope` (`widespread`, `bounded`, or `single_case`), `recoverability` (`irreversible`, `operator_action`, `user_action`, or `automatic`), `rationale`, and `changeConditions`.
  - A consequence-rejected row has no priority. A deferred row may contain a provisional priority only when every priority dimension is evidence-backed; otherwise omit it and record the exact proof gap.
  - Rewrite the enriched ledger atomically. Never pass it back through candidate normalization.
- Validation and reproduction artifacts: `<validation_dir>/<candidate_id>/`
  - Store focused tests created in a disposable copy or worktree, real-interface inputs and outputs, checker or profiler output, logs, and other direct validation evidence here.
  - Reference files from `validation.artifact_paths` using scan-relative paths.
  - Never write generated tests or build outputs into the target checkout.
  - Create directories only when real evidence exists; do not create placeholders or compact-mode narrative reports.

Compact standard scans use the enriched ledger as phase closure. They do not create ranking queues, per-candidate narratives, duplicate reports, or phase receipts.

### Coverage Planning And Deep Review

- Advisory behavior research: `<context_dir>/behavior_research.md`
- Scoped ranking input and output, when applicable: `<discovery_dir>/rank_input.jsonl` and `<discovery_dir>/rank_output.jsonl`
- Ranking shards and worker assignments, when applicable: `<discovery_dir>/rank_shards/` and `<discovery_dir>/rank_worker_assignments.json`
- Scoped deep-review input: `<discovery_dir>/deep_review_input.jsonl`
- Scoped work ledger: `<discovery_dir>/work_ledger.jsonl`
- Scoped raw candidates: `<discovery_dir>/raw_candidates.jsonl`
- Bug discovery report: `<discovery_dir>/bug_discovery_report.md`

### Candidate Reconciliation

- Candidate directories: `<findings_dir>/<candidate_id>/`
- Per-candidate ledger: `<findings_dir>/<candidate_id>/candidate_ledger.jsonl`
- Dedupe report: `<reconciliation_dir>/dedupe_report.md`
- Deduped candidates: `<reconciliation_dir>/deduped_candidates.jsonl`

These paths support diff, deep, and resumed workflows. Keep candidate, ledger-row, report, instance, and exact location identities through validation, consequence analysis, final findings, and coverage.

## Coverage Paths

- Repository coverage ledger: `<coverage_dir>/repository_coverage_ledger.md`
- Reviewed behavioral surfaces: `<coverage_dir>/reviewed_surfaces.md`

Coverage artifacts include checked surfaces with `reported`, `no_issue_found`, `rejected`, `not_applicable`, or `needs_follow_up` outcomes. They are not findings lists. Preserve seeded and root-cause rows even when rejected, not applicable, or deferred.

## Validation And Reproduction Paths

Compact scans use nested validation records and `<validation_dir>/<candidate_id>/` evidence. Other modes may also use:

- scan-level validation summary: `<findings_dir>/validation_summary.md`
- per-candidate reproduction report: `<findings_dir>/<candidate_id>/reproduction_report.md`
- per-candidate validation and reproduction artifacts: `<validation_dir>/<candidate_id>/`

## Consequence Analysis Paths

Compact scans use nested `consequence_analysis` records. Other modes use:

- scan-level consequence report: `<findings_dir>/consequence_analysis_report.md`
- per-candidate consequence report: `<findings_dir>/<candidate_id>/consequence_analysis_report.md`

## Final Report Paths

- Canonical manifest: `<scan_dir>/scan-manifest.json`
- Canonical findings: `<scan_dir>/findings.json`
- Canonical coverage: `<scan_dir>/coverage.json`
- Generated final report: `<scan_dir>/report.md`
- Detailed bug write-up: `<scan_dir>/findings/<slug>/<slug>.md`
- Per-bug reproduction and supporting files: `<scan_dir>/findings/<slug>/reproduction/...`
- Reliability portfolio: `<scan_dir>/reliability/reliability.md`
- Reliability analysis, proposals, and diagrams: `<scan_dir>/reliability/...`
- Report validation notes after projection failure: `<scan_dir>/report_validation.md`

## Fix Paths

- Fix report for an existing scan bundle: `<artifacts_dir>/fix_report.md`
- Fix regression artifacts: `<validation_dir>/<candidate_id>/fix/`

## Placement And Ownership Rules

- Put phase outputs and supporting evidence under `artifacts/`; keep the final canonical JSON, generated report, optional bug write-ups, and optional reliability portfolio at the final paths above.
- Keep the complete bundle under `scan_dir`.
- The model owns complete canonical semantics in `scan-manifest.json`, `findings.json`, and `coverage.json`.
- Do not author `report.md` directly and never use it as semantic input. Finalization validates and seals canonical JSON and evidence, then deterministically generates and validates `report.md`.
- Optional bug write-ups and reliability documents are derived, unsealed readable outputs linked by canonical paths. Do not add them to the sealed artifact list.
- Keep validation evidence scan-relative and inside the scan bundle. Reject absolute paths, traversal, backslashes, and links escaping the bundle.

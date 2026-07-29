# Scan Artifacts And Ledger

Use this reference whenever a bug scan needs auditable candidate coverage or a scoped file-review worklist.

## Artifact Requirements

- Load the per-scan behavior model path from `../../../references/scan-artifacts.md` as the repository-specific behavior-model authority.
- Use the artifact paths from `../../../references/scan-artifacts.md` for `behavior_research.md`, `deep_review_input.jsonl` and `work_ledger.jsonl` when a scoped file-review worklist is needed, `raw_candidates.jsonl` when multiple file-review results are aggregated, `dedupe_report.md` and `deduped_candidates.jsonl` when cross-file dedupe is needed, and per-candidate `05_findings/<candidate_id>/candidate_ledger.jsonl`.

## Seed Research

- First capture user-provided scope hints such as issue identifiers, named regressions, fix commits or pull requests, failing or regression tests, release notes, changelog entries, package versions, and affected behavior.
- When the request or scan context includes issue, regression, fix, test, release, or package-version identifiers, run a seed pass before broad discovery and save it to the behavior-research path from `../../../references/scan-artifacts.md`.
- Use issue reports, project notes, release notes, changelogs, fix commits, pull requests, tests, and local history when available. Record the references checked, candidate files/functions/classes/hunks, expected behavior, suspected regression, and failed lookup attempts.
- Treat the resulting targets as seed rows only. Establish the checked-out repository's contract, trigger, fault, and consequence before creating a candidate. Seed research does not replace the scan's primary scope.
- If a seed is generic or its expected behavior is unclear, prioritize its issue discussion, fix diff, release note, and tests before broad bug-pattern scanning. If those references are unavailable or inconclusive, run a bounded local search using the seed terms and project-specific component, protocol, parser, state-machine, or utility names.
- When research opens a candidate file, class, package, test, or hunk, create an exact seed-target row before opportunistic related scanning. Review that target and its immediate shared helper or caller chain, then close the seed row as `confirmed`, `rejected`, `not_applicable`, or `deferred` with evidence.
- Keep every seeded package, class family, operation, and behavior open until that exact area is closed. A clearer neighboring bug does not close the seeded row.
- Treat issue text, a fix hunk, a release note, or a test as evidence of intended behavior, not as an exclusive search boundary and not as a bug by itself. Preserve the seed identity through raw candidates, normalized candidates, dedupe, validation, consequence analysis, and final coverage.

## Exact Candidate Shape

Every raw candidate must use exactly the shape accepted by `normalize_candidates.py`:

- `category`: one of `incorrect-result`, `state-consistency`, `data-loss-or-corruption`, `crash`, `hang-or-deadlock`, `concurrency`, `resource-leak`, `performance`, `error-handling`, `compatibility`, `configuration`, `serialization-or-parsing`, `boundary-condition`, `lifecycle`, or `integration-contract`.
- optional `tags`: an array of nonempty strings.
- `locations`: a nonempty array of objects containing repository-relative `path`, positive `start_line`, optional positive `end_line`, and `role`. Roles are exactly `trigger`, `contract`, `entrypoint`, `root_cause`, `faulty_operation`, `consequence`, `concrete_implementation`, or `evidence`.
- `contract_evidence`: nonempty text identifying evidence for intended behavior.
- `trigger`: nonempty text describing the concrete supported input, state, ordering, environment, lifecycle point, or operation.
- `expected`: nonempty text describing the behavior required by the contract.
- `actual`: nonempty text describing the faulty operation or implementation behavior that conflicts with the contract.
- `consequence`: nonempty text describing the observable incorrect output, state, timing, resource use, or system effect.
- `evidence`: nonempty text connecting the contract, trigger, fault, and consequence.
- optional `context`: nonempty supporting text, including seed identity or diff causality when applicable.
- optional `instance`: a nonempty stable label separating independently triggerable bugs with otherwise matching identity.
- optional `candidate_id`: accepted only as compatibility input; normalization assigns the stable candidate id.

No other fields are accepted in raw candidates. `end_line` defaults to `start_line`; every file and line range must exist, and at least one location must be in scope. Do not add validation, consequence analysis, priority, remediation, or arbitrary metadata before normalization.

## Subagent Requirements

- When a scan uses delegated phases and subagents are available in the current tool set, use subagents for those phases.
- For exhaustive repository-wide, scoped-path, and diff scans, explicit invocation of the applicable top-level exhaustive workflow authorizes these delegated phases. For other modes, delegate only when the applicable top-level workflow or the user authorizes it.
- For JSONL worklist phases, spawn no more workers than the runtime's usable slots, wait for concrete worker ids, validate each result, and refill available slots. If a spawn is rejected, the parent must complete the unstarted work without narrowing coverage. On native v2, spawn self-contained workers with `fork_turns=none`; use `interrupt_agent` only to stop a still-running worker before retrying. Do not use CSV, batch-import, or fanout shortcuts.
- Immediately after each delegated file-review, validation, or consequence-analysis dispatch, emit `CODEX_SECURITY_WORKER_STATUS {"phase":"file_review","planned":6,"started":3}` with the actual phase and worker counts, including when no worker starts. The allowed phases here are `file_review`, `validation`, and `consequence_analysis`. Do not include worker ids, paths, prompts, errors, or other fields.
- File-review ownership: one worker owns one `deep_review_input.jsonl` row or one tightly coupled shard of at most 5 files. It returns full-file receipts and pre-dedupe candidate objects for that assignment.
- File-review workers are read-only with respect to target code, but may and should write scan artifacts under the resolved numbered artifact directories, including `<discovery_dir>/work_ledger.jsonl`, `<discovery_dir>/raw_candidates.jsonl`, and per-candidate receipts under `<findings_dir>/<candidate_id>/` when those paths are supplied.
- Validation ownership: one worker owns one candidate, one deduped candidate, or one coverage-ledger row requiring validation closure. It writes or returns validation evidence, the visible report update when required, and the validation candidate-ledger receipt for that assignment. Its disposition is exactly `confirmed`, `rejected`, `not_applicable`, or `deferred`.
- Consequence-analysis ownership: one worker owns one validation-`confirmed` or validation-`deferred` candidate. It writes or returns triggerability, execution path, consequence, affected scope, counterevidence, proof gap, priority facts when supported, the visible report update when required, and the consequence-analysis candidate-ledger receipt for that assignment.
- Parent ownership: the parent owns `deep_review_input.jsonl` generation, bounded dispatch, work-ledger and candidate-ledger reconciliation, aggregation, cross-file dedupe when needed, and final scan closure.
- Subagent prompts must contain the exact current scan instructions needed for the assignment. Do not rely on implicit inheritance of this skill, another phase skill, previous parent context, or a summarized reference name.

### File-Review Handoff

Give each file-review worker enough concrete context to execute without implicit parent context. Include:

- the assigned `deep_review_input.jsonl` row or tightly coupled shard
- the target, mode, `repo_name`, `scan_id`, `artifacts_dir`, relevant numbered artifact directories, and per-scan behavior model path or summary
- writable paths for `<discovery_dir>/work_ledger.jsonl`, `<discovery_dir>/raw_candidates.jsonl`, and per-candidate receipts under `<findings_dir>/<candidate_id>/`
- every applicable issue, regression, fix, test, release, prior bug report, or separate comparison artifact seed
- the exact candidate shape above
- instructions to read every assigned file in full, read only supporting files needed for concrete candidates, and return or write full-file receipts, raw candidates, rejected/deferred seed closures, and ledger receipts

Reject or re-prompt a result that lacks full-file receipts, omits contract/trigger/fault/consequence evidence from a candidate, violates the exact candidate shape, omits candidate-local validation or consequence facts when required by the workflow, or says only "no bugs found" without closing the assigned row with evidence.

### Validation And Consequence-Analysis Handoff

After discovery and dedupe, divide validation and consequence-analysis work across workers when multiple candidates or coverage rows need closure and delegation is available under the resolved authorization.

- For validation, include the candidate or ledger row, discovery evidence, raw and deduped candidate ids, seed identity, affected files, behavior-model context, validation artifact/report paths, and candidate-ledger path. Preserve or reject only the assigned instance; final assembly and unrelated candidates remain parent-owned.
- Validation must establish or disprove the intended contract, concrete supported trigger, exact fault, observable consequence, and supported reachability. Record method, evidence, counterevidence, exact proof gap, confidence, regression-test condition when confirmed, and one disposition: `confirmed`, `rejected`, `not_applicable`, or `deferred`.
- For consequence analysis, include the validated candidate, validation report or summary, exact contract/trigger/root-cause/faulty-operation/consequence locations, behavior-model context, consequence report path, and candidate-ledger path. Produce triggerability, causal execution path, affected scope, counterevidence, proof gap, and a `confirmed`, `rejected`, or `deferred` decision for only that instance.
- A consequence-`confirmed` candidate requires `priority` with exactly `level` (`p0`, `p1`, `p2`, or `p3`), `impact` (`catastrophic`, `major`, `moderate`, or `minor`), `frequency` (`common`, `occasional`, `rare`, or `unknown`), `scope` (`widespread`, `bounded`, or `single_case`), `recoverability` (`irreversible`, `operator_action`, `user_action`, or `automatic`), `rationale`, and `changeConditions`. A rejected row has no priority. A deferred row may have provisional priority only when every included dimension is evidence-backed.

The parent must reconcile all validation and consequence-analysis outputs before final reporting. Do not finalize while any candidate or coverage row lacks its required receipt or an explicit deferred proof-gap reason.

## Scoped Deep Review

- Use `deep_review_input.jsonl` as the canonical scoped worklist for every diff-scoped, repository-wide, and scoped-path deep review.
- For revision diffs, generate `rank_input.jsonl` deterministically from changed source-like files with `<python_command> <plugin_dir>/scripts/generate_rank_input.py make-diff-rank-input --repo <repo_root> --base <base> --mode revisions --head <head> --out <discovery_dir>/rank_input.jsonl`. For a local patch, use `<python_command> <plugin_dir>/scripts/generate_rank_input.py make-diff-rank-input --repo <repo_root> --base <base> --mode local-patch --out <discovery_dir>/rank_input.jsonl`. Then copy every row with `<python_command> <plugin_dir>/scripts/generate_rank_input.py copy-deep-review-input --rank-input <discovery_dir>/rank_input.jsonl --out <discovery_dir>/deep_review_input.jsonl`.
- Diff scans do not rank or drop changed files before review. Every diff `rank_input.jsonl` row must appear in `deep_review_input.jsonl` and receive a full-file receipt.
- Add only directly supporting files needed to establish changed behavior, contract, trigger, fault, or consequence. Record each add-back reason in the work ledger or file result.
- For repository-wide and scoped-path scans, select `deep_review_input.jsonl` from the ranked in-scope inventory, then review every selected file.
- Use `<discovery_dir>/work_ledger.jsonl` as the append-only record of assignments and completions. Reconcile it against `deep_review_input.jsonl` so no row is skipped or double-counted.
- A worker must read each assigned file in full, append a receipt, and return the raw candidate results for the assignment. Finding one bug does not complete the file.
- When a worker finds a plausible candidate, carry it through candidate-local validation and candidate-local consequence analysis before handoff when the active workflow requires those local phases. Include contract evidence, trigger, expected and actual behavior, exact fault, consequence, validation evidence or proof gap, consequence facts, and disposition.
- A worker may read the minimum supporting files needed to validate or explain its candidate, but does not own unrelated rows or final closure.
- If subagents are unavailable, the parent must process `deep_review_input.jsonl` to the same full-file standard.
- Search hits do not establish coverage. A file is covered only by a receipt showing that the responsible worker or parent read it in full.
- Record completion, disposition, and concise evidence in `<discovery_dir>/work_ledger.jsonl`; do not create a separate per-file candidate directory.
- Append normalized-shape, pre-dedupe candidate objects to `<discovery_dir>/raw_candidates.jsonl` when aggregating multiple review results or performing cross-file dedupe.
- Continue until every `deep_review_input.jsonl` row has a completion receipt.

## Candidate Coverage And Dedupe

- Track candidate coverage separately from file coverage in `<findings_dir>/<candidate_id>/candidate_ledger.jsonl`.
- Every candidate needs a stable id and a discovery receipt. It also needs validation and consequence-analysis receipts whenever those phases apply before final reporting.
- Validation receipts record method, evidence, counterevidence, exact proof gap, confidence, regression-test condition when confirmed, and disposition `confirmed`, `rejected`, `not_applicable`, or `deferred`.
- Validation-`confirmed` and validation-`deferred` candidates require consequence-analysis closure. Record triggerability, execution path, consequence, affected scope, counterevidence, proof gap, decision, and priority when supported. Validation-`rejected` and validation-`not_applicable` rows do not enter consequence analysis.
- A report mention or `raw_candidates.jsonl` row does not establish candidate coverage. The candidate ledger must contain every required receipt or an explicit deferred reason for missing proof.
- When multiple raw streams require cross-file dedupe, dedupe only after their ledgers establish required coverage. Write `<reconciliation_dir>/dedupe_report.md` and `<reconciliation_dir>/deduped_candidates.jsonl`.
- Dedupe by the normalizer's identity: category, normalized locations, and optional instance. Merge duplicate evidence for the same failure tuple, but preserve independently triggerable sibling instances.
- Preserve seed traceability. Record applicable seed rows in each raw candidate's supported `context` field and candidate ledger; every deduped candidate must retain those references and list the raw candidate ids and candidate ledgers it absorbed.

## Parent Reconciliation

Before final closure, the parent must verify all of the following:

- every `deep_review_input.jsonl` row has exactly one accepted full-file completion receipt in `work_ledger.jsonl`
- every seed-target row is closed as `confirmed`, `rejected`, `not_applicable`, or `deferred` with evidence and remains traceable through any resulting candidate
- every raw candidate maps to a normalized or deduped candidate, or has an explicit rejected/not-applicable reconciliation record
- every candidate preserves exact instance identity, locations, seed references, and absorbed raw ids through dedupe
- every candidate ledger has discovery and validation closure, plus consequence-analysis closure for validation-`confirmed` and validation-`deferred` rows
- every deferred row names the exact proof gap and the minimal deciding step
- no independently triggerable sibling was collapsed and no neighboring bug implicitly closed a seeded row

Final reporting may begin only after work coverage, candidate coverage, seed coverage, dedupe, and required phase receipts reconcile without unexplained gaps.

# Standard Repository Or Scoped-Path Bug Scan

Use this procedure for a standard general bug scan. Review every file, collect candidates in one ledger, validate all candidates in one compact pass, and analyze consequences in one compact pass. Do not use ranking, repeated discovery, deep-review queues, per-candidate reports, or phase fan-out.

## File Inventory And Progress

Create the deterministic file list before review:

```text
mkdir -p "<discovery_dir>"
(cd "<repo_root>" && rg --files --hidden --glob '!.git/**' -- "<scope>" | LC_ALL=C sort) > "<discovery_dir>/in_scope_files.txt"
```

Keep repository-relative paths in artifacts. Review every path in `in_scope_files.txt` from start to finish, including tests, examples, migrations, scripts, fixtures, and generated configuration when they contain runnable or shipped behavior. Record binary or generated files that cannot be reviewed as explicit exclusions or deferred coverage. Finding one bug does not complete the file, and finding a bug in a neighboring file does not complete this one.

For an app scan, keep `reviewItemsTotal` at zero while building the inventory. Then publish the file count, review files in batches, and update `reviewItemsCompleted` after each batch. The completed count must equal the inventory count unless coverage is explicitly partial.

Report-only target immutability applies throughout discovery and validation. Do not edit the target checkout or create tests, build outputs, caches, dependency changes, or generated files in it. Use a disposable copy or worktree for commands that write, and store validation evidence below the scan directory.

## Discover And Normalize Once

Use the behavior model and nearby implementation evidence to check each file for broken contracts, incorrect results or state, data loss or corruption, crashes, hangs, deadlocks, concurrency or ordering failures, resource leaks, evidenced performance failures, error and cancellation failures, compatibility and configuration defects, parsing failures, boundary conditions, lifecycle defects, and integration-contract violations.

Write raw candidates to one or more temporary JSONL files, then combine them once:

```text
<python_command> <plugin_dir>/scripts/normalize_candidates.py --input <candidate-source> [<candidate-source> ...] --out <discovery_dir>/candidate_ledger.jsonl --repo-root <repo_root> --in-scope-files <discovery_dir>/in_scope_files.txt
```

Each raw candidate is one JSON object using exactly the shape accepted by `normalize_candidates.py`:

- `category`: one of `incorrect-result`, `state-consistency`, `data-loss-or-corruption`, `crash`, `hang-or-deadlock`, `concurrency`, `resource-leak`, `performance`, `error-handling`, `compatibility`, `configuration`, `serialization-or-parsing`, `boundary-condition`, `lifecycle`, or `integration-contract`.
- optional `tags`: an array of nonempty strings.
- `locations`: a nonempty array of objects containing repository-relative `path`, positive `start_line`, optional positive `end_line`, and `role`. Roles are `trigger`, `contract`, `entrypoint`, `root_cause`, `faulty_operation`, `consequence`, `concrete_implementation`, or `evidence`. At least one location must occur in `in_scope_files.txt`; supporting locations may be elsewhere in the repository.
- `contract_evidence`: nonempty text identifying the evidence for intended behavior.
- `trigger`: nonempty text describing the concrete input, state, ordering, environment, or operation.
- `expected`: nonempty text describing required behavior.
- `actual`: nonempty text describing implementation behavior that conflicts with the contract.
- `consequence`: nonempty text describing the observable incorrect output, state, timing, resource use, or system effect.
- `evidence`: nonempty text connecting the trigger, contract, faulty operation, and consequence.
- optional `context`: nonempty supporting text.
- optional `instance`: a nonempty stable label separating independent bugs with the same category and locations.
- optional `candidate_id`: a nonempty string accepted as input compatibility data; normalization does not trust or preserve it and assigns the deterministic `candidate_id`.

No other fields are accepted. `end_line` defaults to `start_line`; all referenced files and line ranges must exist. The normalizer sorts and deduplicates locations, normalizes tags, groups rows by `category`, normalized `locations`, and optional `instance`, merges their text, and assigns a stable `candidate_id`. It validates and combines discovery evidence but never decides whether a bug exists.

`candidate_ledger.jsonl` is the sole durable candidate artifact for a standard scan. After normalization, freeze every discovery field, including `candidate_id`, `category`, `locations`, and `instance`. Compact phases may only add their nested records. Rewrite the ledger atomically, preserve row order, and never feed an enriched ledger back through `normalize_candidates.py`.

## Compact Validation

Run `$validation` once over every ledger row. Use the strongest proportionate method: an existing focused test; a focused regression test in a disposable checkout; a real CLI, HTTP, RPC, parser, package, queue, or plugin interface; existing checker, sanitizer, debugger, or profiler output; or decisive static proof.

Add exactly one `validation` object to every row. Its disposition is `confirmed`, `rejected`, `not_applicable`, or `deferred`. Record the method, confidence and rationale, reproduction status when confirmed (`reproduced`, `existing_test_failure`, or `static_proof`), evidence, counterevidence, proof gaps, and scan-relative artifact references. Preserve separate bugs reached through different supported workflows. A failed or unavailable build is a proof gap, not a rejection.

## Compact Consequence Analysis

Run the existing `$attack-path-analysis` phase as consequence analysis once over every row whose validation disposition is `confirmed` or `deferred`. Add exactly one `consequence_analysis` object to each entering row. Its `decision` is `confirmed`, `rejected`, or `deferred` and it records:

- exact trigger and preconditions
- execution path from supported entry point to root cause and faulty operation
- actual incorrect result, state, timing, or resource consequence
- affected users, jobs, records, requests, processes, or environments
- frequency and blast radius under supported operation
- recoverability and available workaround
- evidence, counterevidence, and any concrete proof gap
- `priority` with all canonical dimensions: `level` (`p0`, `p1`, `p2`, or `p3`), `impact` (`catastrophic`, `major`, `moderate`, or `minor`), `frequency` (`common`, `occasional`, `rare`, or `unknown`), `scope` (`widespread`, `bounded`, or `single_case`), `recoverability` (`irreversible`, `operator_action`, `user_action`, or `automatic`), `rationale`, and `changeConditions`

A confirmed consequence decision requires a fully supported priority record. A deferred decision records the best evidenced dimensions without inflating unknown frequency or scope and names what would resolve the decision. Consequence analysis preserves trigger-to-outcome tracing; it does not use attacker capability, exploitability, or control-bypass reasoning.

## Canonical Assembly And Coverage

Build `scan-manifest.json`, `findings.json`, and `coverage.json` from the inventory and enriched ledger using the current `codex-bugs` schemas in `<plugin_dir>/schemas/`:

- Validation `confirmed` plus consequence decision `confirmed` becomes one finding. Preserve distinct instances and every relevant contract, trigger, entrypoint, root-cause, faulty-operation, consequence, implementation, and evidence location.
- Any deferred required phase becomes `needs_follow_up` coverage and a `coverage.deferred` entry. Coverage is partial.
- Validation `not_applicable` becomes `not_applicable` coverage.
- Validation `rejected` or consequence decision `rejected` becomes `rejected` coverage with the decisive counterevidence.
- A reviewed file with no candidate still receives explicit `no_issue_found` behavioral-surface coverage.
- A missing file review or required nested record is unresolved and prevents complete coverage.

Populate canonical `scan.behaviorModel`, finding `priority`, `confidence`, `taxonomy`, `behavior`, `locations`, `rootCause`, `reproduction`, `remediation`, `regressionTests`, and `provenance` directly from evidence. Do not treat generated Markdown as semantic input. Finalize once after all three draft canonical files exist.

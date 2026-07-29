# Completed Bug Scan Contract

This contract defines the canonical machine-readable documents for completed Codex Bugs scans. The schemas in `../schemas/` are authoritative.

## Canonical Documents

A completed bundle contains these UTF-8 JSON files under `<scan_dir>`:

- `scan-manifest.json`: immutable completed-scan receipt
- `findings.json`: confirmed canonical bug records
- `coverage.json`: structured behavioral coverage and unresolved-work summary

The producer and SDK bound canonical sizes consistently: 16 MiB for `scan-manifest.json`, 128 MiB for `findings.json`, and 32 MiB for `coverage.json`. Keep detailed evidence in scan-local artifacts and reference it from canonical summaries.

The generated `report.md`, SARIF, CSV, detailed bug write-ups, and reliability documents are projections. They are not semantic inputs and are not part of the canonical seal. Mutable triage, lifecycle decisions, links, retention, and synchronization state belong in the workbench, not in sealed observations.

## Namespaces

Use the bug namespace everywhere:

- document types: `codex-bugs.scan-manifest`, `codex-bugs.findings`, and `codex-bugs.coverage`
- producer name: `codex-bugs-plugin`
- fingerprint algorithm: `codex-bugs/v1`
- finding IDs: `bug_<24 lowercase hex characters>`
- occurrence IDs: `occ_<24 lowercase hex characters>`
- snapshot digests: `codex-bugs-snapshot/v1:sha256:<64 lowercase hex characters>`

Do not emit Codex Security document types, fingerprint namespaces, vulnerability severity, threat models, attack paths, or hardening fields in a Codex Bugs bundle.

## Manifest Semantics

The manifest records target identity, scope, scan mode, timestamps, producer, canonical references, behavior model, optional reliability guidance, and the final seal.

For an app-backed running scan, author an unsealed draft and omit finalizer-owned `scan.sealedAt` and `scan.artifacts`. Finalization validates the three drafts, derives identities, hashes canonical documents and immutable evidence receipts, writes exactly one artifact record per canonical JSON file, and then generates projections. Artifact paths must be unique.

`scan.behaviorModel` replaces a threat model and contains:

- required `summary`
- optional `entryPoints`
- optional `workflows`
- optional `invariants`
- optional `errorSemantics`
- optional `compatibilityRequirements`
- optional `environmentAssumptions`
- optional `openQuestions`

Behavior-model statements require evidence from explicit scan context, executable tests, machine-enforced schemas, public specifications or compatibility policy, repository documentation, or clearly inferred code invariants. Preserve contradictions as open questions when they affect reportability.

When reliability guidance exists, set `scan.reliability.portfolioPath` to exactly `reliability/reliability.md`. Omit `scan.reliability` when no confirmed bugs exist. Reliability guidance is derived prevention and resilience advice, not proof that a bug has been fixed.

## Target Snapshots

Choose target kind from reviewed content:

```text
+----------------------+----------------------------------------------------+
| Kind                 | Required snapshot fields                           |
+----------------------+----------------------------------------------------+
| git_revision         | revision                                           |
| git_worktree         | revision when available, plus snapshotDigest       |
| git_diff             | snapshotDigest; baseRevision/headRevision if known |
| directory_snapshot   | snapshotDigest                                     |
+----------------------+----------------------------------------------------+
```

`targetId` identifies the stable repository or workspace. Prefer a digest of a sanitized canonical remote URL; otherwise use a digest of stable local workspace identity. Never persist credentials, query parameters, fragments, or tokens.

For dirty worktrees and diffs, hash a deterministic representation of all reviewed content, including staged changes and reviewed untracked files. For directory snapshots, hash sorted repository-relative paths and file hashes.

## Bug Finding Contract

Each `findings.json` row is one independently triggerable, confirmed software bug. It requires:

- derived `findingId` and `occurrenceId`
- stable `ruleId`, `identity`, and `fingerprints`
- `title` and `summary`
- evidence-backed `priority` and `confidence`
- bug `taxonomy`
- expected-versus-actual `behavior`
- exact `locations`
- causal `rootCause`
- decisive `reproduction`
- minimal `remediation`
- concrete `regressionTests`
- `provenance`

Optional fields include `codeEvidence`, `preventiveControls`, `writeup`, and deep-scan `extensions`.

A canonical finding is allowed only when validation establishes intended behavior, a concrete supported trigger, the exact implementation fault, an observable incorrect result or system consequence, supported-use reachability, and decisive proof. Consequence analysis must separately confirm the causal path and affected scope. Unresolved contract, reachability, or consequence belongs in deferred coverage, not a low-confidence finding.

## Identity And Rule IDs

`ruleId` identifies a stable failure family:

`<primary-category>.<stable-failure-family>`

Examples:

- `boundary-condition.pagination-offset`
- `state-consistency.transaction-commit-order`
- `error-handling.cancellation-swallowed`

Use lowercase slugs. Exclude file names, line numbers, scan IDs, and display numbers. `identity.anchor` identifies the semantic component or operation; optional `identity.instance` separates independently triggerable siblings.

Finalization derives identity using:

```text
fingerprint = "codex-bugs/v1:sha256:" + sha256(
  "codex-bugs/v1" NUL target_id NUL rule_id NUL anchor NUL instance
)
finding_id = "bug_" + sha256(fingerprint)[0:24]
occurrence_id = "occ_" + sha256(scan_id NUL fingerprint)[0:24]
```

Fingerprint matching is a reconciliation signal, not proof that two bugs are equivalent. Preserve independently triggerable sibling failures as separate findings.

## Priority

`priority` is a complete object with:

- `level`: `p0`, `p1`, `p2`, or `p3`
- `impact`: `catastrophic`, `major`, `moderate`, or `minor`
- `frequency`: `common`, `occasional`, `rare`, or `unknown`
- `scope`: `widespread`, `bounded`, or `single_case`
- `recoverability`: `irreversible`, `operator_action`, `user_action`, or `automatic`
- non-empty `rationale`
- non-empty `changeConditions`

Priority expresses demonstrated software impact, not exploitability. Unknown frequency does not raise priority. `p0` requires direct evidence of catastrophic impact and widespread scope or irreversibility. Preflight `severity` is a separate control-plane capability field and remains unchanged.

## Taxonomy And Behavior

`taxonomy.category` is exactly one of:

- `incorrect-result`
- `state-consistency`
- `data-loss-or-corruption`
- `crash`
- `hang-or-deadlock`
- `concurrency`
- `resource-leak`
- `performance`
- `error-handling`
- `compatibility`
- `configuration`
- `serialization-or-parsing`
- `boundary-condition`
- `lifecycle`
- `integration-contract`

`taxonomy.tags` is always an array. Optional `taxonomy.cwe` is interoperability metadata only and never determines priority.

`behavior` contains:

- `trigger`: concrete input, state, ordering, environment, lifecycle point, or operation
- `preconditions`: supported conditions required to reach the fault
- `expected`: contract-backed required behavior
- `actual`: validated divergent result, state, transition, timing, or resource behavior
- `consequence`: observable effect and affected scope

## Locations And Root Cause

At least one location is required. Allowed roles are `trigger`, `contract`, `entrypoint`, `root_cause`, `faulty_operation`, `consequence`, `concrete_implementation`, and `evidence`. Put `root_cause` first when known and preserve every distinct location needed to prove contract, reachability, fault, and consequence.

`rootCause.summary` explains the violated invariant and causal implementation behavior. `rootCause.evidenceRefs` selects ordered items from `codeEvidence`, following the trigger through meaningful transformations or state transitions to the faulty operation and consequence. Do not replace this explanation with a path and line restatement.

## Reproduction And Regression Tests

`reproduction.status` is exactly `reproduced`, `existing_test_failure`, or `static_proof`. The reproduction record also contains:

- non-empty `method`
- optional `command` and `exitCode`
- non-empty `evidence`
- `counterevidence`
- `proofGaps`
- scan-relative `artifactRefs`

Do not claim execution when evidence is static. Unavailable dependencies, services, credentials, or build tooling are proof gaps, not counterevidence.

`regressionTests` is a non-empty list of concrete conditions that fail before the fix and establish expected behavior after it. Include relevant boundary, failure, rollback, retry, cancellation, concurrency, compatibility, or resource-lifecycle cases. Tests belong in canonical semantics even when no test file was created during a report-only scan.

## Bug Write-Ups

Optional `writeup.reportPath` must match `findings/<slug>/<slug>.md`. Put supporting reproduction files under the same finding directory, normally `findings/<slug>/reproduction/`. The write-up expands canonical evidence for a human reader but cannot supply missing canonical behavior, reproduction, root cause, priority, remediation, or regression-test fields.

Deep scans preserve recurrence and child-instance traceability through `extensions.candidateId`, `extensions.ledgerRowId`, and unique `extensions.reportId`. Worker recurrence is discovery evidence only; it never replaces centralized validation or consequence analysis.

## Coverage

`coverage.json` prevents consumers from confusing `not observed` with `not scanned`. It records:

- scan `mode` and independent `inventoryStrategy`
- `includePaths` and `excludePaths`
- reviewed behavioral `surfaces`
- detailed artifact `receiptRefs`
- `explicitExclusions`
- `deferred` work
- optional `openQuestions`
- `completeness`: `complete`, `partial`, or `unknown`

Modes are `repository`, `scoped_path`, `diff`, `commit`, `branch_diff`, `working_tree`, and `deep_repository`. Inventory strategies are `repository`, `scoped_path`, `diff`, `directory`, and `custom`. A whole-repository deep scan uses `mode: "deep_repository"` and `inventoryStrategy: "repository"`; repeated discovery is workflow metadata, not a new inventory strategy.

Behavioral surfaces include request and command handling, parsers and serializers, state transitions and transactions, persistence and migrations, jobs/retries/cancellation, concurrency and ordering, resource lifecycle, compatibility boundaries, configuration/deployment, and performance-sensitive paths.

Map candidate and ledger closure to surface disposition in this order:

```text
+-------------------------------------------------------------+-------------------+
| Completed surface condition                                 | Disposition       |
+-------------------------------------------------------------+-------------------+
| At least one validation- and consequence-confirmed bug      | reported          |
| Otherwise, unresolved or deferred proof remains             | needs_follow_up   |
| Otherwise, a candidate was rejected                         | rejected          |
| Otherwise, applicable behavior was reviewed without a bug   | no_issue_found    |
| Otherwise, the surface does not apply                       | not_applicable    |
+-------------------------------------------------------------+-------------------+
```

Each explicit exclusion requires `pattern` and `reason`. Each deferred unit requires stable `id` and `reason`, with optional `paths` or `surfaceIds`. `complete` coverage forbids deferred entries and `needs_follow_up` surfaces. Missing validation or consequence closure prevents complete coverage.

Receipt references must identify regular non-symlink files under `artifacts/`. Detailed ledgers remain scan-local; `coverage.json` is the structured summary for adapters and scan comparison.

## Finalization

The three canonical JSON files are the only semantic inputs to final report generation. Producers must not author or parse `report.md`. Finalization validates current schemas, canonical identity and safe paths, seals canonical JSON and immutable evidence, then deterministically projects `report.md` and exports.

Current schemas:

- `schemas/scan-manifest.schema.json`
- `schemas/findings.schema.json`
- `schemas/coverage.schema.json`

Representative valid documents live under `examples/completed-scan/`.

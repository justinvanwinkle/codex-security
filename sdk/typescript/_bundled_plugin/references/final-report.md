# Final Bug Report And Codex Review Directives

Use this guidance to author canonical bug-report semantics and return the deterministically generated report and review directives.

## Canonical Ownership And Finalization

The model authors canonical JSON only:

- `scan-manifest.json`
- `findings.json`
- `coverage.json`

The readable `<scan_dir>/report.md` is a deterministic projection of those files. Never author, repair, or parse `report.md` as a semantic input. Add missing prose to canonical fields instead.

For an app-backed running scan, write an unsealed manifest draft and omit finalizer-owned `scan.sealedAt` and `scan.artifacts`. Finalization validates and enriches canonical JSON, derives identities, seals canonical JSON and evidence artifacts, and generates and validates the unsealed Markdown projection. Optional detailed bug write-ups and `reliability/reliability.md` are derived readable outputs linked from canonical JSON; they are not substitutes for canonical fields and are not sealed artifacts.

Before completion, verify that all three workflow-owned canonical files exist and contain complete draft data. If a phase, canonical write, existence check, completion tool, or finalizer fails, stop and report the exact blocker. Do not return a completed report, no-bugs result, structured benchmark output, or partial success. Leave the durable scan available for continuation, and do not retry a failed completion in the same response.

Use `report.md` as the primary readable entry point and link it in the final response.

## Canonical Mapping

For standard repository and scoped-path scans, assemble canonical JSON from enriched `<discovery_dir>/candidate_ledger.jsonl` and `<context_dir>/behavior_model.md`.

### Manifest Behavior Model

Map the per-scan behavior model into `scan.behaviorModel`:

- `summary`: concise supported behavior and system purpose
- `entryPoints`: supported interfaces and runtime entry points
- `workflows`: user-visible or operational workflows
- `invariants`: required state, transition, output, timing, and resource properties
- `errorSemantics`: expected validation, retry, cancellation, rollback, and failure behavior
- `compatibilityRequirements`: public API, data-format, platform, and migration guarantees
- `environmentAssumptions`: evidenced runtime and deployment conditions
- `openQuestions`: contradictions or unresolved requirements that affect reportability

When reliability guidance exists, set `scan.reliability.portfolioPath` to exactly `reliability/reliability.md`.

### Finding Fields

Construct each canonical finding from one independently triggerable confirmed instance:

- `summary`: concise fault and observable consequence
- `behavior.trigger`: candidate trigger, refined by consequence-analysis triggerability
- `behavior.preconditions`: supported conditions required to trigger the fault
- `behavior.expected`: contract-backed expected behavior
- `behavior.actual`: validated actual result or state
- `behavior.consequence`: concrete observable effect and affected scope
- `reproduction`: map validation method, status (`reproduced`, `existing_test_failure`, or `static_proof`), optional command and exit code, direct evidence, counterevidence, proof gaps, and scan-relative artifact references
- `rootCause`: explain the violated invariant and causal implementation fault; order `evidenceRefs` from trigger through faulty operation to consequence, with contract comparison after the faulty path
- `priority`: copy the consequence-analysis object exactly as `level`, `impact`, `frequency`, `scope`, `recoverability`, `rationale`, and `changeConditions`
- `regressionTests`: concrete tests that fail before the fix and prove expected behavior after it
- `taxonomy.category`: one schema category describing the primary failure mode
- `taxonomy.tags`: narrower bug families; use an empty array when no tags are needed
- `taxonomy.cwe`: optional interoperability metadata only; omit it when unsupported
- `locations`: preserve all relevant trigger, contract, entrypoint, root-cause, faulty-operation, consequence, concrete-implementation, and evidence locations; put `root_cause` first when known
- `confidence`: map validation confidence and its evidence-based rationale
- `remediation`: smallest credible correction to the violated invariant

Do not parse generated prose to populate these fields. Do not map validation into a nonexistent canonical `validation` object or consequence analysis into an `attackPath` or `severity` object.

## Disposition Mapping

Apply row outcomes exactly in this order:

1. `validation.disposition=confirmed` plus `consequence_analysis.decision=confirmed` becomes one canonical finding and a `reported` coverage surface.
2. `validation.disposition=deferred` or `consequence_analysis.decision=deferred` becomes `needs_follow_up` coverage and one `coverage.deferred` entry using the recorded proof gap. It does not become a finding, even when a provisional priority exists.
3. `validation.disposition=not_applicable` becomes `not_applicable` coverage.
4. `validation.disposition=rejected` or `consequence_analysis.decision=rejected` becomes `rejected` coverage.
5. A reviewed surface with no credible candidate becomes `no_issue_found` coverage.
6. A missing required validation or consequence-analysis record leaves the candidate unresolved and prevents complete coverage.

Do not require compact-mode phase receipts, per-candidate narratives, or another reconciliation pass.

## Finding Granularity And Traceability

- Emit one finding for each independently triggerable root-cause instance.
- Split broad family rows when sibling API modes, parser operations, state transitions, query builders, retry paths, resource operations, or callers can fail independently.
- Multiple locations belong in one finding only when they form one inseparable proof tuple, such as a public wrapper plus one shared faulty operation.
- Preserve candidate id, ledger row id, report id, instance identity, seeded anchor, and exact affected locations from discovery through final output.
- Do not drop a seeded or root-cause row because a same-family neighbor has a cleaner reproduction.
- Preserve low-level concrete implementation lines when they perform the faulty conversion, allocation, parse, comparison, state mutation, transaction, scheduling decision, cancellation handling, or cleanup.
- For diff and working-tree scans, report only defects introduced, exposed, or materially worsened by the target change. Keep pre-existing defects as out-of-scope coverage notes.
- Deep scans retain each canonical child report. Use `extensions.candidateId`, `extensions.ledgerRowId`, and unique `extensions.reportId` values to preserve recurrence and child-instance traceability. Recurrence raises discovery confidence but never replaces validation.

## Report Structure

Project the generated report with these headings:

`# Bug Review: <repo_or_target_name>`

`## Scope`

Render canonical scope, target, inventory and artifacts reviewed, runtime or test status, validation mode, include and exclude paths, and explicit limitations. For scans with findings or repository-wide coverage, include a compact `### Scan Summary` table with bug count, priority mix, confidence mix, coverage completeness, and validation mode.

`## Behavior Model`

Render `scan.behaviorModel`, including supported entry points, workflows, invariants, error semantics, compatibility requirements, environment assumptions, and reportability-relevant open questions.

`## Confirmed Bugs`

Order findings `p0`, `p1`, `p2`, then `p3`. Renumber after sorting so summary rows, anchors, and detailed headings agree.

For standard scans, use summary columns `Bug`, `Priority`, `Confidence`, and `Detailed write-up`. Link each bug title to its deterministic detailed-section anchor. When `writeup.reportPath` exists, link the write-up and do not duplicate its complete narrative inline.

For `deep_repository` scans, group the summary presentation by `extensions.candidateId` while preserving every child finding. Use columns `Bugs`, `Reports`, `Priority`, `Confidence`, and `Detailed write-up`. Each unique `extensions.reportId` links to its child section; fall back to `extensions.ledgerRowId` only for older artifacts. List every distinct child priority and confidence, and distinguish canonical bug count from child report count in the scan summary.

After the summary, render a `### Confidence Scale` table:

- `high`: direct source, test, runtime, or deterministic static evidence establishes the contract, trigger, fault, and consequence without a material proof gap
- `medium`: the bug is confirmed, but frequency, environmental breadth, or secondary scope remains constrained by evidence
- `low`: allowed only when the user explicitly requests weak confirmed results; unresolved contract, reachability, or consequence must be deferred instead

Render each inline bug as `### [<number>] <title>` followed by a two-column metadata table containing:

- `Priority`: `p0|p1|p2|p3`
- `Confidence`: `high|medium|low`
- `Confidence rationale`: one evidence-based sentence
- `Category`: one canonical bug category
- `CWE`: optional id/name list; omit the row when absent
- `Affected lines`: exact path and line ranges

Use these subsections:

- `#### Summary`
- `#### Expected vs Actual`
- `#### Reproduction`
- `#### Root Cause`
- `#### Consequence`
- `#### Priority`
- `#### Remediation`
- `#### Regression Tests`

### Section Requirements

- Summary explains the supported trigger, fault, and why the observed behavior matters.
- Expected vs Actual states the contract-backed result and validated divergent result separately.
- Reproduction includes status, method, command and exit code when present, direct evidence, counterevidence, proof gaps, and artifact references.
- Root Cause walks from trigger through meaningful calls or state transitions to the violated invariant, faulty operation, and consequence. Every evidence item names the carried value or state and the next transition.
- Consequence states affected users, jobs, records, requests, processes, or environments; frequency; blast radius; recoverability; and workaround.
- Priority explains the demonstrated impact and states concrete `changeConditions` that would raise or lower it.
- Remediation gives the smallest safe correction and preserves compatibility requirements.
- Regression Tests list specific before/after behavioral assertions, including relevant boundary, failure, recovery, or concurrency cases.

Wrap code identifiers, API names, functions, types, fields, parameters, configuration keys, and literal values in backticks. Keep code snippets in `codeEvidence`, not prose.

## Coverage And Follow-Up

After confirmed bugs, render `## Reviewed Behavioral Surfaces` for repository-wide and scoped-path scans. Use columns `Surface`, `Behavior Area`, `Outcome`, and `Notes` with canonical outcomes:

- `Reported`
- `No issue found`
- `Rejected`
- `Not applicable`
- `Needs follow-up`

This section must retain checked, rejected, not-applicable, deferred, seeded, and root-cause surfaces so reviewers can account for every candidate and inventory area. A complete scan has no deferred entries and no `needs_follow_up` surface.

When follow-up is useful, render `## Deferred Work And Open Questions` with exact blockers and copyable prompts tied to concrete commits, paths, components, workflows, or environment requirements. Do not use generic placeholders.

When there are no findings, render `## No Bugs Confirmed` and explain why no candidate survived or which unresolved work made coverage partial. Still render reviewed surfaces when coverage exists.

When `scan.reliability.portfolioPath` is present, render a short `## Reliability Improvements` section linking `reliability/reliability.md`. Keep detailed proposals in the portfolio. Reliability guidance is not evidence that a bug has been fixed.

## Codex Review Directives

Emit one `::code-comment{...}` directive per confirmed finding and none for no-finding results. The generated report and directives must agree on title, file, line range, priority, and core explanation.

Map canonical priority directly:

- `p0` -> `P0`, `priority=0`
- `p1` -> `P1`, `priority=1`
- `p2` -> `P2`, `priority=2`
- `p3` -> `P3`, `priority=3`

Use:

`::code-comment{title="[P1] Example bug" body="One-paragraph explanation of expected behavior, actual behavior, and consequence." file="/absolute/path/to/file" start=10 end=12 priority=1 confidence=0.95}`

Requirements:

- `title`, `body`, and absolute `file` are required.
- Use tight 1-based `start` and `end` lines at the root cause or faulty operation.
- Numeric priority must match the canonical priority.
- Include numeric confidence when available.
- Do not put double quotes inside quoted attribute values.

After completion, link the generated report. If bugs exist, name the highest-priority bug before asking about exports, patches, or tracking. Wait for the user's answer before starting those actions. Do not add a generic question when there are no bugs and no concrete follow-up.

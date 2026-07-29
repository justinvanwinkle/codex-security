# Triage Result Contract

Use this contract for `$triage-finding` first-pass output. Keep the temporary schema identifier `triage-finding/v0` unchanged.

## Canonical Input Compatibility

`../../../schemas/findings.schema.json` defines canonical `codex-bugs.findings` artifacts. A valid supplied artifact is an input source, not the output shape for triage.

Preserve supplied canonical identifiers and records exactly. Never generate or repair `scanId`, `findingId`, `occurrenceId`, `ruleId`, identity, fingerprints, provenance, or reproduction. The local `triage_item_id` below is not a canonical identifier.

## Top-Level JSON

```json
{
  "schema_version": "triage-finding/v0",
  "repository": {
    "path": "/path/to/repo",
    "revision": "optional git sha"
  },
  "findings": []
}
```

## Per-Finding JSON

Each entry in `findings` must use this shape:

```json
{
  "triage_item_id": "triage-001",
  "input_index": 0,
  "input_id": null,
  "source_type": "issue_text",
  "title": "supplied or minimally normalized title",
  "canonical_source": null,
  "normalized_input": {
    "claim": "reported incorrect behavior",
    "component": "package, file, API, route, function, service, or unknown",
    "affected_version_or_path": "supplied version, revision, path, configuration, or unknown",
    "preconditions": [],
    "references": []
  },
  "assessment": {
    "intended_behavior": {
      "status": "established",
      "summary": "what should happen",
      "basis": ["contract, test, specification, invariant, documentation, caller, or inference"]
    },
    "trigger": {
      "status": "claimed",
      "summary": "input, state, event sequence, operation, or unknown",
      "preconditions": []
    },
    "fault": {
      "status": "claimed",
      "summary": "exact incorrect implementation or unknown",
      "locations": []
    },
    "consequence": {
      "status": "claimed",
      "summary": "observable product effect or unknown"
    },
    "supported_use_reachability": {
      "status": "unclear",
      "surface": "application, exported API, CLI, parser, protocol, plugin, internal-only, non-product, or unknown",
      "path": [],
      "basis": []
    }
  },
  "evidence": [],
  "counterevidence": [],
  "proof_gaps": [],
  "validation_cost": {
    "level": "low",
    "minimal_deciding_step": "smallest test or observation that resolves a material gap",
    "setup": "required environment or none",
    "estimated_runtime": "bounded estimate or unknown",
    "side_effects": "meaningful side effects or none",
    "rationale": "why this cost classification applies"
  },
  "confidence": {
    "level": "medium",
    "rationale": "evidence quality, completeness, and attribution"
  },
  "provisional_priority": null,
  "queue": {
    "action": "validate",
    "rationale": "why this is the next action",
    "duplicate_of": null,
    "reopen_or_review_condition": null
  }
}
```

## Allowed Values

`source_type`:

- `codex_bugs_finding`
- `issue_text`
- `sarif`
- `github_issue`
- `unknown`

Core assessment status for `intended_behavior`, `trigger`, `fault`, and `consequence`:

- `established`
- `claimed`
- `conflicting`
- `unknown`

`supported_use_reachability.status`:

- `reachable`
- `unreachable`
- `not_applicable`
- `unclear`

`validation_cost.level`:

- `low`
- `moderate`
- `high`
- `unknown`

`confidence.level`:

- `high`
- `medium`
- `low`

`queue.action`:

- `validate`
- `patch`
- `duplicate`
- `reject/not-a-bug`
- `defer`
- `track`

## Provisional Priority

Set `provisional_priority` to `null` unless evidence supports every dimension. When all dimensions are supported, use:

```json
{
  "level": "p2",
  "impact": "moderate",
  "frequency": "occasional",
  "scope": "bounded",
  "recoverability": "user_action",
  "rationale": "priority derived from demonstrated product effects",
  "change_conditions": "evidence that would raise or lower the priority"
}
```

Use the value sets from `../../../schemas/findings.schema.json`. Do not use `unknown` as a substitute for unsupported evidence. If impact, frequency, scope, or recoverability is unsupported, leave the whole object `null` and name the missing dimension in `proof_gaps`.

## Field Rules

- Preserve one result per input in input order. `input_index` is zero-based.
- Use `null` for an absent supplied identifier. Do not construct an `input_id` from a title or path.
- Set `canonical_source` to `null` for noncanonical inputs. For a valid supplied canonical artifact, set it to an object containing the source `documentType`, `schemaVersion`, `scanId`, and complete finding row with original field names and values unchanged.
- A source reproduction record remains source data. Its presence does not mean this triage run reproduced anything.
- Use empty arrays for unavailable evidence lists. Use explicit `unknown` summaries only where the shape requires a summary.
- Set `queue.duplicate_of` only for `duplicate`, using a real supplied identifier or URL. Never invent one.
- Use `queue.reopen_or_review_condition` for `defer` or `track`; otherwise set it to `null`.
- Evidence entries should identify exact paths, lines, tests, contracts, revisions, commands reported by the source, or source URLs. Clearly label source-reported commands and results as unverified when they were not run during triage.

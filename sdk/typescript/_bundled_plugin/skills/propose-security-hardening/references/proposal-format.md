# Reliability Improvements Format

Use this format for a derived reliability analysis based on confirmed bugs, canonical
behavior and reproduction evidence, source, tests, runtime observations, and supplied
engineering constraints. The analysis identifies repeated failure mechanisms and
compares systemic improvements. It is not evidence that any bug has been fixed.

## Artifact Set

Always write:

```text
reliability/
`-- reliability.md
```

Add only the artifacts that improve review or machine use:

```text
reliability/
|-- reliability.md
|-- reliability.json
|-- proposals/
|   `-- <opportunity-id>.md
`-- diagrams/
    |-- <opportunity-id>-before.mmd
    `-- <opportunity-id>-<option-id>-after.mmd
```

`reliability.md` is required. JSON, proposals, and diagrams are optional. All
distributable artifacts use repository-relative source paths and analysis-relative
links.

## Portfolio Format

Write `reliability/reliability.md` with these headings in order:

```markdown
# Reliability Improvements: <target>

## Evidence Basis
## Constraints And Assumptions
## Repeated Failure Mechanisms
## Improvement Portfolio
## Recommendation Summary
## Rollout And Validation
## Open Questions And Next Decisions
```

Under `Improvement Portfolio`, use a compact table when more than one opportunity or
option exists:

| Opportunity | Confirmed bugs | Shared invariant | Options | Recommendation |
| --- | --- | --- | --- | --- |

Define every bug or evidence id with a concise title and what it establishes. Do not
require readers to open another index to decode opaque identifiers. Make recommendations
conditional on the recorded evidence and constraints.

When no systemic opportunity is supported, keep all headings. State
`local_fixes_preferred` under `Improvement Portfolio`, explain why the bugs have
independent causes, and focus rollout and validation on direct fixes and regression
tests. Do not create proposals or diagrams for fictional options.

## Detailed Proposal Format

When a qualified opportunity needs a detailed design discussion, write
`reliability/proposals/<opportunity-id>.md` with these headings:

```markdown
# Reliability Improvement: <title>

## Decision
## Evidence And Repeated Mechanism
## Current Behavior And Failure Propagation
## Desired Invariants
## Constraints And Non-Goals
## Baseline
## Options
### Option 1: <title>
### Option 2: <title>
## Comparison
## Recommendation
## Prevention And Residual Failures
## Test Strategy
## Failure Isolation And Recovery
## Observability
## Performance And Resource Tradeoffs
## Rollout And Rollback
## Acceptance Criteria
## Open Questions
```

Start reader-facing option numbering at 1. Keep machine ids semantic and independent
of display order. Include only meaningfully different options.

Each proposal must:

- connect confirmed bugs to one evidenced repeated failure mechanism;
- distinguish observed facts, source-backed inference, proposed behavior, and unknowns;
- state the shared invariant before introducing components or process changes;
- preserve direct bug fixes and identify which remain necessary during rollout;
- explain how each option prevents recurrence and how failures propagate when
  prevention does not hold;
- specify regression, integration, boundary, concurrency, resource, fault-injection,
  and recovery tests as applicable;
- identify logs, metrics, traces, health signals, and actionable alert conditions;
- explain latency, throughput, memory, storage, process, and operator costs by
  mechanism;
- provide staged rollout, compatibility handling, acceptance gates, rollback triggers,
  and rollback mechanics;
- state residual failure modes and what would make another option preferable.

## Optional Structured Analysis

When machine-readable output is useful, write `reliability/reliability.json` with this
shape:

```json
{
  "documentType": "codex-bugs.reliability-analysis",
  "schemaVersion": "1.0",
  "analysisId": "reliability_example",
  "source": {
    "scanId": "scan_example_001",
    "targetRevision": "deadbeef",
    "sourceDrift": "none"
  },
  "assessment": {
    "outcome": "opportunities_identified",
    "summary": "Two confirmed bugs share an unowned transaction invariant."
  },
  "constraints": {
    "profile": "balanced",
    "assumptions": ["No measured latency budget was supplied."],
    "nonGoals": []
  },
  "opportunities": [
    {
      "opportunityId": "centralize-transaction-commit",
      "title": "Centralize transaction commit ownership",
      "failureMechanism": "Callers independently order persistence and publication.",
      "evidence": [
        {
          "bugId": "bug_0123456789abcdef01234567",
          "title": "Event publishes before transaction commit",
          "claimType": "observed",
          "claim": "A focused test observes an event for state that later rolls back."
        }
      ],
      "desiredInvariants": [
        "Externally visible publication occurs only after durable commit."
      ],
      "proposalPath": "proposals/centralize-transaction-commit.md",
      "options": [
        {
          "optionId": "owned-commit-api",
          "title": "Owned commit and publication API",
          "kind": "structural",
          "summary": "One API owns commit ordering and post-commit publication.",
          "bugCoverage": [
            {
              "bugId": "bug_0123456789abcdef01234567",
              "effect": "prevents_recurrence",
              "directFixRequired": true,
              "rationale": "Existing callers still need correction during migration."
            }
          ],
          "tradeoffs": [
            {
              "dimension": "reliability",
              "direction": "improves",
              "confidence": "high",
              "basis": "source-derived",
              "assessment": "Commit ordering has one owner instead of caller convention.",
              "validationPlan": "Run rollback and publication-order integration tests."
            }
          ],
          "testStrategy": ["Inject commit failure and assert that no event publishes."],
          "failureIsolation": "A publication failure enters bounded post-commit recovery.",
          "observability": ["Count post-commit publication retries and terminal failures."],
          "rollout": "Migrate one caller group at a time behind a compatibility adapter.",
          "rollback": "Route migrated callers back through the prior adapter.",
          "residualFailures": ["The publication transport can still fail after commit."]
        }
      ],
      "recommendedOptionId": "owned-commit-api"
    }
  ],
  "openQuestions": []
}
```

### Structured Semantics

- `assessment.outcome` is `opportunities_identified` or `local_fixes_preferred`.
- `claimType` is `observed` or `inferred`. Proposed behavior belongs in options.
- `sourceDrift` is `none`, `present`, or `unknown`.
- `kind` is `baseline`, `incremental`, `structural`, `isolation`, or `foundational`.
- `effect` is `prevents_recurrence`, `reduces_frequency`, `contains_failure`,
  `improves_recovery`, `unaffected`, or `unknown`.
- `direction` is `improves`, `regresses`, `neutral`, or `unknown`.
- `confidence` is `high`, `medium`, or `low`.
- `basis` is `measured`, `source-derived`, `analogous`, or `hypothetical`.
- Every id must be unique and use lowercase letters, digits, dots, underscores, or
  hyphens.
- `recommendedOptionId` may be null when evidence or constraints do not support a
  recommendation.
- `local_fixes_preferred` requires an empty opportunity list.

Do not invent measurements or force every proposal into structured JSON. Include a
tradeoff dimension when it can affect the decision; use an honest `unknown` rather
than omitting a material cost.

## Test Strategy

For every recommended option, define tests at the levels needed to prove the shared
invariant:

- focused regression tests for each confirmed bug;
- integration tests across the newly owned boundary;
- boundary and invalid-state cases;
- deterministic concurrency or ordering tests;
- fault injection for partial failure, retry, cancellation, restart, and rollback;
- resource and performance tests with a stated workload, metric, baseline, candidate,
  and decision threshold;
- recovery tests that prove state convergence and absence of duplicated effects.

Tests should assert outcomes and invariants, not internal call counts.

## Failure Isolation And Recovery

Explain where failures stop and how the system returns to a valid state. Cover relevant
timeouts, bounded retries, backpressure, cancellation, idempotency, checkpointing,
replay, restart, fallback, partial availability, data repair, and operator action.
Name the owner of every recovery step and the condition that ends recovery.

## Observability

For each material failure or recovery path, state:

- the event, metric, log, trace, or health signal;
- dimensions needed to identify affected workflows or versions;
- the normal baseline or condition to establish before rollout;
- the alert or investigation threshold;
- the operational decision the signal supports.

Telemetry without a decision or owner is not a complete observability plan.

## Resource Tradeoffs

Assess the mechanisms that can change latency, throughput, memory, storage, queue
depth, process count, startup time, network traffic, and operator load. Label measured
results accurately. For unmeasured effects, give a concrete measurement plan and a
decision threshold rather than a fabricated estimate.

## Diagram Rules

Use Mermaid `flowchart` source only when a diagram clarifies ownership, state flow,
failure propagation, isolation, or recovery. Keep before and after views at the same
abstraction level and reuse component names. Label changed ownership and recovery
edges. Explain the decision-relevant change in prose; the diagram does not carry the
argument alone.

## Rollout And Rollback

Specify phases, compatibility adapters, migration ordering, feature controls,
acceptance gates, monitoring windows, and stop conditions. Rollback must name what is
reverted, how state written by the new path remains readable or repairable, and which
signals trigger the decision. Preserve direct fixes while systemic work rolls out.

## Acceptance Check

A complete portfolio:

- writes `reliability/reliability.md`;
- analyzes repeated failure mechanisms and shared invariants;
- covers prevention, test strategy, failure isolation, recovery, and observability;
- explains performance and resource tradeoffs with honest evidence bases;
- includes credible rollout, acceptance, and rollback behavior;
- keeps optional JSON, proposals, and diagrams proportional;
- does not claim that unimplemented improvements fix canonical bugs.

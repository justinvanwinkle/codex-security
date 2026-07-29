# Behavior Model Guidance For Bug Scans

Use this guidance to generate a reusable repository behavior model. Do not restate the checklist in the output.

## Generation Checklist

- Start at the repository root and use the minimum evidence needed to understand the repository's real-world purpose and supported operation.
- Keep the model repository-scoped unless the user explicitly requests a narrower target.
- Ignore a reviewed commit, diff, changed-file list, commit title, or scan target when generating the repository model.
- Distinguish primary product/runtime behavior from developer-only, test-only, documentation-only, example, prototype, fixture, and one-off tooling behavior.
- Identify every supported external and internal entry point that initiates meaningful behavior: APIs, CLIs, jobs, queues, parsers, package interfaces, plugins, hooks, migrations, and startup/shutdown paths.
- Trace primary user-visible and operator-visible workflows from entry point through state changes and observable outcomes.
- Record public API, protocol, schema, serialization, configuration, persistence, and integration contracts with concrete evidence references.
- Record invariants for data, state, ordering, idempotency, ownership, atomicity, and result consistency.
- Describe object, process, connection, transaction, job, and resource lifecycle rules, including initialization, steady state, teardown, restart, and partial completion.
- Describe expected error propagation and recovery, cancellation semantics, retry eligibility and limits, transaction boundaries and rollback behavior, and duplicate-operation handling.
- Record concurrency, synchronization, ordering, isolation, reentrancy, and thread/process/task assumptions.
- Record compatibility guarantees for versions, platforms, data formats, APIs, configuration, migrations, and persisted state.
- Include performance, latency, throughput, memory, disk, file-descriptor, recursion, queue, or request-size budgets only when evidenced by tests, benchmarks, limits, configuration, documentation, measurements, or complexity constraints. Label estimates as estimates.
- Record deployment, operating-system, architecture, filesystem, network, dependency, clock, locale, encoding, feature-flag, and configuration assumptions that affect behavior.
- Identify available unit, integration, end-to-end, conformance, fuzz, benchmark, and regression tests; supported build commands; runnable interfaces; and known limits on local validation.
- Record contradictions and unresolved requirements. Apply the evidence precedence from the parent skill and explain which fact is uncertain and why it changes expected behavior.
- Point to specific files, tests, schemas, configurations, or commands whenever they materially establish a contract or assumption.

## Output Contract

Structure generated `behavior_model.md` with these sections:

- `# Repository Behavior Model`
- `## Overview And Supported Use`
- `## Evidence And Contradictions`
- `## Entry Points And Workflows`
- `## Contracts And Invariants`
- `## State And Lifecycle`
- `## Errors, Cancellation, Retries, And Transactions`
- `## Concurrency And Ordering`
- `## Compatibility Requirements`
- `## Performance And Resource Budgets`
- `## Environment Assumptions`
- `## Tests, Build Paths, And Runtime Interfaces`
- `## Open Questions`

End with:

```text
Repository: <target_id>
Version: <revision or snapshot digest>
```

The model must be detailed enough to decide whether a candidate violates supported behavior, but it must not contain scan findings. State what is evidenced, what is inferred, and what remains contradictory or unknown.

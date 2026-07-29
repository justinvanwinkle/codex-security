---
name: propose-security-hardening
description: Produce Reliability Improvements from confirmed bugs, source evidence, tests, and operational constraints. Use to identify repeated failure mechanisms, define shared invariants, compare systemic prevention options, and plan test, isolation, recovery, observability, and rollout work.
---

# Reliability Improvements

## Objective

Turn a collection of confirmed bugs into a decision-ready reliability portfolio. Find
repeated failure mechanisms and shared missing invariants, then compare proportionate
ways to prevent recurrence, contain failures, improve recovery, and make behavior
observable.

The routing name remains `propose-security-hardening` temporarily. All reader-facing
titles, descriptions, paths, artifact names, and analysis must use correctness and
reliability terminology.

The required readable output is `reliability/reliability.md`. Optional structured
analysis, proposals, and diagrams may live below `reliability/`. These are derived
design products. They do not change canonical findings and do not prove that any bug
has been fixed.

## Core Rules

- Begin with confirmed canonical bugs and inspect relevant source and tests when
  available. Treat generated reports and supplied notes as supporting evidence.
- Cluster by repeated failure mechanism, violated invariant, duplicated ownership,
  lifecycle transition, recovery gap, or shared test deficiency. Do not cluster only
  by priority, taxonomy category, directory, or title.
- Distinguish observed facts, source-backed inferences, proposed behavior, and open
  questions.
- Fully develop only opportunities supported by the evidence. It is valid to conclude
  that independent local fixes are preferable.
- Preserve each bug's minimal remediation. A portfolio addresses recurrence and system
  behavior; it does not replace direct fixes.
- Compare prevention, regression strategy, failure isolation, recovery, observability,
  performance, memory, operational complexity, compatibility, rollout, and rollback.
- Use `measured` only for measurements actually obtained. Otherwise identify the basis
  as source-derived, analogous, or hypothetical and provide a validation plan.
- Do not modify the target source unless the user separately selects an option and asks
  for implementation.
- Use repository-relative source paths and analysis-relative artifact links. Do not
  include local absolute paths or drafting provenance in distributable outputs.

## Accepted Inputs

Use one or more of:

- canonical confirmed bugs from `findings.json`;
- detailed Bug Write-ups and scan-local reproduction artifacts;
- the behavior model, coverage records, tests, schemas, and specifications;
- the target source tree and exact analyzed revision or snapshot;
- incident records, traces, logs, profiler results, or existing design documents;
- performance, memory, compatibility, availability, delivery, and operational
  constraints supplied by the user.

Do not require every optional source. Record missing source identity, measurements,
runtime context, or operational constraints as limitations and narrow recommendations
accordingly.

## Opportunity Qualification

A systemic reliability opportunity is justified when evidence shows at least one of:

- multiple bugs arise from the same failure mechanism or missing invariant;
- the same guard, cleanup, retry, transaction, cancellation, or validation logic is
  duplicated and drifts between supported paths;
- one bug reveals a central workflow whose failure has broad recurrence or recovery
  consequences;
- ownership, state transitions, or resource lifetime depends on convention rather than
  one enforced interface;
- several minimal remediations require the same test oracle, fault boundary, telemetry,
  or recovery mechanism.

Reject proposals based only on generic practices, unrelated cleanup, or speculative
rewrites. If no opportunity qualifies, write the portfolio with a
`local_fixes_preferred` conclusion and explain why direct fixes and regression tests
are proportionate.

## Workflow

### 1. Establish Evidence And Constraints

Inventory the confirmed bugs and define each bug id with a concise title and what it
establishes. Verify source identity when available. Read the relevant source, tests,
reproduction evidence, counterevidence, and proof gaps. Record compatibility,
availability, latency, memory, deployment, and delivery constraints; mark unknowns
instead of inventing budgets.

### 2. Find Repeated Failure Mechanisms

Group bugs by causal mechanism and shared invariant. Trace where the current design
owns or duplicates the relevant behavior, including:

- input and state transitions;
- transaction, retry, cancellation, and cleanup behavior;
- concurrency and ordering assumptions;
- resource acquisition, release, and capacity limits;
- error propagation, isolation, fallback, and recovery;
- observability needed to detect recurrence or failed recovery;
- compatibility and critical-path constraints.

Explain why the evidence supports each grouping. Similar symptoms do not establish a
shared cause.

### 3. Define Desired Invariants

Phrase desired behavior as falsifiable invariants. Examples include:

- every operation either commits all related state or leaves the prior state intact;
- cancellation reaches every owned child task and releases its resources;
- retryable work is idempotent and bounded by one explicit retry owner;
- a resource limit is enforced before allocation and emits an actionable metric when
  work is rejected.

State non-goals and constraints before proposing a design.

### 4. Develop Distinct Options

Use the corrected local design as a baseline when it clarifies the comparison. Add only
meaningfully different options, such as centralizing an invariant behind one API,
making invalid states unrepresentable, isolating a failure-prone worker, adding bounded
recovery, or establishing a shared test harness and telemetry contract.

For each option explain:

- the repeated mechanism and bugs it addresses;
- how prevention works and which invariant owns it;
- the regression and fault-injection test strategy;
- failure isolation, fallback, restart, replay, and recovery behavior;
- logs, metrics, traces, health checks, and alert conditions;
- latency, throughput, memory, storage, process, and operational costs;
- compatibility, migration, staged rollout, rollback, and acceptance criteria;
- residual failure modes and direct fixes that remain necessary.

### 5. Write The Portfolio

Read `references/proposal-format.md` completely. Always write:

- `reliability/reliability.md`: concise evidence basis, opportunity portfolio,
  recommendation, and next decisions.

Add these only when they improve review or machine use:

- `reliability/reliability.json`: structured evidence, opportunities, options,
  tradeoffs, and recommendations;
- `reliability/proposals/<opportunity-id>.md`: a detailed proposal for a developed
  opportunity;
- `reliability/diagrams/<opportunity-id>-before.mmd` and comparable after diagrams.

Do not require JSON, proposals, or diagrams for a small portfolio or a
`local_fixes_preferred` conclusion.

### 6. Review And Validate

Review for unsupported groupings, duplicated opportunities, options that differ only
in name, omitted recovery behavior, vague observability, and unmeasured resource claims.
Confirm that every evidence id has a nearby human-readable title and every relative
link stays inside the analysis directory.

Verify that `reliability/reliability.md` is a regular file. If optional JSON exists,
parse it and verify ids and paths. If diagrams exist, compare before and after views at
the same level of abstraction.

## Portfolio Quality Bar

A strong Reliability Improvements portfolio:

- connects confirmed bugs to evidenced repeated failure mechanisms;
- defines shared invariants that can be tested;
- separates minimal fixes from systemic prevention;
- gives serious options their strongest case without manufacturing alternatives;
- specifies regression, integration, concurrency, fault-injection, and recovery tests
  where relevant;
- explains failure containment, fallback, restart, replay, and operator recovery;
- names concrete observability signals and what decision each signal supports;
- explains performance and resource mechanisms instead of inventing estimates;
- includes staged rollout, acceptance gates, rollback triggers, and rollback mechanics;
- states what evidence or constraint would change the recommendation;
- remains useful when local fixes are the right answer.

Never claim that a proposal closes a canonical bug until code is implemented and the
original failing behavior and regression conditions are revalidated.

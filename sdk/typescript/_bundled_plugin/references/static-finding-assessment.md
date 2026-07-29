# Static Bug Assessment

Use this reference when a bug-validation workflow needs static repository evidence to support or defeat a supplied candidate.

This is not a top-level workflow. It does not define candidate normalization, artifact packaging, final dispositions, dynamic reproduction, or fix behavior. The calling skill owns those contracts.

## Assessment Tuple

For each candidate, identify the smallest useful tuple:

- intended behavior: the specification, test, API contract, invariant, documentation, caller expectation, or consistent neighboring behavior that establishes what should happen
- trigger: the input, state, event sequence, configuration, or operation that activates the path
- fault: the exact incorrect condition, transformation, transition, operation, or missing guard
- observable consequence: the wrong output, mutation, error, crash, hang, data loss, protocol violation, or other detectable result
- reachable path: the code and configuration path connecting the trigger to the fault and consequence
- supported-use boundary: the product surface, exported API, documented workflow, platform, version, and configuration that make the path applicable
- counterevidence: static facts that weaken, defeat, or scope the candidate
- proof gaps: missing facts that prevent a stronger conclusion

Do not treat a dependency, string match, suspicious line, or partial call chain as a complete assessment. A decisive static proof establishes the full tuple and explains why no material runtime uncertainty remains.

## Evidence Search Order

Inspect the smallest relevant evidence set before broadening:

1. User-provided locations, discovery locations, issue references, stack traces, failing-test locations, or other seed evidence.
2. The affected function and its direct callers, state inputs, guards, error handling, and observable outputs.
3. Routes, commands, parser entrypoints, RPC handlers, message consumers, plugin registrations, UI actions, package exports, and other real interfaces.
4. Tests, specifications, API contracts, types, comments, documentation, and neighboring implementations that establish intended behavior.
5. Manifests, lockfiles, build metadata, generated interfaces, feature configuration, platform/version gates, and deployment files needed to establish supported reachability.

Prefer exact repository paths and line references over broad prose. If evidence is absent, record a proof gap unless the absence itself proves the candidate does not apply.

## Source And State Tracing

Trace values and state from the supported trigger to the consequence:

- identify where input or state originates
- follow parsing, normalization, conversion, storage, and retrieval
- inspect branch conditions, validation, bounds, state transitions, feature flags, and exception handling
- identify aliases, wrappers, generated calls, callbacks, and asynchronous boundaries
- locate the exact fault
- follow returned values, mutations, emitted events, persisted state, errors, or process behavior far enough to prove the consequence

For concurrency or ordering candidates, trace ownership, synchronization, transaction boundaries, event order, and retry behavior. For parser or file candidates, trace the actual accepted format and parser entrypoint. For API or protocol candidates, trace the documented request through the response or state transition. For libraries, trace an exported and supported package API rather than relying on an internal helper alone.

A shared helper can establish common fault behavior, but each candidate instance still needs its own supported path to that helper and consequence.

## Intended Behavior

Intended behavior requires affirmative evidence. Prefer sources in this order when they agree:

1. Explicit specification or API contract.
2. Focused tests that express expected behavior.
3. Public documentation and supported examples.
4. Types, invariants, callers, error contracts, and consistent neighboring behavior.
5. Narrow inference from the component's stated purpose.

Record conflicts rather than selecting the convenient source. If repository evidence cannot distinguish a defect from an intentional behavior change, static proof cannot confirm the candidate.

## Supported-Use Checks

Classify the relevant surface:

- hosted service or application interface
- exported library or package API
- CLI or local application workflow
- parser or accepted file format
- RPC, message, event, or callback interface
- plugin or extension point
- internal-only helper
- example, demo, test, fixture, generated code, or vendored code
- unknown

Then establish:

- whether the named component and path exist in the checked-out version
- whether the interface is exported, registered, documented, invoked, or otherwise supported
- required platform, feature, configuration, and state preconditions
- whether callers can provide the trigger under those conditions
- whether an upstream guard or downstream recovery prevents the claimed consequence

An unsupported internal path may make a candidate `not_applicable`; it is not automatically unreachable merely because it lacks documentation. Use exports, registrations, callers, build metadata, and tests as evidence.

## Counterevidence And Proof Gaps

Counterevidence is a repository fact that directly weakens or defeats the candidate, such as:

- a complete guard prevents the trigger from reaching the suspected fault
- the traced operation produces the intended result
- recovery contains the fault before the claimed observable consequence
- the path is absent or impossible in the checked-out supported configuration
- the cited contract shows the claimed behavior is intentional

Proof gaps are unknowns that block a conclusion, such as:

- unresolved dynamic dispatch or generated code
- unknown runtime configuration or feature state
- missing supported caller or interface evidence
- ambiguous intended behavior
- consequence depends on runtime semantics not settled by source
- unavailable dependencies, services, credentials, data, build tools, or platform

Setup failure is always a proof gap, never counterevidence. Do not convert missing runtime evidence into a static rejection.

## Decisive Static Proof

Use `static_proof` as the reproduction status only when all of these are evidenced:

- intended behavior is explicit enough to distinguish a bug from intended behavior
- the trigger is concrete
- the fault follows deterministically from the checked-out implementation
- the observable consequence follows from language, framework, or repository semantics without a material unresolved assumption
- the path is reachable through supported use
- no counterevidence defeats the path or consequence

If runtime execution could decide a disputed behavior, configuration, dispatch, timing, or consequence, static evidence is not decisive. Return the available evidence and proof gap to the calling workflow so it can defer or reproduce dynamically.

## Static Confidence

Calibrate confidence from evidence quality:

- `high`: complete intended-behavior, trigger, fault, consequence, and supported-reachability proof with exact references and no material unresolved conflict
- `medium`: strong static evidence with bounded uncertainty that does not change the calling workflow's disposition
- `low`: indirect evidence, incomplete tracing, ambiguous intent, or material unknowns

Static confirmation normally requires high confidence. Use proof gaps rather than inventing runtime, environment, interface, or intent facts.

## Output Ingredients

The calling skill decides the final schema and disposition. Return enough structured evidence for it to decide:

- concise rationale
- intended-behavior evidence
- trigger and preconditions
- fault and exact affected locations
- observable consequence
- supported-use boundary and reachable path
- source and state trace
- supporting evidence
- counterevidence
- proof gaps
- confidence and rationale
- whether the evidence is decisive static proof
- minimal next reproduction step when static evidence is not decisive
- regression-test condition when the candidate is statically confirmed

The regression-test condition must state the smallest supported setup and trigger, the intended result or invariant, the observable pre-fix failure, and the expected post-fix assertion.

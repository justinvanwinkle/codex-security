# Bug Validation Guidance

Use this reference to validate and reproduce candidate bugs without changing the target checkout.

## Preserve Candidate Instances

Validation inherits its scope and candidate set from the user, discovery output, or calling workflow. A direct request for one named bug covers only that bug unless the user supplies multiple instances or asks for expansion. A repository-wide or scoped workflow must close every supplied ledger row.

Validate each concrete candidate independently. A reproduction of a shared fault may support several callers, but each caller or instance still needs its own supported-use reachability check, affected location, evidence, and disposition. A safe sibling is counterevidence only for that sibling.

When discovery provides a broad family with several concrete operations, entrypoints, branches, helpers, or locations, create child closure rows before deciding them. Grouping the final explanation is acceptable only after every child resolves to `confirmed`, `rejected`, `not_applicable`, or `deferred`.

Preserve discovery identifiers, row order in compact mode, seed locations, affected locations, and source references. A neighboring bug does not close the supplied candidate.

## Required Proof Model

Evaluate these elements for every candidate:

1. Intended behavior: cite a specification, test, type or API contract, documented behavior, invariant, caller expectation, or consistent implementation pattern. A candidate cannot be confirmed solely because the implementation looks surprising.
2. Trigger: identify the minimal input, state, event order, configuration, or operation that activates the path.
3. Fault: identify the exact incorrect condition, transformation, state transition, operation, or missing guard.
4. Observable consequence: identify the wrong output, state, error, crash, hang, data loss, interoperability failure, or other externally detectable result.
5. Supported reachability: show how the trigger reaches the fault through an interface or use supported by the checked-out component.
6. Decisive proof: obtain a real reproduction, an existing attributable test failure, or decisive static proof.

All six are required for `confirmed`. Missing intended-behavior evidence or a material gap in trigger, fault, consequence, or reachability requires `deferred` unless direct evidence rejects or makes the candidate inapplicable.

## Source Tracing

Trace the narrowest complete path:

- start at the real entrypoint or supported package API
- identify where the trigger enters and how it is parsed, normalized, transformed, or stored
- inspect relevant guards, validation, state conditions, feature flags, and error handling
- identify the suspected fault at an exact path and line
- follow the result far enough to establish an observable consequence
- inspect callers, exports, registrations, generated clients, manifests, and configuration only as needed to prove supported reachability

Do not treat a string match, dependency presence, isolated helper, or partial call chain as proof. Do not assume that a public function is supported or that an internal function is unreachable; establish the boundary from repository evidence.

For repeated candidates using a shared helper, prove the helper behavior once when feasible, then trace each sibling from its own supported entrypoint to that helper and consequence. Stop adding runtime evidence to the representative case once it is decisive.

## Validation Methods

Prefer methods in this order when feasible and proportionate:

1. Real-interface reproduction through the actual HTTP, CLI, file, RPC, queue, plugin, UI, package, or other supported interface.
2. Existing focused test whose failure is directly attributable to the candidate.
3. Focused test or harness added only to a disposable copy in the scan artifact workspace.
4. Debug build, sanitizer, memory checker, race detector, or non-interactive debugger trace when it improves fault attribution.
5. Decisive static proof using `../../../references/static-finding-assessment.md`.

Use the smallest input and narrowest command that can settle the candidate. Prefer real implementations and realistic state over mocks or reimplementations. For a library, the exported package API is a real interface; for a parser, use an actual accepted file or byte stream; for a service, use its local request or message boundary when available.

An existing failing test counts only when its assertion expresses the intended behavior and the failure is caused by the candidate. Unrelated suite failures, flaky failures, and setup failures do not count.

Static proof is decisive only when repository evidence completely establishes intended behavior, trigger, fault, observable consequence, and supported reachability. If execution could materially change the conclusion rather than merely demonstrate it, static evidence is not decisive and the candidate remains `deferred`.

## Bounded Execution

Keep every command constrained by a specific test, package, target, file set, timeout, input, or attempt count. Avoid interactive editors, open-ended repository scans, unbounded fuzzing, and network access unless the candidate requires it and the scope permits it.

Run debuggers non-interactively. Examples:

```text
gdb -q -batch -ex run -ex bt -ex quit --args <program> <input>
lldb -b -o run -o bt -o quit -- <program> <input>
```

Do not stop a command solely because it takes time when logs, process state, resource use, or artifact timestamps show bounded progress. Do stop when its declared bound is reached or it cannot settle the candidate.

If setup fails, diagnose only far enough to identify the blocker and determine whether a narrower test, package API, targeted build, static trace, or disposable copy can proceed. Record setup failures under `proof_gaps`, not `counterevidence`. Do not reject a candidate because the environment is unavailable.

## Disposable Workspace

Never edit the target checkout during validation. Put all mutable work under the active validation artifact directory:

- disposable source copies
- generated files and build outputs
- added or adapted tests
- harnesses and crafted inputs
- logs, traces, and captured output

Run a test added in a disposable copy against the copied original implementation. Record the copy path, exact changes or patch, command, and result so the evidence is reviewable. Do not present a separately reimplemented version of the suspected logic as reproduction evidence.

Create artifact directories only when actual artifacts exist. Reference every retained artifact in the candidate output. A small reproduction note may accompany a non-obvious artifact, but compact mode must not create redundant narrative reports.

## Decision Checklist

Before assigning a disposition, answer:

- Is intended behavior evidenced?
- Is the trigger concrete and minimal?
- Is the fault exact and attributable?
- Is the consequence observable and caused by that fault?
- Is the path reachable in supported use?
- Is there a reproduction, existing attributable test failure, or decisive static proof?
- Is counterevidence resolved or accurately scoped?
- Are setup blockers and other unknowns recorded as proof gaps?
- For confirmation, is there a regression-test condition that fails before the fix and should pass after it?

Use dispositions consistently:

- `confirmed`: every required proof element is evidenced and `reproduction_status` is `reproduced`, `existing_test_failure`, or `static_proof`
- `rejected`: direct counterevidence defeats the claimed behavior
- `not_applicable`: the candidate is outside the checked-out code, declared scope, platform, version, feature, or supported-use boundary
- `deferred`: the candidate remains plausible but a material proof gap prevents confirmation or rejection

## Regression-Test Condition

Every confirmed candidate must define a regression-test condition containing:

- the smallest supported setup and trigger
- the intended result or invariant
- the observable pre-fix failure
- the expected post-fix assertion

The condition must distinguish the buggy case from a nearby valid case when feasible. It is a required validation output even when validation used static proof or an existing test. Validation does not edit the target checkout to add the test; test creation belongs in a disposable copy or a later fix phase.

## Evidence And Confidence

Evidence should include exact paths and lines, commands, inputs, expected behavior, actual behavior, exit status, relevant output, and artifact paths. Record enough environment or configuration detail to interpret the result. Separate observations from inferences.

Counterevidence is affirmative evidence that weakens or defeats the claim: a complete guard, a correct result under the valid trigger, an impossible path in supported use, or repository evidence that the claimed behavior is intended. Missing tools, dependencies, services, credentials, data, or build success are proof gaps, not counterevidence.

Calibrate confidence from the strongest evidence and its attribution:

- `high`: repeatable real-interface reproduction, directly attributable existing test failure, or complete decisive static proof with no material unresolved conflict
- `medium`: strong evidence with a bounded uncertainty that does not change the disposition
- `low`: indirect or incomplete evidence; confirmed candidates normally cannot be low confidence because material proof gaps require `deferred`

Do not assign confidence from the bug's impact or category. A dramatic symptom with weak attribution is weak evidence.

## Compact Record

Preserve every discovery field and add one `validation` object containing all of:

```json
{
  "method": "real-interface reproduction: <bounded command and method>",
  "reproduction_status": "reproduced",
  "confidence": "high",
  "confidence_rationale": "<evidence-based rationale>",
  "evidence": ["<concrete observation or source reference>"],
  "counterevidence": [],
  "proof_gaps": [],
  "artifact_paths": ["<path under the scan artifact workspace>"],
  "regression_test_condition": "<setup, trigger, and expected fixed behavior>",
  "disposition": "confirmed"
}
```

For non-confirmed candidates, set `reproduction_status` to `null`, allow `evidence` to be empty only when the disposition rationale is carried by `counterevidence` or `proof_gaps`, and omit `regression_test_condition`. Every compact row must contain every other listed field even when its list is empty.

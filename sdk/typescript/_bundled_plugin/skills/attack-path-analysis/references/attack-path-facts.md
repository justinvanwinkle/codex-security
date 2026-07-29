# Consequence Analysis Facts

Use this guidance after validation and before priority calibration. Gather the facts in structured form, then render them as readable bullets or short labeled paragraphs rather than dumping a schema object.

## Contract And Trigger

Record:

- the intended behavior and its evidence source
- the concrete triggering input, state, ordering, environment, or operation
- all necessary preconditions
- whether the trigger and preconditions occur in supported behavior
- direct evidence for triggerability

Distinguish a supported edge case from an undocumented misuse. A hypothetical caller violating an unevidenced precondition does not establish a bug.

## Execution Path

Trace the smallest complete causal path:

1. supported entry point or state
2. meaningful calls, transformations, scheduling decisions, or state transitions
3. root cause or missing transition
4. faulty operation
5. incorrect output, state, timing, resource effect, crash, or hang

Name the value or state carried at each step. Preserve exact trigger, contract, entrypoint, root-cause, faulty-operation, consequence, and concrete-implementation locations where available. Omit incidental helpers, but never skip a boundary needed to prove causation.

## Expected Versus Actual

State separately:

- expected result, state transition, error, timing, or resource behavior
- actual result or state
- observable evidence that distinguishes them

Do not treat unusual but contract-compliant behavior as a defect.

## Consequence

Record:

- concrete incorrect result or system effect
- affected users, jobs, records, requests, processes, or environments
- frequency under supported operation: `common`, `occasional`, `rare`, or `unknown`
- affected scope: `widespread`, `bounded`, or `single_case`
- recoverability: `irreversible`, `operator_action`, `user_action`, or `automatic`
- available workaround and its cost
- whether repeated occurrence compounds the effect

Unknown frequency does not increase priority. Separate the observed consequence from plausible but unproven secondary effects.

## Counterevidence

Identify the strongest evidence that suggests:

- the documented contract differs from the assumed contract
- the trigger is unsupported or unreachable
- a guard, rollback, retry, transaction, or caller repairs the fault
- the observed outcome has another cause
- the affected scope is narrower
- recovery is cheaper or more automatic than claimed

Explain why each item is or is not dispositive. Do not list weak objections merely to populate the field.

## Proof Gap

For a deferred decision, name the exact missing fact and the smallest action that would resolve it. Examples include a missing runtime fixture, unavailable platform-specific environment, unresolved compatibility promise, nondeterministic schedule, or absent workload measurement.

Use `null` for `proof_gap` only when the compact record contract permits it and no material gap remains. Never use vague text such as "more testing needed."

## Decision

- `confirmed`: contract, supported trigger, fault, causal path, and consequence are established.
- `rejected`: evidence disproves at least one required element.
- `deferred`: a concrete gap prevents confirmation or rejection.

A rejected candidate has no bug priority. A deferred candidate may carry a provisional priority only when the existing consequence evidence supports every priority dimension; the proof gap and `changeConditions` must make the uncertainty explicit. A confirmed candidate requires the complete priority object from `severity-policy.md`.

## Rendered Consequence Report

Carry forward:

- contract and trigger
- preconditions and triggerability
- numbered execution path
- expected-versus-actual behavior
- consequence, frequency, affected scope, recoverability, and workaround
- strongest counterevidence
- exact proof gap for deferred work
- final decision
- priority rationale and change conditions when priority is present

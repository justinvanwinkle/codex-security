---
name: attack-path-analysis
description: Use when Codex is already in the consequence-analysis phase of a bug scan or the user explicitly asks to trace a validated defect from its supported trigger through the faulty operation to its observable consequence and calibrate priority. Do not use as the primary trigger for a full PR, commit, branch, patch, or repository scan.
---

# Bug Consequence Analysis

## Objective

Turn validation-confirmed or validation-deferred candidates into explicit trigger-to-consequence records, affected-scope analysis, priority calibration, and a final `confirmed`, `rejected`, or `deferred` decision grounded in the repository behavior model.

## Artifact Resolution

The paths referenced by this skill are the default locations for this phase. If the user explicitly provides a different path for a required input or output, use that path instead. If a required input is missing, stop and ask for it.

Use the shared conventions in `../../references/scan-artifacts.md`. The per-scan `<context_dir>/behavior_model.md` is the source of truth for supported workflows, invariants, error semantics, compatibility requirements, and environment assumptions.

## Compact Standard-Scan Mode

When the standard bug-scan workflow invokes this skill in compact mode, load the behavior model and enriched `<discovery_dir>/candidate_ledger.jsonl`. Analyze every row whose validation disposition is `confirmed` or `deferred`, in original row order. Add exactly one nested `consequence_analysis` record to every row that enters the phase, using the contract in `../../references/scan-artifacts.md`.

Preserve every discovery and validation field. Rewrite the ledger atomically. The nested record replaces per-candidate consequence reports and receipts in compact mode. Triggerability, execution path, consequence, affected scope, counterevidence, proof gap, and priority remain separate reasoning steps even though their output is compact.

## Workflow

1. Load `<context_dir>/behavior_model.md` and the validated candidates. Both are required.
2. For each validation-confirmed or validation-deferred row, identify the contract evidence and the supported operation that can supply the trigger.
3. Establish triggerability from repository or runtime evidence:
   - exact input, state, ordering, environment, or operation
   - necessary preconditions
   - whether those preconditions occur in supported behavior
4. Trace the execution path from the trigger through meaningful calls, transformations, state transitions, or scheduling steps to the faulty operation and observable outcome.
5. State the actual consequence, affected users, jobs, records, requests, or processes, expected frequency, blast radius, recoverability, and available workaround.
6. Identify the strongest counterevidence against triggerability, causal attribution, consequence, and affected scope. Explain why it is or is not dispositive.
7. Apply `references/severity-policy.md` mechanically to create the schema-compatible priority object when the evidence supports one.
8. Set the phase decision:
   - `confirmed` when the contract, supported trigger, fault, consequence, and causal path are established
   - `rejected` when evidence disproves a required element
   - `deferred` when a concrete proof gap prevents either conclusion
9. In compact mode, atomically add one `consequence_analysis` record to every entering row. Outside compact mode, write the consequence report and append the candidate receipt at the paths in `../../references/scan-artifacts.md`.

## Consequence Checklist

- What intended behavior is established by tests, schemas, public API documentation, specifications, configuration, compatibility policy, or a repository invariant?
- What concrete supported input, state, ordering, environment, or operation triggers the defect?
- What preconditions are required, and how often do they occur under supported use?
- Which calls, transformations, state transitions, transactions, retries, cancellation paths, or resource operations carry execution to the fault?
- What should happen, what actually happens, and what observable result or state proves the difference?
- Which users, jobs, records, requests, processes, or environments are affected?
- Is the scope widespread, bounded, or a single case?
- Is recovery automatic, user-driven, operator-driven, or impossible?
- Is there a usable workaround?
- What is the strongest repository counterevidence, and does it defeat the contract, trigger, causal path, or consequence?

Use `references/attack-path-facts.md` for the structured facts and `references/severity-policy.md` for priority.

## Output Contract

In compact mode, every validation row with disposition `confirmed` or `deferred` receives exactly one `consequence_analysis` record. Do not also create a narrative report or receipt.

Outside compact mode, each analyzed candidate report includes:

- title and candidate identifiers
- exact locations, preserving trigger, contract, entrypoint, root cause, faulty operation, consequence, and concrete implementation roles
- contract and expected behavior
- triggerability and preconditions
- execution path
- expected-versus-actual behavior
- consequence and affected scope
- strongest counterevidence
- proof gap, if any
- priority record and change conditions when supported
- final consequence-analysis decision

## Hard Rules

- Analyze ordinary correctness, reliability, compatibility, performance, resource, lifecycle, integration, and state-consistency consequences. Do not introduce attacker, exploitability, trust-boundary, or security-control reasoning unless the same evidence independently establishes an ordinary bug consequence.
- Do not invent triggers, contracts, call paths, frequencies, or effects that the repository does not support.
- Suspicious code without an observable consequence is not a confirmed bug.
- Missing build or deployment evidence lowers confidence or creates a proof gap; it does not prove a candidate false.
- Keep exact instance identity and affected locations. Do not replace a validated root-cause or faulty-operation line with only a cleaner wrapper or neighboring same-family instance.
- Do not use one representative sibling to close another independently triggerable operation. Analyze the exact row or record an explicit rejection or proof gap for it.
- Every candidate entering this phase must receive closure. A missing `consequence_analysis` record prevents complete coverage.
- Keep consequence analysis and priority calibration separate. Set the facts first, then apply the priority policy.
- Only a `confirmed` validation disposition plus a `confirmed` consequence-analysis decision can become a canonical finding.
- Preserve discovery fields, validation fields, candidate coverage, row order, and deep-scan traceability throughout enrichment.

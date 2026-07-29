---
name: fix-finding
description: Use when the user explicitly asks to fix and verify a validated or plausible bug. Do not use as the primary trigger for full PR, commit, branch, patch, or repository scans.
---

# Fix Bug

## Objective

Turn a current bug report into the smallest repository-native patch that restores intended behavior. Establish the intended behavior, concrete trigger, implementation fault, and observable consequence before changing code. Reproduce the bug first with a focused failing regression test, make the smallest complete fix, then rerun that exact test plus controls and relevant repository checks.

Return exactly one outcome:

- `fixed`: the regression test failed before the patch, passes after it, relevant controls and checks pass, and no material proof gap remains
- `no_change`: repository evidence and a focused test or reproduction show the current code already has the intended behavior
- `blocked`: the bug, intended behavior, required patch, or verification cannot be established without a material unresolved dependency or product decision

Do not patch speculative adjacent behavior. If the report does not match the current checkout, return `no_change` when evidence disproves it and `blocked` when a material proof gap remains.

## Bug Contract

Before editing, establish from repository evidence:

- intended behavior from tests, specifications, API contracts, documentation, callers, types, invariants, or consistent neighboring behavior
- the smallest concrete trigger and required state or preconditions
- the exact implementation fault and source location
- the observable incorrect consequence
- supported behavior, APIs, error semantics, and compatibility constraints that must remain unchanged
- the nearest relevant implementation, helper, and test precedents

Inspect the current repository to fill gaps. Ask the user only when a material behavior or compatibility decision cannot be resolved from repository evidence.

## Workflow

1. Establish and scope the bug.
   - Read repository instructions and the smallest relevant implementation and test path.
   - Trace the concrete trigger through the implementation fault to the observable consequence.
   - Establish intended behavior and the controls that must continue to work.
   - If the report is disproved, add or run the narrowest focused test that demonstrates current correct behavior and return `no_change`.
   - If intended behavior or reachability remains materially unknown after bounded investigation, return `blocked` and name the proof gap.
2. Reproduce before implementation.
   - Add the smallest focused regression test that exercises the real implementation and asserts intended behavior.
   - Run the exact narrow test command and observe the new test fail for the reported reason before editing production code.
   - Add or identify at least one nearby control that differs by one relevant condition and should continue to pass.
   - If a repository test cannot safely or realistically reproduce the bug, do not silently substitute inspection for proof. Return `blocked` with the exact missing setup unless an existing attributable failing regression test already supplies the required red state.
3. Implement the smallest complete fix.
   - Change only the code necessary to correct the established fault and satisfy the regression test.
   - Prefer existing repository helpers and conventions. Preserve supported APIs, inputs, outputs, errors, state transitions, and compatibility unless the bug contract requires a specific change.
   - Do not refactor unrelated code, repair sibling bugs, or add speculative hardening.
4. Verify in order.
   - Rerun the exact regression-test command that failed before the patch and record its result.
   - Run the identified controls and confirm supported neighboring behavior remains intact.
   - Run relevant formatter, type, lint, build, package, and focused or owning-suite checks according to repository instructions.
   - Inspect the final diff for unrelated changes and confirm the test would fail again without the production fix when practical.
   - A relevant unavailable or failing check leaves the outcome `blocked`; do not call the patch fixed based only on inspection.
5. Report `fixed`, `no_change`, or `blocked` with exact commands, results, changed files, and proof gaps.

## Workbench Remediation Stages

When a workbench request includes a scan ID, occurrence ID, remediation request ID, action token, and expected version, follow only the requested remediation stage. The stage boundary changes when code may be written, but it does not weaken the bug contract or reproduction and verification requirements above.

- **Generate**: Keep the selected target checkout unchanged. Use an isolated worktree or temporary copy to add the failing regression test, observe the failure, develop the fix, and verify it. Write one canonical unified diff containing the complete source and regression-test change, then record `generated` or `failed` using the supplied workbench identity.
- **Apply**: Verify the recorded base revision and patch digest, then apply exactly that patch to the selected working tree without unrelated edits. Record `applied` or `failed`. Do not verify or close the finding in this stage.
- **Verify**: Do not modify source. Rerun the recorded regression test, controls, and relevant repository checks against the applied patch. Record `verified` only when all required checks pass; preserve exact commands and results in the verification summary. Otherwise record `failed` and state the failing check or proof gap. Do not close the finding.

When a parent thread delegates a remediation stage, the worker owns that stage through its terminal workbench update. The parent remains an orchestrator and must not duplicate the worker's edits or treat a chat response as completion.

## Outcome and Output Contract

In the final response, include:

- outcome: `fixed`, `no_change`, or `blocked`
- intended behavior, trigger, implementation fault, and observable consequence
- the selected patch and why it was the smallest complete repository-native fix, or the unresolved decision when blocked
- files changed
- the focused regression test and control coverage added or used
- the exact pre-fix failing command and observed failure, unless the outcome is `no_change`
- every verification command and its pass, fail, or unknown result
- proof gaps and remaining uncertainty, including skipped relevant checks

If using a scan artifact directory, resolve it using `../../references/scan-artifacts.md`, then write a visible report to the fix report path. If there is no existing scan directory, a final chat summary is sufficient unless the user asks for a file.

## Hard Rules

- Do not edit production code until a focused regression test has failed for the expected bug consequence. An existing attributable failing test may satisfy this requirement.
- Do not report `fixed` until the exact regression command, controls, and every relevant repository check pass. An unavailable relevant check makes the outcome `blocked`.
- Do not rely only on code inspection when a focused test can settle behavior.
- Do not broaden the patch into unrelated cleanup, sibling bugs, speculative hardening, or architectural redesign.
- Do not remove user changes or unrelated local modifications.
- Do not weaken or rewrite a correct regression assertion to make tests pass. Fix the implementation.
- Do not hide proof gaps. State exactly which command, setup, behavior decision, or evidence is missing.

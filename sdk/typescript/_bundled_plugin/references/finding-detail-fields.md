# Rich Bug Detail Fields

For every confirmed bug in `findings.json`, preserve the behavior contract, reproduction evidence, causal source trace, consequence, and exact locations that prove it. The workspace renders canonical fields directly; it does not recover missing analysis from `report.md` or read source files after the scan.

## Writing Rules

- Wrap API names, commands, functions, types, fields, parameters, configuration keys, literal identifiers, and short expressions in backticks.
- Keep source code out of prose. Put snippets in `codeEvidence[].code` and reference them by stable id.
- Give each code-evidence item a concise `label`, exact source location, smallest useful snippet, optional language and role, and an `explanation` connecting the shown value or state to the next call or transition.
- Root cause is a source-backed causal walkthrough, not a verdict. Start at the supported trigger or decoded input, follow meaningful transformations and state transitions, then show the violated invariant, faulty operation, and observable consequence.
- Order `rootCause.evidenceRefs` from trigger to consequence. Put a `contract` comparison after the faulty execution path when it is supporting context rather than an executed step.
- Use canonical location roles only: `trigger`, `contract`, `entrypoint`, `root_cause`, `faulty_operation`, `consequence`, `concrete_implementation`, and `evidence`. Put `root_cause` first when known.
- Reproduction must establish expected-versus-actual behavior through a focused test, attributable existing failure, real interface, checker output, or deterministic static proof.
- Populate only evidence-backed fields. Unresolved contract, triggerability, or consequence belongs in deferred coverage rather than a low-confidence finding.
- CWE is optional interoperability metadata. Omit it when unsupported, and never use it to determine priority.

## Decision-Focused Projection

Preserve the fields a software engineer needs to reproduce, understand, prioritize, and fix the bug:

- `behavior.trigger`, `behavior.preconditions`, `behavior.expected`, `behavior.actual`, and `behavior.consequence`
- `reproduction.status`, method, command and exit code when present, evidence, counterevidence, proof gaps, and artifact references
- `rootCause.summary` and ordered evidence references
- priority dimensions, rationale, and `changeConditions`
- taxonomy category, optional tags, and optional CWE metadata
- minimal remediation and concrete `regressionTests`
- optional preventive controls when they directly prevent recurrence

Keep long command output, generated tests, fixtures, logs, profiler captures, and full demonstrations in scan-local reproduction artifacts or the optional bug write-up. Reference artifacts through `reproduction.artifactRefs`; do not paste them into canonical prose.

The workspace Evidence section is an artifact navigator. When `writeup.reportPath` exists, it lists that verified scan-local bug report and regular files below its sibling `reproduction/` directory. Do not add unvalidated paths merely for display.

## Structured Example

```json
{
  "ruleId": "incorrect-result.pagination-offset",
  "title": "One-based pagination skips the first page of results",
  "summary": "The offset calculation treats a documented one-based page number as zero-based, so page-one requests return the second page.",
  "priority": {
    "level": "p2",
    "impact": "moderate",
    "frequency": "common",
    "scope": "bounded",
    "recoverability": "user_action",
    "rationale": "Affected list requests omit the first page, but callers can retrieve it with a practical request workaround.",
    "changeConditions": "Raise to p1 if omitted records drive irreversible decisions or no workaround is available."
  },
  "taxonomy": {
    "category": "incorrect-result",
    "tags": ["pagination", "off-by-one"]
  },
  "behavior": {
    "trigger": "Request page 1 with a positive page size.",
    "preconditions": [
      "The result set contains more records than one page.",
      "The caller uses the documented one-based page number."
    ],
    "expected": "Page 1 starts at offset 0 and returns the first page.",
    "actual": "Page 1 starts at offset pageSize and returns the second page.",
    "consequence": "Users omit the first page from the displayed result set."
  },
  "locations": [
    {
      "path": "src/pagination.ts",
      "startLine": 27,
      "endLine": 27,
      "role": "root_cause"
    },
    {
      "path": "src/pagination.test.ts",
      "startLine": 41,
      "endLine": 48,
      "role": "contract"
    }
  ],
  "codeEvidence": [
    {
      "id": "pagination-offset",
      "label": "One-based page used as zero-based multiplier",
      "path": "src/pagination.ts",
      "startLine": 27,
      "endLine": 27,
      "language": "typescript",
      "role": "root_cause",
      "code": "const offset = page * pageSize;",
      "explanation": "The public page number starts at 1, but the offset calculation does not subtract 1 before multiplying."
    },
    {
      "id": "page-one-contract",
      "label": "Page one must return the first records",
      "path": "src/pagination.test.ts",
      "startLine": 41,
      "endLine": 48,
      "language": "typescript",
      "role": "contract",
      "code": "expect(page(1, 10)).toEqual(records.slice(0, 10));",
      "explanation": "The focused test encodes the one-based API contract and distinguishes the expected first page from the actual second page."
    }
  ],
  "rootCause": {
    "summary": "The offset formula uses a one-based public page number as a zero-based page index.",
    "evidenceRefs": ["pagination-offset", "page-one-contract"]
  },
  "reproduction": {
    "status": "reproduced",
    "method": "Focused unit test with a two-page result set",
    "command": "pnpm test -- pagination.test.ts",
    "exitCode": 1,
    "evidence": [
      "Requesting page 1 returned records 11 through 20 instead of records 1 through 10."
    ],
    "counterevidence": [],
    "proofGaps": [],
    "artifactRefs": [
      "artifacts/validation/candidate-1/pagination-test-output.txt"
    ]
  },
  "remediation": "Calculate the offset as (page - 1) * pageSize after validating that page is at least 1.",
  "regressionTests": [
    "Page 1 starts at offset 0 and returns the first page.",
    "Page 2 starts at pageSize without skipping or repeating records."
  ]
}
```

`rootCause.code` and `rootCause.language` remain supported for producers that can provide only one snippet. New producers should use the shared `codeEvidence` catalog so the same exact source supports root cause, behavior, and reproduction without copying snippets into multiple fields.

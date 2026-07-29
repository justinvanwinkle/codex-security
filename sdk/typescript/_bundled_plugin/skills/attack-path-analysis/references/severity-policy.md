# Priority Policy

Use this policy only after triggerability, execution path, consequence, affected scope, counterevidence, and proof gaps are established. Priority measures demonstrated bug impact, not code complexity, scanner confidence, category labels, or the visual severity of the faulty code.

## Priority Object

For every confirmed bug, emit this object with exactly the schema field names and enum values:

```json
{
  "level": "p0|p1|p2|p3",
  "impact": "catastrophic|major|moderate|minor",
  "frequency": "common|occasional|rare|unknown",
  "scope": "widespread|bounded|single_case",
  "recoverability": "irreversible|operator_action|user_action|automatic",
  "rationale": "Evidence-based explanation of the selected priority.",
  "changeConditions": "Specific evidence or conditions that would raise or lower priority."
}
```

Do not use uppercase priority labels, numeric priority values, security severity labels, alternative property names, or additional enum values. CWE is optional taxonomy metadata and never determines priority.

Rejected candidates do not receive priority. Deferred candidates receive a provisional priority only when every priority dimension is evidence-backed; otherwise omit priority and state the exact `proof_gap`.

## Priority Levels

### `p0`

Use only for directly demonstrated catastrophic impact with broad scope or irreversibility, such as:

- broad production outage of a critical system with no viable recovery path
- irreversible widespread data loss or corruption
- a critical system that cannot recover without unacceptable loss

`p0` requires direct evidence. A theoretical worst case, unknown frequency, scary category, or long chain of assumptions does not qualify.

### `p1`

Use for major failures requiring prompt correction, such as:

- a core workflow consistently fails for a meaningful population
- material loss or corruption with costly recovery
- repeated crashes, hangs, or deadlocks in supported operation
- materially wrong decisions or state transitions with broad or consequential effects

### `p2`

Use for meaningful but bounded incorrect behavior or material resource impact when a usable workaround or recovery path exists.

### `p3`

Use for minor or rare incorrect behavior with low-cost recovery, automatic recovery, or narrowly contained effect.

## Dimension Guidance

### Impact

- `catastrophic`: widespread irreversible loss, unrecoverable critical-system failure, or equivalent demonstrated impact
- `major`: core workflow failure, material loss or corruption, repeated crash or hang, or major incorrect decision
- `moderate`: meaningful bounded incorrect behavior or material resource cost
- `minor`: limited incorrect behavior with low operational or user cost

### Frequency

- `common`: ordinary supported operation frequently meets the trigger
- `occasional`: supported operation meets the trigger under recurring but non-default conditions
- `rare`: unusual supported state, ordering, or edge input is required
- `unknown`: evidence does not establish occurrence rate

Unknown frequency does not raise priority.

### Scope

- `widespread`: many users, records, jobs, requests, processes, or environments can be affected by one occurrence or routine repetition
- `bounded`: the effect is constrained to a subsystem, cohort, batch, tenant, workflow, or recoverable set
- `single_case`: one request, record, job, process, or user action is affected at a time

### Recoverability

- `irreversible`: the original state or lost result cannot be restored
- `operator_action`: recovery requires administrative or operational intervention
- `user_action`: the affected user can retry, correct input, or use a practical workaround
- `automatic`: the system recovers without human action

## Mechanical Calibration

1. Reject the candidate if contract, supported trigger, fault, causal path, or consequence is disproved.
2. Defer the candidate if one of those required elements remains unresolved.
3. For a confirmed candidate, assign impact, frequency, scope, and recoverability from evidence.
4. Select the highest priority whose required demonstrated impact is fully satisfied:
   - `p0`: catastrophic and either widespread or irreversible
   - `p1`: major core-workflow, loss/corruption, repeated availability, or decision impact
   - `p2`: moderate bounded impact with a usable recovery or workaround
   - `p3`: minor or rare impact with low-cost recovery
5. Write a rationale that connects the dimensions to the observed result. Do not restate the label.
6. Write `changeConditions` naming concrete evidence that would raise or lower the priority, such as broader affected scope, irreversible state loss, measured frequency, automatic recovery, or a newly verified workaround.

Do not inflate priority because the bug is easy to trigger if its effect is minor. Do not suppress a confirmed bug because its impact is low; use `p3`. Do not assign a finding priority to rejected evidence.

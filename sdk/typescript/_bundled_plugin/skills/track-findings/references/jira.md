# Jira Issues

Use this reference only when the destination is `jira`.

## Contract

- Track one validated canonical bug or an explicitly selected batch of up to 25. Use one Jira Cloud issue per bug.
- Use only the native [$atlassian](app://connector_692de805e3ec8191834719067174a384) app. Reuse needs read access. Create and update need read and write access. Stop if the app is unavailable, disconnected, cannot read the destination, or cannot perform the approved mutation.
- Pin one authenticated Atlassian identity, site and `cloudId`, project key, and issue type from duplicate checks through readback. Use the same destination and issue type for every item in a batch.
- Determine the issue audience from live project information and user confirmation. Do not assume all bugs require private handling, but do not include content unsuitable for the confirmed audience.
- Never create or update an issue until the user has reviewed and approved its exact content and metadata.

Do not use the legacy Jira connector, Jira Data Center, Jira Service Management request workflows, CLI tools, direct REST, browser automation, or Computer Use.

## Destination And Fields

Call the Rovo tools in this order:

1. Resolve the exact site with `getAccessibleAtlassianResources` and the current identity with `atlassianUserInfo`.
2. Confirm the project permits the intended operation with `getVisibleJiraProjects`: `create` for a create, `edit` for an update, or `browse` for reuse.
3. Resolve the selected issue type with `getJiraProjectIssueTypesMetadata`.
4. Fetch its current fields with `getJiraIssueTypeMetaWithFields`.

Select the site, project, and issue type from an explicit current choice or one unambiguous live result. Stop on ambiguity. Fetch every page when results are paginated. For a batch, confirm every operation required by its proposed `create`, `update`, or `reuse` outcomes and keep the destination pinned.

Build each create payload with:

- `cloudId`, `projectKey`, `issueTypeName`, `summary`, and a Markdown `description`
- optional top-level `assignee_account_id` and `parent`
- optional `additional_fields` for priority, components, labels, and custom fields

Include every field required by live metadata. Use an optional field only after verifying its key or ID and value live and receiving user approval. Never guess a custom field ID, infer an assignee, invent an idempotency label, or map canonical priority or confidence to Jira priority automatically. Preserve canonical priority and confidence in the description. A Jira priority field may be set only when live destination policy or the user provides an explicit approved mapping.

Use the exact issue structure from the main skill. The description must include:

- labeled canonical bug ID and primary fingerprint
- canonical priority level, rationale, change conditions, confidence level, and confidence rationale
- trigger, preconditions, expected behavior, actual behavior, and consequence
- reproduction status, method, decisive evidence, and available command, exit code, counterevidence, proof gaps, and artifact references when applicable
- source-backed root cause
- remediation
- every regression test
- every canonical role-aware location, with verified commit-pinned links only when allowed by the main skill

Do not invent missing facts or substitute provider content for canonical scan content.

## Duplicates And External Links

For every selected bug, use `searchJiraIssuesUsingJql`. Scope all searches to the pinned project. Search the exact canonical bug ID and primary fingerprint separately, paginate with `nextPageToken`, and search all statuses. Escape scan-derived values as JQL data. Do not combine bindings from several bugs in one query or print unrelated descriptions.

JQL tokenization does not prove an exact match. Read every plausible candidate with `getJiraIssue`. Compare labeled bindings, affected operation, trigger, actual behavior, root cause, and source context. Missing bindings alone do not prove a distinct bug.

- `create`: both searches are complete and no reviewed issue represents the same bug
- `reuse`: one issue carries both exact bindings and its approved content is current
- `update`: one issue represents the same bug and the exact proposed field changes have been previewed
- `blocked`: candidates are unreadable, bindings point to different or multiple issues, or semantic ambiguity remains

The canonical Jira issue URL is the bug's external tracking link. Reuse a verified existing issue instead of creating another link. Keep that mutable URL outside the sealed scan bundle and report it only after exact readback.

An update may change only approved fields. Preserve unowned fields. Do not transition the issue or add a comment as part of tracking.

## Preview, Write, And Verify

Before any mutation, preview:

- authenticated identity
- site URL and `cloudId`
- project key, issue type, and confirmed audience
- source status and every proposed source link
- duplicate outcome and any selected existing issue
- exact summary and Markdown description
- every additional field, assignee, or parent

For a batch, show every item in execution order and get one explicit approval covering that exact list.

Immediately before each create, update, or reuse, rerun source validation with that bug's exact ID. Recheck identity, site, intended-operation access, project, issue type metadata, audience, source links, and both duplicate searches. If anything changes, preview again.

Process a batch serially in its approved order. For each `create`, call `createJiraIssue` exactly once. For each `update`, call `editJiraIssue` exactly once with only the approved fields. Never retry when a mutation may have succeeded. If a create does not return exactly one issue key, repeat both binding searches and stop as uncertain.

Read the resulting key with `getJiraIssue` before continuing. Verify the site, project, issue type, summary, every required body section, both bindings, source context, locations, and approved metadata. Jira may return rendered content or a document; compare text, structure, and links semantically rather than requiring byte-identical Markdown. Stop the batch on the first failed or uncertain result. Construct and report the canonical site URL only after readback passes.

If a batch stops early, reconstruct completed items from exact provider readback and binding searches. Rerun source and duplicate checks, then preview the remaining items again before resuming.

## Non-Goals

Do not add comments, transition issues, log work, attach files, or link Jira issues. Do not manage watchers, create projects or users, change project settings, or perform Jira Service Management request actions. Do not use one approved item as permission for another mutation or an unpreviewed bug.

# GitHub Issues

This temporary filename is retained for compatibility. This reference defines the `github-issue` destination only. Create ordinary GitHub issues for canonical bugs. Do not create GitHub security advisories for ordinary bugs.

## Contract

- Track one validated canonical bug or an explicitly selected batch of up to 25. Use one GitHub issue per bug.
- Prefer the native GitHub app. Authenticated `gh` is allowed only after the user explicitly selects its current identity, hostname, and exact repository.
- Pin one transport, identity, hostname, and repository from duplicate checks through readback. Do not combine app observations with CLI writes.
- Verify the live repository identity, visibility, viewer permission, and issue availability. Determine the actual issue audience instead of assuming all bugs are confidential.
- Never create or update an issue until the user has reviewed and approved its exact title, body, and metadata. No issue is published automatically.

If the selected content includes credentials, private source links, customer data, or other information unsuitable for the repository audience, omit it or stop and ask for a suitable destination. Creating an issue in a public repository requires an explicit repository choice and approval of the exact public payload.

Do not use the security-advisory API, browser automation, Computer Use, direct HTTP, or copied search results. Do not create repositories, alter repository settings, change app access, push source, or bypass repository or organization policy.

## Destination And Metadata

Resolve the exact repository from an explicit current choice or an unambiguous canonical remote in the sealed target. Verify it live. Never infer a destination from a display name or local directory name.

For CLI mode:

1. Run `gh --version`.
2. Run `gh auth status --hostname <host>`.
3. Run `GH_HOST=<host> gh repo view <host>/<owner>/<repo>` and verify canonical identity, visibility, viewer permission, and issue availability.
4. Use the same host-pinned identity and repository for searches, mutation, and readback.

Stop on authentication warnings, host mismatch, insufficient permission, disabled issues, missing metadata, or ambiguity. Shell-quote repository locators, search queries, titles, label names, milestone names, assignees, and file paths. Never concatenate scan content into shell source or use `eval`.

Inspect only enough live state to follow repository conventions, typically three to five similar bug issues. Labels, milestones, projects, issue types, and assignees are optional. Include them only when their exact live values and intended meanings are verified and the user approves them. Do not infer an assignee or map canonical priority or confidence to a GitHub label automatically.

Use the exact issue structure from the main skill. The body must include:

- labeled canonical bug ID and primary fingerprint
- canonical priority level, rationale, change conditions, confidence level, and confidence rationale
- trigger, preconditions, expected behavior, actual behavior, and consequence
- reproduction status, method, decisive evidence, and available command, exit code, counterevidence, proof gaps, and artifact references when applicable
- source-backed root cause
- remediation
- every regression test
- every canonical role-aware location, with verified commit-pinned links only when allowed by the main skill

Do not invent missing facts or substitute issue content for canonical scan content.

## Duplicates And External Links

For every selected bug, search the exact repository for the canonical bug ID and primary fingerprint separately. Include open and closed issues and exclude pull requests. Fetch every result page. In CLI mode, use host-pinned `gh issue list` or `gh search issues` queries scoped to the exact repository, then read plausible candidates with host-pinned `gh issue view --json`.

Search tokenization does not prove an exact match. Compare labeled bindings, affected operation, trigger, actual behavior, root cause, and source context. Missing bindings alone do not prove a distinct bug.

- `create`: both searches are complete and no reviewed issue represents the same bug
- `reuse`: one issue carries both exact bindings and its approved content is current
- `update`: one issue represents the same bug and the exact proposed changes have been previewed
- `blocked`: candidates are unreadable, bindings point to different or multiple issues, or semantic ambiguity remains

The canonical GitHub issue URL is the bug's external tracking link. Reuse a verified existing issue instead of creating another link. Keep that mutable URL outside the sealed scan bundle and report it only after exact readback.

An update may change only approved fields. Preserve unowned metadata. Do not close, reopen, lock, transfer, pin, delete, or comment on the issue as part of tracking.

## Preview, Write, And Verify

Before any mutation, preview:

- transport, authenticated identity, and hostname
- exact repository and live visibility
- source status and every proposed source link
- duplicate outcome and any selected existing issue
- exact title and Markdown body
- every label, milestone, assignee, project, or issue type

For a batch, show every item in execution order and get one explicit approval covering that exact list.

Immediately before each create, update, or reuse, rerun source validation with that bug's exact ID. Recheck auth, repository identity, visibility, permission, issue availability, source links, and both duplicate searches. If anything changes, preview again.

Process a batch serially in its approved order. In CLI mode, write the exact approved body to a mode-`0600` temporary file outside the repository and scan directory. Arrange cleanup before mutation, never print the file contents, and pass it to exactly one host-pinned `gh issue create` or `gh issue edit`. Never retry when a mutation may have succeeded. If the command does not return exactly one issue identity, repeat both binding searches and stop as uncertain.

Read the resulting issue through the same transport before continuing. In CLI mode, use host-pinned `gh issue view --json`. Verify repository, title, every required body section, both bindings, source context, locations, and approved metadata. Stop the batch on the first failed or uncertain result. Report the canonical issue URL only after readback passes.

If a batch stops early, reconstruct completed items from exact provider readback and binding searches. Rerun source and duplicate checks, then preview the remaining items again before resuming.

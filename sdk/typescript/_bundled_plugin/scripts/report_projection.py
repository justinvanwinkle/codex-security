"""Project canonical Codex Bugs scan JSON into the standard reports."""

from __future__ import annotations

import argparse
import importlib.util
import re
from collections import Counter
from pathlib import Path
from types import ModuleType
from typing import Any

PRIORITY_ORDER = {"p0": 0, "p1": 1, "p2": 2, "p3": 3}
CONFIDENCE_ORDER = {"high": 0, "medium": 1, "low": 2}
REPORTABLE_PRIORITIES = set(PRIORITY_ORDER)
DISPOSITION_LABELS = {
    "reported": "Reported",
    "no_issue_found": "No issue found",
    "rejected": "Rejected",
    "not_applicable": "Not applicable",
    "needs_follow_up": "Needs follow-up",
}
WRITEUP_REPORT_PATH_RE = re.compile(r"^findings/([a-z0-9][a-z0-9._-]*)/\1\.md$")


class ReportProjectionError(ValueError):
    """Raised when a canonical scan cannot be projected into a valid report."""


def _load_script(name: str) -> ModuleType:
    path = Path(__file__).resolve().parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"codex_bugs_{name}", path)
    if spec is None or spec.loader is None:
        raise ReportProjectionError(f"could not load report helper: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _text(value: Any, fallback: str) -> str:
    candidate = value if isinstance(value, str) and value.strip() else fallback
    normalized = " ".join(candidate.split())
    if not normalized:
        return ""
    if re.match(r"^(?:#{1,6}\s|[-*+]\s|>\s|```|\d+\.\s|\|)", normalized):
        normalized = f"Text: {normalized}"
    rendered: list[str] = []
    cursor = 0
    for match in re.finditer(r"(?<!`)`([^`\n]+)`(?!`)", normalized):
        rendered.append(_escape_markdown_text(normalized[cursor : match.start()]))
        rendered.append(f"`{match.group(1)}`")
        cursor = match.end()
    rendered.append(_escape_markdown_text(normalized[cursor:]))
    return "".join(rendered)


def _escape_markdown_text(value: str) -> str:
    return re.sub(r"([\\`*\[\]<>])", r"\\\1", value)


def _strings(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    normalized: list[str] = []
    for item in value:
        text = _text(item, "")
        if text:
            normalized.append(text)
    return normalized


def _cell(value: Any) -> str:
    return _text(value, "none").replace("|", "\\|").replace("\n", "<br>")


def _link_label(value: Any, fallback: str) -> str:
    return _cell(value) or _cell(fallback)


def _deep_report_id(finding: dict[str, Any]) -> str:
    extensions = finding.get("extensions")
    if isinstance(extensions, dict):
        report_id = extensions.get("reportId")
        if isinstance(report_id, str) and report_id.strip():
            return report_id
        ledger_row_id = extensions.get("ledgerRowId")
        if isinstance(ledger_row_id, str) and ledger_row_id.strip():
            return ledger_row_id
    identity = finding.get("identity")
    if isinstance(identity, dict):
        instance = identity.get("instance")
        if isinstance(instance, str) and instance.strip():
            return instance
    occurrence_id = finding.get("occurrenceId")
    return (
        occurrence_id
        if isinstance(occurrence_id, str) and occurrence_id.strip()
        else "Unidentified report"
    )


def _deep_candidate_id(finding: dict[str, Any]) -> str:
    extensions = finding.get("extensions")
    if isinstance(extensions, dict):
        candidate_id = extensions.get("candidateId")
        if isinstance(candidate_id, str) and candidate_id.strip():
            return candidate_id
    return _deep_report_id(finding)


def _has_deep_child_metadata(finding: dict[str, Any]) -> bool:
    extensions = finding.get("extensions")
    if not isinstance(extensions, dict):
        return False
    return any(
        isinstance(extensions.get(field), str) and extensions[field].strip()
        for field in ("candidateId", "reportId")
    )


def _uses_deep_presentation(
    coverage: dict[str, Any], findings: list[dict[str, Any]]
) -> bool:
    if coverage.get("mode") == "deep_repository":
        return True
    if coverage.get("mode") != "scoped_path":
        return False
    # Scoped deep scans can arrive as scoped_path artifacts. The child ids are
    # the stable deep-scan signal; ordinary scoped scans do not emit them.
    return any(_has_deep_child_metadata(finding) for finding in findings)


def _deep_title_parts(finding: dict[str, Any]) -> tuple[str, str | None]:
    title = finding.get("title")
    if not isinstance(title, str):
        return "Untitled bug", None
    normalized = " ".join(title.split())
    match = re.fullmatch(r"(.+?)\s+\[([^\[\]\n]+)\]", normalized)
    if match is None:
        return normalized, None
    annotation = match.group(2)
    extensions = finding.get("extensions")
    recognized_ids = [_deep_report_id(finding)]
    if isinstance(extensions, dict):
        ledger_row_id = extensions.get("ledgerRowId")
        if isinstance(ledger_row_id, str) and ledger_row_id.strip():
            recognized_ids.append(ledger_row_id)
    if any(
        annotation == report_id or annotation.startswith(f"{report_id};")
        for report_id in recognized_ids
    ):
        return match.group(1), annotation
    return normalized, None


def _deep_finding_title(finding: dict[str, Any]) -> str:
    return _deep_title_parts(finding)[0]


def _deep_finding_groups(
    findings: list[dict[str, Any]], writeup_paths: list[str | None]
) -> list[list[tuple[int, dict[str, Any], str | None]]]:
    groups: dict[str, list[tuple[int, dict[str, Any], str | None]]] = {}
    for number, (finding, report_path) in enumerate(
        zip(findings, writeup_paths, strict=True), 1
    ):
        groups.setdefault(_deep_candidate_id(finding), []).append(
            (number, finding, report_path)
        )
    return list(groups.values())


def _deep_group_titles(group: list[tuple[int, dict[str, Any], str | None]]) -> str:
    titles: list[str] = []
    for _, finding, _ in group:
        title = _cell(_deep_finding_title(finding))
        if title not in titles:
            titles.append(title)
    return "<br>".join(titles)


def _deep_group_levels(
    group: list[tuple[int, dict[str, Any], str | None]],
    field: str,
    order: dict[str, int],
) -> str:
    levels = {finding[field]["level"] for _, finding, _ in group}
    return "<br>".join(sorted(levels, key=lambda level: order.get(level, len(order))))


def _deep_group_report_labels(
    group: list[tuple[int, dict[str, Any], str | None]],
) -> list[str]:
    report_ids = [_deep_report_id(finding) for _, finding, _ in group]
    report_id_counts = Counter(report_ids)
    labels = [
        (
            _deep_title_parts(finding)[1]
            if report_id_counts[report_id] > 1
            else report_id
        )
        or report_id
        for report_id, (_, finding, _) in zip(report_ids, group, strict=True)
    ]
    label_counts = Counter(labels)
    return [
        (
            finding.get("identity", {}).get("instance")
            if label_counts[label] > 1 and isinstance(finding.get("identity"), dict)
            else label
        )
        or _deep_report_id(finding)
        for label, (_, finding, _) in zip(labels, group, strict=True)
    ]


def _deep_group_report_links(
    group: list[tuple[int, dict[str, Any], str | None]],
) -> str:
    labels = _deep_group_report_labels(group)
    return "<br>".join(
        f"[{_link_label(label, 'Unidentified report')}](#finding-{number})"
        for label, (number, _, _) in zip(labels, group, strict=True)
    )


def _deep_group_writeup_links(
    group: list[tuple[int, dict[str, Any], str | None]],
) -> str:
    labels = _deep_group_report_labels(group)
    links: list[str] = []
    for label, (_, _, report_path) in zip(labels, group, strict=True):
        report_id = _link_label(label, "Unidentified report")
        links.append(
            f"[Open {report_id}]({report_path})"
            if report_path
            else f"{report_id}: inline below"
        )
    return "<br>".join(links)


def _writeup_report_path(finding: dict[str, Any]) -> str | None:
    writeup = finding.get("writeup")
    if writeup is None:
        return None
    if not isinstance(writeup, dict):
        raise ReportProjectionError("finding writeup must be an object")
    report_path = writeup.get("reportPath")
    if not isinstance(report_path, str) or not WRITEUP_REPORT_PATH_RE.fullmatch(
        report_path
    ):
        raise ReportProjectionError("finding writeup has an invalid reportPath")
    return report_path


def _reliability_portfolio_path(scan: dict[str, Any]) -> str | None:
    reliability = scan.get("reliability")
    if reliability is None:
        return None
    if not isinstance(reliability, dict):
        raise ReportProjectionError("scan reliability must be an object")
    portfolio_path = reliability.get("portfolioPath")
    if portfolio_path != "reliability/reliability.md":
        raise ReportProjectionError("scan reliability has an invalid portfolioPath")
    return portfolio_path


def _bullets(items: list[str], fallback: str) -> list[str]:
    return [f"- {item}" for item in (items or [fallback])]


def _code_evidence_catalog(finding: dict[str, Any]) -> dict[str, dict[str, Any]]:
    raw = finding.get("codeEvidence", [])
    if not isinstance(raw, list):
        return {}
    return {
        item["id"]: item
        for item in raw
        if isinstance(item, dict)
        and isinstance(item.get("id"), str)
        and isinstance(item.get("code"), str)
        and item["code"].strip()
    }


def _section_code_evidence(
    finding: dict[str, Any], section: dict[str, Any]
) -> list[dict[str, Any]]:
    catalog = _code_evidence_catalog(finding)
    refs = section.get("evidenceRefs", [])
    resolved = (
        [catalog[ref] for ref in refs if isinstance(ref, str) and ref in catalog]
        if isinstance(refs, list)
        else []
    )
    embedded = section.get("codeEvidence", [])
    if isinstance(embedded, list):
        resolved.extend(
            item
            for item in embedded
            if isinstance(item, dict)
            and isinstance(item.get("code"), str)
            and item["code"].strip()
        )
    unique: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for item in resolved:
        key = (str(item.get("id", "")), item["code"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def _root_cause_code_evidence(
    finding: dict[str, Any], root_cause: dict[str, Any]
) -> list[dict[str, Any]]:
    evidence = _section_code_evidence(finding, root_cause)
    inline_code = root_cause.get("code")
    if not isinstance(inline_code, str) or not inline_code.strip():
        return evidence
    if any(item["code"] == inline_code for item in evidence):
        return evidence
    root_location = next(
        (
            location
            for location in finding.get("locations", [])
            if isinstance(location, dict) and location.get("role") == "root_cause"
        ),
        {},
    )
    return [
        *evidence,
        {
            "code": inline_code,
            "label": "Root cause",
            "language": root_cause.get("language", ""),
            "location": root_location,
        },
    ]


def _code_evidence_location(item: dict[str, Any]) -> str:
    location = item.get("location")
    if isinstance(location, str):
        return location
    if isinstance(location, dict):
        item = location
    path = item.get("path")
    start = item.get("startLine")
    end = item.get("endLine", start)
    if not isinstance(path, str) or not path:
        return ""
    if not isinstance(start, int):
        return path
    return f"{path}:{start}" if end == start else f"{path}:{start}-{end}"


def _code_fence(code: str) -> str:
    longest_run = max(
        (len(match.group(0)) for match in re.finditer(r"`+", code)), default=0
    )
    return "`" * max(3, longest_run + 1)


def _code_evidence_lines(evidence: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(evidence):
        label = _text(item.get("label"), f"Code evidence {index + 1}")
        location = _text(_code_evidence_location(item), "")
        explanation = _text(item.get("explanation"), "")
        language = item.get("language") if isinstance(item.get("language"), str) else ""
        language = language if re.fullmatch(r"[A-Za-z0-9_+.-]*", language) else ""
        code = item["code"]
        fence = _code_fence(code)
        heading = f"**{label}**"
        if location:
            heading += f" -- `{location}`"
        lines.extend(["", heading])
        if explanation:
            lines.extend(["", explanation])
        lines.extend(["", f"{fence}{language}", code, fence])
    return lines


def _priority_mix(findings: list[dict[str, Any]]) -> str:
    counts = Counter(finding["priority"]["level"] for finding in findings)
    return (
        ", ".join(
            f"{level}: {counts[level]}" for level in PRIORITY_ORDER if counts[level]
        )
        or "none"
    )


def _confidence_mix(findings: list[dict[str, Any]]) -> str:
    counts = Counter(finding["confidence"]["level"] for finding in findings)
    return (
        ", ".join(
            f"{level}: {counts[level]}"
            for level in ("high", "medium", "low")
            if counts[level]
        )
        or "none"
    )


def _locations(finding: dict[str, Any]) -> str:
    rendered = []
    for location in finding["locations"]:
        start = location["startLine"]
        end = location.get("endLine", start)
        suffix = f":{start}" if end == start else f":{start}-{end}"
        rendered.append(f"{location['path']}{suffix}")
    return ", ".join(rendered)


def _finding_sort_key(finding: dict[str, Any]) -> tuple[int, str, str]:
    return (
        PRIORITY_ORDER.get(finding["priority"]["level"], len(PRIORITY_ORDER)),
        finding.get("occurrenceId", ""),
        finding["title"],
    )


def _target_scope_lines(target: dict[str, Any]) -> list[str]:
    lines = [
        f"- Target kind: {_text(target.get('kind'), 'not recorded')}",
        f"- Target ID: {_text(target.get('targetId'), 'not recorded')}",
    ]
    base_revision = _text(target.get("baseRevision"), "")
    head_revision = _text(target.get("headRevision"), "")
    if base_revision or head_revision:
        lines.append(
            f"- Revision range: {base_revision or 'unknown'}...{head_revision or 'unknown'}"
        )
    revision = _text(target.get("revision"), "")
    if revision:
        lines.append(f"- Revision: {revision}")
    snapshot_digest = _text(target.get("snapshotDigest"), "")
    if snapshot_digest:
        lines.append(f"- Snapshot digest: {snapshot_digest}")
    return lines


def _surface_notes(surface: dict[str, Any]) -> str:
    notes = surface.get("notes", "No additional canonical notes were recorded.")
    receipt_refs = surface.get("receiptRefs", [])
    if not isinstance(receipt_refs, list) or not receipt_refs:
        return _cell(notes)
    evidence = ", ".join(item for item in receipt_refs if isinstance(item, str))
    if not evidence:
        return _cell(notes)
    return _cell(f"{notes} Evidence: {evidence}")


def _finding_metadata_lines(finding: dict[str, Any]) -> list[str]:
    priority = finding["priority"]
    reproduction = finding["reproduction"]
    taxonomy = finding["taxonomy"]
    tags = ", ".join(taxonomy["tags"]) or "none"
    lines = [
        "| Field | Value |",
        "| --- | --- |",
        f"| Priority | {_cell(priority['level'])} |",
        f"| Impact | {_cell(priority['impact'])} |",
        f"| Frequency | {_cell(priority['frequency'])} |",
        f"| Scope | {_cell(priority['scope'])} |",
        f"| Recoverability | {_cell(priority['recoverability'])} |",
        f"| Reproduction status | {_cell(reproduction['status'])} |",
        f"| Confidence | {_cell(finding['confidence']['level'])} |",
        f"| Confidence rationale | {_cell(finding['confidence']['rationale'])} |",
        f"| Category | {_cell(taxonomy['category'])} |",
        f"| Tags | {_cell(tags)} |",
        f"| Affected lines | {_cell(_locations(finding))} |",
    ]
    cwes = ", ".join(taxonomy.get("cwe", []))
    if cwes:
        lines.append(f"| CWE interoperability metadata | {_cell(cwes)} |")
    return lines


def _finding_section(number: int, finding: dict[str, Any]) -> list[str]:
    behavior = finding["behavior"]
    reproduction = finding["reproduction"]
    raw_root_cause = finding.get("rootCause")
    root_cause = raw_root_cause if isinstance(raw_root_cause, dict) else {}
    priority = finding["priority"]
    root_cause_summary = _text(
        raw_root_cause
        if isinstance(raw_root_cause, str)
        else root_cause.get("summary"),
        "No root-cause summary was recorded.",
    )
    root_cause_code_evidence = _root_cause_code_evidence(finding, root_cause)
    reproduction_evidence = _strings(reproduction["evidence"])
    reproduction_counterevidence = _strings(reproduction["counterevidence"])
    proof_gaps = _strings(reproduction["proofGaps"])
    artifact_refs = _strings(reproduction["artifactRefs"])
    regression_tests = _strings(finding["regressionTests"])
    preventive_controls = _strings(finding.get("preventiveControls"))
    title = _text(finding["title"], "Untitled bug")
    lines = [
        f'<a id="finding-{number}"></a>',
        "",
        f"### [{number}] {title}",
        "",
        *_finding_metadata_lines(finding),
        "",
        "#### Summary",
        "",
        _text(finding["summary"], "No canonical bug summary was recorded."),
        "",
        "#### Behavior",
        "",
        f"**Trigger:** {_text(behavior['trigger'], 'No trigger was recorded.')}",
    ]
    preconditions = _strings(behavior["preconditions"])
    if preconditions:
        lines.extend(["", "Preconditions:", *_bullets(preconditions, "None recorded.")])
    lines.extend(
        [
            "",
            f"**Expected:** {_text(behavior['expected'], 'No expected behavior was recorded.')}",
            "",
            f"**Actual:** {_text(behavior['actual'], 'No actual behavior was recorded.')}",
            "",
            "#### Reproduction",
            "",
            f"**Status:** {_text(reproduction['status'], 'not recorded')}",
            "",
            f"**Method:** {_text(reproduction['method'], 'not recorded')}",
        ]
    )
    if reproduction.get("command"):
        lines.extend(
            ["", f"**Command:** {_text(reproduction['command'], 'not recorded')}"]
        )
    if "exitCode" in reproduction:
        lines.extend(["", f"**Exit code:** {reproduction['exitCode']}"])
    lines.extend(
        ["", "Evidence:", *_bullets(reproduction_evidence, "No evidence recorded.")]
    )
    if reproduction_counterevidence:
        lines.extend(
            [
                "",
                "Counterevidence:",
                *_bullets(reproduction_counterevidence, "None recorded."),
            ]
        )
    if proof_gaps:
        lines.extend(["", "Proof gaps:", *_bullets(proof_gaps, "None recorded.")])
    if artifact_refs:
        lines.extend(["", "Artifacts:", *_bullets(artifact_refs, "None recorded.")])
    lines.extend(["", "#### Root Cause", "", root_cause_summary])
    lines.extend(_code_evidence_lines(root_cause_code_evidence))
    lines.extend(
        [
            "",
            "#### Consequence",
            "",
            _text(behavior["consequence"], "No consequence was recorded."),
            "",
            "#### Priority",
            "",
            f"**{priority['level'].upper()}** -- {_text(priority['rationale'], 'No priority rationale was recorded.')}",
            "",
            f"- **Impact:** {_text(priority['impact'], 'not recorded')}",
            f"- **Frequency:** {_text(priority['frequency'], 'not recorded')}",
            f"- **Scope:** {_text(priority['scope'], 'not recorded')}",
            f"- **Recoverability:** {_text(priority['recoverability'], 'not recorded')}",
            "",
            _text(
                priority["changeConditions"],
                "No priority change conditions were recorded.",
            ),
            "",
            "#### Remediation",
            "",
            _text(finding["remediation"], "No canonical remediation was recorded."),
        ]
    )
    if preventive_controls:
        lines.extend(
            [
                "",
                "Preventive controls:",
                *_bullets(preventive_controls, "None recorded."),
            ]
        )
    lines.extend(
        [
            "",
            "#### Regression Tests",
            "",
            *_bullets(regression_tests, "No regression tests were recorded."),
        ]
    )
    return lines


def _linked_finding_section(
    number: int, finding: dict[str, Any], report_path: str
) -> list[str]:
    title = _text(finding["title"], "Untitled bug")
    link = f"[detailed bug write-up]({report_path})"
    lines = [
        f'<a id="finding-{number}"></a>',
        "",
        f"### [{number}] {title}",
        "",
        *_finding_metadata_lines(finding),
    ]
    for heading in (
        "Summary",
        "Behavior",
        "Reproduction",
        "Root Cause",
        "Consequence",
        "Priority",
        "Remediation",
        "Regression Tests",
    ):
        lines.extend(["", f"#### {heading}", "", f"See the {link}."])
    return lines


def build_report_markdown(
    manifest: dict[str, Any],
    findings_document: dict[str, Any],
    coverage: dict[str, Any],
) -> str:
    scan = manifest["scan"]
    target = scan["target"]
    scope = scan["scope"]
    behavior_model = (
        scan.get("behaviorModel") if isinstance(scan.get("behaviorModel"), dict) else {}
    )
    findings = sorted(
        (
            finding
            for finding in findings_document["findings"]
            if finding["priority"]["level"] in REPORTABLE_PRIORITIES
        ),
        key=_finding_sort_key,
    )
    writeup_paths = [_writeup_report_path(finding) for finding in findings]
    duplicate_writeup_paths = sorted(
        path
        for path, count in Counter(
            path for path in writeup_paths if path is not None
        ).items()
        if count > 1
    )
    if duplicate_writeup_paths:
        raise ReportProjectionError(
            "reportable bugs have duplicate writeup reportPath values: "
            + ", ".join(duplicate_writeup_paths)
        )
    deep_presentation = _uses_deep_presentation(coverage, findings)
    deep_finding_groups = (
        _deep_finding_groups(findings, writeup_paths) if deep_presentation else []
    )
    reliability_portfolio_path = _reliability_portfolio_path(scan)
    include_paths = _strings(
        coverage.get("includePaths", scope.get("includePaths", []))
    )
    exclude_paths = _strings(
        coverage.get("excludePaths", scope.get("excludePaths", []))
    )
    limitations = _strings(scope.get("limitations"))
    explicit_exclusions = coverage.get("explicitExclusions", [])
    lines = [
        f"# Bug Report: {_text(target['displayName'], 'Unknown target')}",
        "",
        "## Scope",
        "",
        _text(
            scope.get("summary"),
            "The scan reviewed the canonical include paths and exclusions listed below.",
        ),
        "",
        f"- Scan mode: {coverage['mode']}",
        *_target_scope_lines(target),
        f"- Inventory strategy: {coverage['inventoryStrategy']}",
        f"- Included paths: {', '.join(include_paths) or 'none'}",
        f"- Excluded paths: {', '.join(exclude_paths) or 'none'}",
        f"- Runtime or test status: {_text(scope.get('runtimeStatus'), 'not recorded')}",
    ]
    artifacts_reviewed = _strings(scope.get("artifactsReviewed"))
    if artifacts_reviewed:
        lines.extend(["- Artifacts reviewed: " + ", ".join(artifacts_reviewed)])
    context = _text(scope.get("context"), "")
    if context:
        lines.extend([f"- Scan context: {context}"])
    for exclusion in explicit_exclusions:
        if isinstance(exclusion, dict):
            limitations.append(
                f"Excluded {_text(exclusion.get('pattern'), 'unspecified')}: "
                f"{_text(exclusion.get('reason'), 'reason not recorded')}"
            )
    if limitations:
        lines.extend(
            [
                "",
                "Limitations and exclusions:",
                *_bullets(limitations, "None recorded."),
            ]
        )
    summary_count_lines = (
        [
            f"| Reportable bug groups | {len(deep_finding_groups)} |",
            f"| Bug instances | {len(findings)} |",
            f"| Bug priority mix | {_priority_mix(findings)} |",
            f"| Bug confidence mix | {_confidence_mix(findings)} |",
        ]
        if deep_presentation
        else [
            f"| Confirmed bugs | {len(findings)} |",
            f"| Priority mix | {_priority_mix(findings)} |",
            f"| Confidence mix | {_confidence_mix(findings)} |",
        ]
    )
    lines.extend(
        [
            "",
            "### Scan Summary",
            "",
            "| Field | Value |",
            "| --- | --- |",
            *summary_count_lines,
            f"| Coverage | {coverage['completeness']} |",
            f"| Reproduction mode | {_cell(scope.get('validationMode', 'not recorded'))} |",
            "",
            "Canonical artifacts: `scan-manifest.json`, `findings.json`, and `coverage.json`. This report is a deterministic projection of those files.",
            "",
            "## Behavior Model",
            "",
            _text(
                behavior_model.get("summary"),
                "No explicit canonical behavior-model summary was recorded.",
            ),
        ]
    )
    for heading, key, fallback in (
        ("Entry Points", "entryPoints", "No entry points were recorded."),
        ("Workflows", "workflows", "No workflows were recorded."),
        ("Invariants", "invariants", "No invariants were recorded."),
        ("Error Semantics", "errorSemantics", "No error semantics were recorded."),
        (
            "Compatibility Requirements",
            "compatibilityRequirements",
            "No compatibility requirements were recorded.",
        ),
        (
            "Environment Assumptions",
            "environmentAssumptions",
            "No environment assumptions were recorded.",
        ),
        (
            "Open Questions",
            "openQuestions",
            "No behavior-model questions were recorded.",
        ),
    ):
        values = _strings(behavior_model.get(key))
        if values:
            lines.extend(["", f"### {heading}", "", *_bullets(values, fallback)])
    lines.extend(["", "## Confirmed Bugs", ""])
    if findings:
        if deep_presentation:
            lines.extend(
                [
                    "| Bugs | Reports | Priority | Confidence | Detailed write-up |",
                    "| --- | --- | --- | --- | --- |",
                ]
            )
            for group in deep_finding_groups:
                lines.append(
                    f"| {_deep_group_titles(group)} | {_deep_group_report_links(group)} "
                    f"| {_deep_group_levels(group, 'priority', PRIORITY_ORDER)} "
                    f"| {_deep_group_levels(group, 'confidence', CONFIDENCE_ORDER)} "
                    f"| {_deep_group_writeup_links(group)} |"
                )
        else:
            lines.extend(
                [
                    "| Bug | Priority | Confidence | Detailed write-up |",
                    "| --- | --- | --- | --- |",
                ]
            )
            for number, (finding, report_path) in enumerate(
                zip(findings, writeup_paths, strict=True), 1
            ):
                title = _link_label(finding["title"], "Untitled bug")
                finding_link = f"[{title}](#finding-{number})"
                writeup_link = (
                    f"[Open report]({report_path})" if report_path else "inline below"
                )
                lines.append(
                    f"| {finding_link} | {finding['priority']['level']} "
                    f"| {finding['confidence']['level']} | {writeup_link} |"
                )
        lines.extend(
            [
                "",
                "### Confidence Scale",
                "",
                "| Label | Meaning |",
                "| --- | --- |",
                "| high | Direct reproduction or decisive static evidence confirms the bug with no material unresolved blocker. |",
                "| medium | Evidence confirms the bug, but limitations reduce certainty about its frequency or scope. |",
                "| low | Evidence satisfies the bug contract, but material proof gaps remain documented. |",
            ]
        )
        for number, (finding, report_path) in enumerate(
            zip(findings, writeup_paths, strict=True), 1
        ):
            if report_path is not None:
                lines.extend(
                    ["", *_linked_finding_section(number, finding, report_path)]
                )
            else:
                lines.extend(["", *_finding_section(number, finding)])
    else:
        lines.extend(
            [
                "### No bugs",
                "",
                "No reportable bugs survived the canonical discovery, reproduction, and reportability gates.",
            ]
        )
    if reliability_portfolio_path is not None:
        lines.extend(
            [
                "",
                "## Reliability Portfolio",
                "",
                "The scan also produced derived, unsealed reliability guidance based on the complete bug collection. These proposals describe systemic prevention options and tradeoffs; they do not indicate that any bug has been remediated.",
                "",
                f"[Open the reliability portfolio]({reliability_portfolio_path})",
            ]
        )
    surfaces = coverage.get("surfaces", [])
    if surfaces:
        lines.extend(
            [
                "",
                "## Reviewed Behavioral Surfaces",
                "",
                "| Surface | Behavior Area | Outcome | Notes |",
                "| --- | --- | --- | --- |",
            ]
        )
        for surface in surfaces:
            if not isinstance(surface, dict):
                continue
            lines.append(
                "| "
                + " | ".join(
                    (
                        _cell(surface.get("label", surface.get("id"))),
                        _cell(surface.get("behaviorArea", "not recorded")),
                        _cell(
                            DISPOSITION_LABELS.get(
                                surface.get("disposition"), surface.get("disposition")
                            )
                        ),
                        _surface_notes(surface),
                    )
                )
                + " |"
            )
    open_questions = coverage.get("openQuestions", [])
    questions = list(open_questions) if isinstance(open_questions, list) else []
    deferred = coverage.get("deferred", [])
    if isinstance(deferred, list):
        questions.extend(
            {
                "question": item.get("reason", "Deferred review requires follow-up."),
                "followUpPrompt": " ".join(
                    (
                        f"Review deferred unit {item.get('id', 'unknown')} and close its stated proof gap.",
                        f"Paths: {', '.join(item.get('paths', []))}."
                        if item.get("paths")
                        else "",
                        (
                            f"Surfaces: {', '.join(item.get('surfaceIds', []))}."
                            if item.get("surfaceIds")
                            else ""
                        ),
                    )
                ).strip(),
            }
            for item in deferred
            if isinstance(item, dict)
        )
    if questions:
        lines.extend(["", "## Open Questions And Follow Up", ""])
        for question in questions:
            if not isinstance(question, dict):
                continue
            lines.append(
                f"- {_text(question.get('question'), 'Unspecified open question.')}"
            )
            prompt = _text(question.get("followUpPrompt"), "")
            if prompt:
                lines.append(f"  - Follow-up prompt: {prompt}")
    return "\n".join(lines).rstrip() + "\n"


def generate_report_markdown(
    manifest: dict[str, Any],
    findings: dict[str, Any],
    coverage: dict[str, Any],
) -> bytes:
    markdown = build_report_markdown(manifest, findings, coverage)
    validator = _load_script("validate_report_format")
    errors = validator.validate_report(markdown)
    if errors:
        raise ReportProjectionError(
            "generated report failed validation: " + "; ".join(errors)
        )
    return markdown.encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

/* Generated from the plugin JSON Schemas. Run `pnpm generate:models`. */

export interface ScanManifest {
  documentType: "codex-bugs.scan-manifest";
  schemaVersion: "1.0";
  scan: {
    id: string;
    producer: {
      name: string;
      version: string;
      [k: string]: unknown;
    };
    status: "completed";
    startedAt: string;
    completedAt: string;
    sealedAt: string;
    target: {
      kind: "git_revision" | "git_worktree" | "git_diff" | "directory_snapshot";
      targetId: string;
      displayName: string;
      remote?: string;
      revision?: string;
      baseRevision?: string;
      headRevision?: string;
      snapshotDigest?: string;
      [k: string]: unknown;
    };
    scope: {
      includePaths: string[];
      excludePaths: string[];
      summary?: string;
      artifactsReviewed?: string[];
      runtimeStatus?: string;
      validationMode?: string;
      context?: string;
      limitations?: string[];
      [k: string]: unknown;
    };
    behaviorModel?: {
      summary: string;
      entryPoints?: string[];
      workflows?: string[];
      invariants?: string[];
      errorSemantics?: string[];
      compatibilityRequirements?: string[];
      environmentAssumptions?: string[];
      openQuestions?: string[];
      [k: string]: unknown;
    };
    reliability?: {
      portfolioPath: "reliability/reliability.md";
      [k: string]: unknown;
    };
    coverageRef: "coverage.json";
    findingsRef: "findings.json";
    /**
     * @minItems 1
     */
    artifacts: {
      path: string;
      sha256: string;
      mediaType: string;
      [k: string]: unknown;
    }[];
    [k: string]: unknown;
  };
  [k: string]: unknown;
}

export interface FindingsDocument {
  documentType: "codex-bugs.findings";
  schemaVersion: "1.0";
  scanId: string;
  findings: {
    findingId: string;
    occurrenceId: string;
    ruleId: string;
    identity: {
      anchor: string;
      instance?: string;
      [k: string]: unknown;
    };
    fingerprints: {
      algorithm: "codex-bugs/v1";
      primary: string;
      [k: string]: unknown;
    };
    title: string;
    summary: string;
    priority: {
      level: "p0" | "p1" | "p2" | "p3";
      impact: "catastrophic" | "major" | "moderate" | "minor";
      frequency: "common" | "occasional" | "rare" | "unknown";
      scope: "widespread" | "bounded" | "single_case";
      recoverability:
        | "irreversible"
        | "operator_action"
        | "user_action"
        | "automatic";
      rationale: string;
      changeConditions: string;
      [k: string]: unknown;
    };
    confidence: {
      level: "high" | "medium" | "low";
      rationale: string;
      [k: string]: unknown;
    };
    taxonomy: {
      category:
        | "incorrect-result"
        | "state-consistency"
        | "data-loss-or-corruption"
        | "crash"
        | "hang-or-deadlock"
        | "concurrency"
        | "resource-leak"
        | "performance"
        | "error-handling"
        | "compatibility"
        | "configuration"
        | "serialization-or-parsing"
        | "boundary-condition"
        | "lifecycle"
        | "integration-contract";
      tags: string[];
      cwe?: string[];
      [k: string]: unknown;
    };
    behavior: {
      trigger: string;
      preconditions: string[];
      expected: string;
      actual: string;
      consequence: string;
      [k: string]: unknown;
    };
    /**
     * @minItems 1
     */
    locations: {
      path: string;
      startLine: number;
      endLine?: number;
      role?:
        | "trigger"
        | "contract"
        | "entrypoint"
        | "root_cause"
        | "faulty_operation"
        | "consequence"
        | "concrete_implementation"
        | "evidence";
      [k: string]: unknown;
    }[];
    writeup?: {
      reportPath: string;
      [k: string]: unknown;
    };
    codeEvidence?: {
      id: string;
      label: string;
      path: string;
      startLine: number;
      endLine?: number;
      language?: string;
      role?: string;
      code: string;
      explanation: string;
      [k: string]: unknown;
    }[];
    rootCause:
      | {
          summary: string;
          evidenceRefs?: string[];
          code?: string;
          language?: string;
          [k: string]: unknown;
        }
      | string;
    remediation: string;
    reproduction: {
      status: "reproduced" | "existing_test_failure" | "static_proof";
      method: string;
      command?: string;
      exitCode?: number;
      /**
       * @minItems 1
       */
      evidence: string[];
      counterevidence: string[];
      proofGaps: string[];
      artifactRefs: string[];
      [k: string]: unknown;
    };
    /**
     * @minItems 1
     */
    regressionTests: string[];
    preventiveControls?: string[];
    provenance: {
      source: string;
      [k: string]: unknown;
    };
    extensions?: {
      candidateId?: string;
      ledgerRowId?: string;
      reportId?: string;
      [k: string]: unknown;
    };
    [k: string]: unknown;
  }[];
  [k: string]: unknown;
}

export interface CoverageDocument {
  documentType: "codex-bugs.coverage";
  schemaVersion: "1.0";
  scanId: string;
  mode:
    | "repository"
    | "scoped_path"
    | "diff"
    | "commit"
    | "branch_diff"
    | "working_tree"
    | "deep_repository";
  completeness: "complete" | "partial" | "unknown";
  inventoryStrategy:
    | "repository"
    | "scoped_path"
    | "diff"
    | "directory"
    | "custom";
  includePaths: string[];
  excludePaths: string[];
  surfaces: {
    id: string;
    label: string;
    disposition:
      | "reported"
      | "no_issue_found"
      | "rejected"
      | "not_applicable"
      | "needs_follow_up";
    receiptRefs: string[];
    behaviorArea?: string;
    notes?: string;
    [k: string]: unknown;
  }[];
  explicitExclusions: {
    pattern: string;
    reason: string;
    [k: string]: unknown;
  }[];
  deferred: {
    id: string;
    reason: string;
    paths?: string[];
    surfaceIds?: string[];
    [k: string]: unknown;
  }[];
  openQuestions?: {
    question: string;
    followUpPrompt?: string;
    [k: string]: unknown;
  }[];
  [k: string]: unknown;
}

export type ContractObject = Record<string, unknown>;

export type ScanRecord = ScanManifest["scan"];

export type ScanProducer = ScanRecord["producer"];

export type ScanTargetRecord = ScanRecord["target"];

export type TargetKind = ScanTargetRecord["kind"];

export type ScanScope = ScanRecord["scope"];

export type BehaviorModel = NonNullable<ScanRecord["behaviorModel"]>;

export type ScanReliability = NonNullable<ScanRecord["reliability"]>;

export type ScanArtifact = ScanRecord["artifacts"][number];

export type Finding = FindingsDocument["findings"][number];

export type FindingIdentity = Finding["identity"];

export type FindingFingerprints = Finding["fingerprints"];

export type FindingPriority = Finding["priority"];

export type PriorityLevel = FindingPriority["level"];

export type FindingConfidence = Finding["confidence"];

export type ConfidenceLevel = FindingConfidence["level"];

export type FindingTaxonomy = Finding["taxonomy"];

export type FindingBehavior = Finding["behavior"];

export type FindingLocation = Finding["locations"][number];

export type FindingWriteup = NonNullable<Finding["writeup"]>;

export type FindingCodeEvidence = NonNullable<Finding["codeEvidence"]>[number];

export type FindingRootCause = Extract<Finding["rootCause"], object>;

export type FindingReproduction = Finding["reproduction"];

export type FindingProvenance = Finding["provenance"];

export type CoverageMode = CoverageDocument["mode"];

export type CoverageCompleteness = CoverageDocument["completeness"];

export type InventoryStrategy = CoverageDocument["inventoryStrategy"];

export type CoverageSurface = CoverageDocument["surfaces"][number];

export type SurfaceDisposition = CoverageSurface["disposition"];

export type ExplicitExclusion = CoverageDocument["explicitExclusions"][number];

export type DeferredCoverage = CoverageDocument["deferred"][number];

export type CoverageOpenQuestion = NonNullable<
  CoverageDocument["openQuestions"]
>[number];

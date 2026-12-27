---
name: new-project-documentation-system
description: Coordinate requested creation, revision, or review of software project documentation when several deliverables or phases must agree, or when this skill is explicitly invoked. Route a standalone PRD or implementation plan directly to its specialist. Ordinary implementation, repository code review, and status requests do not start this workflow.
---

# New Project Documentation System

Turn an idea or source set into stable product and engineering documentation. This skill owns documentation creation and validation only. It never owns coding, review, publication, cancellation, or campaign status.

Activate this workflow only for requested documentation work. Existing-project
implementation, code review, and status use the existing approved sources without
starting a documentation run or requiring new document approval.

When `codex-coding-os-master` is available for a complete software delivery request, use this skill as its documentation owner. Route detailed drafting to the narrowest specialist skill instead of duplicating specialist templates.

For a standalone PRD or implementation plan, use `create-prd` or
`wbs-artifact-planner` directly. When this skill is explicitly invoked for a
single deliverable, use Single Phase.

## Modes

- **Full Run**: complete source inventory through final documentation validation.
- **Review Only**: inspect and report gaps without editing.
- **Single Phase**: create or update only the deliverable explicitly requested.
- **Resume**: continue the first incomplete documentation phase or the recorded independent draft scope.

An explicit invocation without a narrower limit defaults to Full Run. Read `references/workflow-modes-and-gates.md` before starting.

## Documentation Manifest

Before drafting controlled documents, reuse the existing `project-documentation-manifest.json`. Create it from `assets/project-documentation-manifest.template.json` only when absent. Update only evidence affected by the current request.

The manifest is a stable documentation ledger. It records sources, decisions, approvals of documents, artifact lineage, and documentation-phase evidence. It must declare `execution_authority: false`.

The manifest must never contain or decide campaign state, case identifiers, actor identity, leases, current heads, review status, repair counts, closure status, stop state, publication authority, or the next executable action. Repository current-state files, active-slice files, and work summaries are optional informational artifacts only.

Version 1.1 pre-registers conditional content-guidelines, public-search, and module-contract artifacts. Record complete typed trigger evidence before repository documentation advances. Keep false-trigger outputs absent. Generate and validate true-trigger outputs at the documented phases.

Run `scripts/validate_workflow_manifest.py <manifest-path>`:

- before drafting the PRD
- after the controlled source documents
- after TDD alignment
- before declaring repository documentation complete
- before final documentation completion

The validator checks the documentation contract at invocation time. It does not authorize coding or prove campaign status.

Use the canonical `pack.manifest.json` from a compatible checkout or
installation. For a standalone copy, pass its verified path with
`--pack-manifest <pack-manifest-path>`. If the dependency is unavailable, report
full manifest validation as unverified and continue independent drafting
supported by the available sources.

Run `scripts/validate_filled_artifacts.py <filled-artifact-paths>` before requesting document approval or completing the documentation workflow. Do not scan blank templates as filled artifacts.

## Material Decisions

Ask only about unresolved choices affecting customer behavior, priorities,
spending, delivery commitments, or consequential external actions. Reuse
approved decisions and derive routine technical choices from controlling
sources and the existing architecture.

Record each derived choice with its source and scope in the existing decision
register. Reserve approval for controlling authority or explicit delegation.
Resolve conflicting sources through established precedence. For each open
business choice, record affected documents and sections, including downstream
dependencies. Ask only the outstanding material questions. Pause affected
drafting and continue independent sections as drafts. Use the scoped manifest
checks in `references/workflow-modes-and-gates.md`.

## Relevant Skills

Use Codex native discovery to choose the skill that fits the current documentation phase. Add another skill only when it materially improves that phase.

| Phase | Primary skill | Optional support |
|---|---|---|
| Source extraction | `doc` or the matching document skill | `evidence-checker` for disputed authority |
| Project brief and PRD | `create-prd` | `product-strategy`, `customer-journey-map`, or `working-backwards` |
| Product operating documents that prescribe, authorize, or control work | `ssot-drafter` | `humanizer` for final prose quality |
| Repository documentation | `technical-docs-pack` | `artifact-system-designer` for wider artifact systems |
| Implementation plan | `wbs-artifact-planner` | `pre-mortem` for material delivery risk |
| Documentation validation | `artifact-validation-workflow` | `deep-critic` only for an explicitly requested hard critique |
| Manual implementation preparation | `ai-coding-discipline` | only after documentation approval |

Use `technical-docs-pack/references/repo-docs-template.md` for detailed repository documentation. Read `references/template-ownership-and-output-contracts.md` for template ownership and completeness rules.

## Documentation Workflow

Complete phases in order. When material decisions are blocked, controlled
drafting may proceed on a recorded scope that is independent of every open
decision. Retain the affected sections and phase approvals as pending.

| Phase | Required result | Documentation check |
|---|---|---|
| 0. Route and scope | Mode, company context, paths, formats, selected skills | Scope recorded |
| 1. Source inventory | Classified sources, authority map, conflicts | Conflicts identified |
| 2. Material decisions | Decision register, affected scope, and questions | Material decisions resolved for phase approval |
| 3. Controlled documents | Project brief and requested product document set | User approval recorded |
| 4. TDD and alignment | Source-locked TDD and alignment review | No unresolved document drift |
| 5. Repository documentation | Stage-appropriate repository documentation | Template coverage validated |
| 6. Agent instructions | Root and scoped instructions plus documentation index | Stable sources and validation commands are clear |
| 7. Work summary | Informational summary of created files, decisions, and validation | Contains no execution authority |
| 8. Final validation | Pass/fail report and exact unresolved documentation gaps | Validators pass |

Generated documents remain drafts until the user approves them or explicitly delegates document approval. Do not call an external TDD merged unless each competing statement was classified as keep, correct, reject, or defer.

## Implementation Boundary

Documentation completion and implementation execution are separate outcomes.

For manual work, coding begins only from an explicit current user request and follows the repository’s stable sources and normal validation.

For automated work, use the installed campaign CLI and its receipt. Where
`codex-coding-os-master` is installed, follow its campaign entry instructions.
The engine owns campaign admission, approval, execution, and status.

## Required Full-Run Outputs

- `project-documentation-manifest.json`
- source inventory and authority map
- project brief
- decision register
- requested controlled product documents
- TDD and alignment review
- stage-appropriate repository documentation
- root and scoped agent instructions
- informational work summary
- final documentation validation report

## Completion Standard

Documentation is complete only when:

- the documentation manifest validator passes
- material questions and source conflicts affecting the documents are resolved
- controlled documents and TDD are approved
- repository documentation and agent instructions exist
- final documentation validation is complete

Report the mode, manifest path, documentation phase status, paths created or updated, skills used, checks passed, checks not run, and unresolved documentation gaps. Report implementation and campaign status separately using exact engine or product evidence.

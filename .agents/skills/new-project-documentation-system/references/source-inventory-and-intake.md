# Source Inventory And Intake

Use this reference before drafting any project documentation from existing files, chat exports, templates, or folders.

## Source Classes

Classify every source as one of:

| Class | Meaning | Treatment |
|---|---|---|
| Controlling source | Approved project truth or explicit user decision | Use as authority |
| Reference template | Structure, not content authority | Use for coverage only |
| External draft | Output from another AI, consultant, or team | Compare and correct before merging |
| Evidence/source material | Raw research, files, transcripts, screenshots, exports | Extract facts, preserve source chain |
| Media asset | Images, video, audio, logos, diagrams | Inventory, inspect only when relevant |
| Restricted/sensitive | PHI, secrets, credentials, personal files, pilot data | Do not copy to Git or public outputs |
| Historical | Older names, superseded decisions, archived docs | Use only to detect drift or explain history |

## Source Manifest

Create a manifest with:

- path
- file type
- extracted text status
- source class
- project area
- sensitivity flag
- notes on authority or conflicts

## Minimum Intake Questions

Use these topics to check available sources. Ask only about unresolved answers
that would materially change the requested documents.

1. Official project or product name.
2. Company context and owner.
3. V1 scope and out-of-scope boundaries.
4. Target users and roles.
5. Source-of-truth folder and final output path.
6. Required formats: Markdown, DOCX, repo files, or all.
7. Whether application code is allowed now.
8. Identity, MFA, roles, and access model.
9. Data privacy, encryption, PHI, audit, and retention rules.
10. Integrations and external systems.
11. AI features, autonomy level, and human approval gates.
12. Development stack, deployment path, and migration constraints.
13. Whether GitHub, Supabase, Vercel, or other services should be created now.

Reuse approved choices. Derive routine technical choices from controlling
sources or the project's existing architecture and cite them in the decision
register. Use assumptions only for reversible details within the approved
scope. Record approval and permission from explicit authority.

## Open Material Decisions

1. Resolve conflicting statements through source precedence.
2. Update the existing decision register with each remaining consequential
   choice and the documents or sections it affects, including dependencies.
3. Record the open choices in the existing manifest, set material decisions to
   `blocked`, and ask the outstanding material questions in one request.
4. Continue source-supported, independent sections as drafts. Hold affected
   sections until the choice is resolved. If an affected scope is unknown,
   establish it before recording controlled drafting as in progress.

See [Documentation Workflow Modes and Checks](workflow-modes-and-gates.md) for
the draft scope, approval, and final completion checks.

## Drafting Rule

Do not draft from memory when current source folders are available. Use memory only for routing and prior-context hints, then verify against current files.

---
name: external-skill-management
description: Evaluate, install, reference, or adapt external skills while preserving source attribution, licensing, and upstream separation.
---

# External Skill Management

Use this skill when evaluating or managing third-party skills. Consult the Coding OS
`external-skills/manifest.json` and `docs/external-skills-installation.md` for
reviewed sources and installation guidance. These paths are relative to the
Coding OS repository root.

Review the source, license, provenance, intended use, and overlap with available
capabilities. Choose the treatment that fits the request:

- **Bundle** reviewed content when its license and dependencies permit it.
- **Install** an external skill independently when it is needed and installation
  is authorized. Preserve the upstream source and record any local adaptations.
- **Reference** useful material when installation is unnecessary.
- **Avoid** sources whose license, trust, scope, or overlap makes them unsuitable.

Do not copy Codex-managed plugin skills or their runtime state into this pack.
For a Coding OS installable source, use
`.\scripts\install-external-skills.ps1 -Install <source-id>` from the repository.
Report the selected treatment, its reasons, the source and applicable license,
and any limitations or local adaptations.

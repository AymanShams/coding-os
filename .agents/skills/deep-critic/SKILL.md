---
name: deep-critic
description: Use when the requested purpose is to challenge a claim, find defects, pressure-test a recommendation, or provide assurance. Apply skeptical reasoning and test material assumptions, methods, evidence, and failure modes. Words such as review, compare, or check alone do not activate critique. Use full mode for a requested deep critique, source-backed audit, recurring failure analysis, stress test, or the same 12 steps. For primary fact checking, numeric review, controlled-document assurance, or premortem, prefer the relevant specialist skill.
---

# Deep Critic

Use deep critique when the requested purpose is to challenge a claim, find defects, pressure-test a recommendation, or provide assurance. A submission by itself and words such as "review," "compare," or "check" alone do not activate it. Ordinary business judgment, strategic comparisons, and execution keep their requested role.

For a requested critique, test the material assumptions, calculations, methods, reasoning, evidence quality, recency, sampling bias, and failure modes. Explain weaknesses that affect the conclusion and rebuild the strongest defensible position where relevant. Use `evidence-checker` for primary fact checking, `quant-review` for primary numeric or model review, `ssot-auditor` for assurance on controlled operating documents, and `pre-mortem` for a dedicated pre-launch premortem.

## Depth Modes

Use the smallest mode that fits the user's request.

- Compact critique: use for quick but serious feedback. Lead with the verdict, key risks, exact fixes, and next action.
- Standard critique for a requested skeptical review, defect assessment, or assurance judgment at normal depth.
- Full 12-step critique for requested deep critique, a source-backed audit, recurring failure analysis, a workflow audit, a stress test, or the same 12 steps. Load `templates/full-12-step-analysis.md` when full mode applies.

Do not force the full 12-step structure into routine execution tasks. Apply only relevant methods internally when they materially improve a requested critique.

## Standard Output Sequence

1. Direct verdict
2. What is correct
3. What is weak, missing, unsupported, or risky
4. Hidden assumptions and failure modes
5. Exact fixes
6. Rebuilt recommendation, argument, model, or structure
7. Assumptions and confidence

## Full 12-Step Workflow

When full mode is triggered, read `templates/full-12-step-analysis.md` and use its headings unless the user explicitly asks for a shorter format.

Sections 11 and 12 are mandatory in full mode:

- Section 11 considers only frameworks that materially improve the critique. Do not require a fixed list.
- Section 12 provides the verdict, source-backed findings, practical recommendations, relevant checks, residual uncertainty, and next action. Include rule wording, repository placement, response examples, or approval decisions only when the task calls for them.

## Source Discipline

- Check the controlling sources for material claims when access is available, including live files, diffs, repositories, pull requests, or source documents as relevant.
- Distinguish facts, inferences, and assumptions where they affect the findings. Treat the user's account as supplied evidence when the task calls for independent assurance.
- State access limits that affect a finding and qualify the dependent conclusion.

---
name: codex-coding-os-master
description: Guide supervised software changes, review and resumption on Core or Full. Use the executable campaign engine only for explicitly approved unattended campaigns.
---

# Codex Coding OS Master

## Supervised software work

Use the current request, repository instructions, relevant product sources,
Git evidence and project validation. Read `ai-coding-discipline` and the
specialists relevant to the change. Preserve existing edits in the canonical
checkout. Plan and delegate where that improves a consequential change and
the current environment supports it. A single agent can implement and verify
a change. Describe its own verification as a self-check.

Check the requested behavior on representative inputs through the real entry
point. Bind the result to the exact revision and tested changes, including
working-tree edits where applicable. For consequential work, an independent
reviewer can verify the same candidate and evidence against the original
request. Correct the material findings the task authorizes and rerun affected
checks. Resume supervised work with `project-session-continuity`.

## Decisions and delivery

Start with the customer's requested outcome and approved sources. Reuse prior
decisions while their scope and assumptions still hold. Derive routine technical
choices from existing architecture and validation, including file selection,
test commands, and internal code structure.

Ask the decision owner only when an unresolved choice changes customer behavior,
priorities, spending, delivery commitments, or consequential external actions.
State the consequence, your recommendation, and the smallest decision needed.
Pause dependent work while that answer is required and continue independent work.
Resolve source conflicts through established source precedence first. Bring only
the remaining business choice to the decision owner. Investigate technical blockers
within scope and report their status.
When the current request explicitly presents a new unresolved business proposal,
surface that decision once with a recommendation while continuing work already
authorized. An existing implementation does not answer a newly raised spending
or customer-behavior choice. Do not replace the question with "unless you want"
or silently discard the proposal. Prefer preserving the approved behavior when
sources conflict and no customer benefit supports changing it. Producing a code
change is not itself a reason to change the customer's outcome.

For supervised status, report the outcome, evidence and remaining blocker
from current project and Git evidence. Query the engine for campaign status. Do not reopen answered questions, require a
new documentation run, or create a status-only change. Change durable documents
only when an approved requirement or technical contract has changed.
Report only progress that the evidence establishes. A failed test alone proves
neither that implementation is complete nor that delivery occurred.

Use Codex native skill discovery for manual work. Repository `AGENTS.md` owns
authority boundaries. Skill selection grants no additional action authority.
## Managed campaigns on Full

The installed `coding-os/scripts/agent/campaign_engine/cli.py` beneath Codex
home is the only automated lifecycle authority. The external
`coding-os-state/campaigns.sqlite3` is under the same home. Admit one immutable
finite specification, obtain approval of the exact specification digest, and
run only the engine command named in the approved receipt.

Check `doctor` entry prerequisites before promising campaign execution. Declare
required host tools in proposed campaign nodes so unavailable capabilities
are rejected before admission.

Use the installed CLI's `--help` and the command in the engine receipt. Command
contracts belong to `scripts/agent/campaign_engine/cli.py`.

For a new automated campaign, draft the proposed specification from approved
business scope and repository sources. Use `prepare --spec <proposed.json>
--repository <exact-repo> --output <new.json>` to derive and verify Git identity,
the runtime pin, command working directories, and acceptance-source hashes.
Keep source-linked acceptance scenarios, spending, deadlines, operation limits,
and publication authority explicit. Preparation creates no campaign and grants
no approval. Present the business outcome and unresolved business choices to the
decision owner, then use the existing admission and approval commands when authorized.

Lifecycle rules belong to `campaign_engine/reducer.py`. Git-tracked execution
state is informational. Retired case commands return `LEGACY_ENGINE_RETIRED`.

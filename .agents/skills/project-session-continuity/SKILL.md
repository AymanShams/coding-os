---
name: project-session-continuity
description: Resume supervised software work from current requests, repository state and validation evidence, or inspect explicitly managed work with the installed Full campaign engine.
---

# Project Session Continuity

## Supervised work on Core or Full

1. Re-establish the requested outcome, accepted decisions, permissions and any
   changed constraints from the current request and stable project sources.
2. Inspect the canonical repository, branch, Git HEAD, staged and unstaged
   diffs, and relevant untracked files. Preserve unfinished changes and
   distinguish them from new work.
3. Check which acceptance cases have been verified against those exact
   changes. Recheck affected behavior when code, inputs or conditions have
   changed. Treat prior results without a matching revision and diff as
   historical evidence.
4. Continue the authorized work or identify the exact blocker. A short
   handoff can record the objective, decisions, changed files, validation
   results and next unresolved action where it helps the next session.
   Reconcile it with the actual repository before relying on it.

The request and current evidence direct supervised work. A handoff, state
file or pull request provides context without granting authority to act.

## Approved campaigns on Full

Run the installed campaign engine `status` command for the exact campaign or
repository. The external SQLite store is authoritative. Repository
`current-state`, `active-slice`, handoff, review, next-action, and stop fields
are informational only and never permit or block coding.

Full retains `scripts/session_continuity.py` as a thin compatibility client.
It delegates to `campaign_engine/cli.py`. Core omits this client. Former
lifecycle mutations outside the supported engine return
`LEGACY_ENGINE_RETIRED`. Use the approved graph and engine receipts for
campaign continuation. Handoffs do not create new lifecycle steps.

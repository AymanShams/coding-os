---
name: ai-coding-discipline
description: Implement, debug, review and test software in a repository or from supplied code, including standalone snippets, SQL and proposed patches. Keep business decisions about software in their business role.
---

# AI Coding Discipline

## Choose the method for the requested technical work

Read the matching specialist before doing that part, including for a single snippet.
Use the exact skill name with `skills.read` or open its installed SKILL.md.
A name in a list is only discovery. Use the skill's relevant guidance within the
user's source limits and permissions. Keep ordinary backend changes and tests
here when no specialty is needed.

- React or Next.js component code, rendering, data fetching or performance review uses `vercel-react-best-practices`. Its local file is `react-best-practices/SKILL.md` under the skills root.
- PostgreSQL grants, role privileges and row-level access use `postgres-security-best-practices`. Retain provider-specific guidance when applicable.
- For software system design and capacity tradeoffs, read `system-design-advisor` when available. If it is absent, use this skill to compare designs against the stated constraints, quantify capacity where relevant and recommend a design. For restructuring existing module boundaries use `improve-codebase-architecture`.
- Requested secure coding or hardening guidance for Python, JS, TS or Go uses `security-best-practices`. Keep an explicit security assignment within its stated scope.
- Use `playwright` for terminal-driven browser automation. Ordinary unit tests and static review need no browser.

For standalone code, work from the supplied material. Only inspect a repository
when it is part of the assignment. A software topic or a script used to answer
a business question alone does not start this workflow.

## Implementation and verification

- In a repository, read the relevant rules, controlling sources, target code,
  callers and tests before editing.
- Preserve unfinished user changes. For manual work, use the canonical checkout
  and sequence overlapping edits. An authorized managed runtime owns any
  temporary isolation it requires.
- Keep the diff within the declared objective and allowed paths. Reuse existing
  code before adding abstractions or dependencies.
- Check the exact deliverable with the smallest relevant check allowed.
  Exercise the behavior and a meaningful edge case where practical. Respect
  instructions limiting execution or edits. State any material untested outcome.
- For a unified diff, use the repository root. Outside a repository, use
  the named source folder. Make the `a/` and `b/` paths relative to that
  directory, independent of where the patch is saved. Generate from the
  actual before and after text, preserving line endings. Require real
  nearby context when available (for example `difflib.unified_diff` with
  `n=1`). If a hunk fails, regenerate from source. Removing context can
  silently move an insertion to the end of the file. When permitted,
  check in that directory without applying the patch, even for one file.
  Keep Git's path checks enabled. Reject any offset and regenerate. For
  UTF-8 source in Python, pass bytes to preserve newlines on Windows:

  ```python
  import os, subprocess, sys
  data = patch.encode("utf-8")
  res = subprocess.run(
      ["git", "apply", "--check", "--verbose", "-"], input=data,
      capture_output=True, env={**os.environ, "LC_ALL": "C"},
  )
  if res.returncode or b"(offset " in res.stderr:
      sys.stderr.buffer.write(res.stderr)
      raise SystemExit(res.returncode or 1)
  sys.stdout.buffer.write(data)
  ```

  Repair failures and recheck. For a patch file, write the checked bytes
  directly and verify the saved file matches them.

  For an inline patch, display only the successful command's literal stdout.
  With `exec_command`, use `text(result.output)`. Serializing the whole
  result with `text(result)` or `JSON.stringify(result)` escapes backslashes
  and newlines. If you have serialized output, decode the envelope first.
  Copy the full text into one fenced `diff` block with the closing fence on
  its own line. Compare the added, removed and context lines against stdout,
  preserving every backslash, including consecutive ones. Never apply a
  blanket escape replacement. Do not add headers or rely on `--recount`.
  When execution or the base is unavailable, make no claim of validation.
- Run trusted validation commands bound to the exact candidate head. A nonzero
  process exit is failure regardless of assertion text.
- Review the exact diff. For automated campaigns, freeze the required finding
  set, follow the campaign's repair limits, and rerun its declared validation.
  For manual work, address relevant findings within the current task and rerun
  affected checks when changes warrant it.
- For automated campaigns, publish only the frozen reviewed head through the
  campaign engine outbox. Manual delivery follows the current user authorization
  and repository checks and does not require a campaign.
- Manual tasks do not require volatile Git state. Automated tasks require a
  current actor lease from the executable engine.
- Stop work immediately when the user says STOP. For an active automated
  campaign owned by this task, cancel it through `campaign_engine/cli.py cancel`.
  Manual work does not require a campaign command. Do not resume a cancelled
  campaign from another task or branch.

For workspace isolation, implementation planning, fault isolation, test-first
work, delegated changes, review feedback or branch integration, use the applicable section of
[Repository work](references/repository-work.md) within the current assignment.

Lifecycle details belong only to `campaign_engine/reducer.py`, not this skill.

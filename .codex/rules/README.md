# Codex Rules Templates

This folder contains optional command approval rules for Codex.

Rules control which commands Codex can run outside the sandbox. The Coding OS
installer manages the universal policy block when you explicitly request it.

## Use

1. Review [the command approval rules](default.rules).
2. Follow the [Codex rules guide](../../docs/codex-rules.md) to install the
   managed universal block or add selected rules to a trusted project.
3. Restart Codex.
4. Test important rules with `codex execpolicy check` when the Codex CLI is available.

## Scope

The template prompts or blocks common high-risk commands:

- recursive deletion
- hard reset and broad git cleanup
- git push
- package installation
- database migrations
- cloud deployment
- infrastructure changes
- environment and `.env` reads

Check the rule syntax against the Codex version where you plan to use it.

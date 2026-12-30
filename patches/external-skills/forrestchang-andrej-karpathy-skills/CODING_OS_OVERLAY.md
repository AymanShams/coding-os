# Optional Coding OS companion for Karpathy Guidelines

Use this optional companion alongside Karpathy Guidelines. Keep the upstream
skill intact and use this file for Coding OS workflow guidance.

## Attribution

Forrest Chang turned Andrej Karpathy’s observations into the four upstream
guidelines reflected in items 1–4 below. The MIT declaration applies to Chang’s
upstream skill. Items 5–12 translate ideas from Mnimiy’s May 9, 2026 extension
into practical Codex guidance.
[Chang’s Karpathy Guidelines](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/skills/karpathy-guidelines/SKILL.md) · [Upstream MIT declaration](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/README.md#license) · [Mnimiy’s article](https://x.com/Mnilax/status/2053116311132155938)

## Apply the guidance in Codex

1. Confirm the requirement and resolve any assumption that could change the implementation.
2. Prefer the smallest implementation that handles the supported cases.
3. Limit the edit to the requested behavior and preserve existing callers.
4. Define what evidence will establish success before making the change.
5. Put checks that must return the same result for the same inputs into code or tests.
6. Bound investigations and stop at a checkpoint if further attempts repeat the same failure.
7. Bring conflicting repository conventions to the decision owner before combining approaches.
8. Trace the relevant entry points, dependencies, and tests before editing.
9. Exercise the changed behavior and a representative failure case when practical.
10. Verify dependent steps as they finish and review the diff at each handoff.
11. Follow established repository patterns when they satisfy the requirement.
12. Report failed checks with their observed effects and the remaining work.

## Work within the repository’s instructions

- Read the applicable `AGENTS.md` and use the relevant skills for repeatable work.
- For authorized manual work, follow the user’s request and the repository’s Git and validation practices.
- For an approved automated campaign, follow the campaign engine’s recorded action and use its receipts for lifecycle and publication decisions.
- Check `git status` and the actual diff before reporting completion. Keep secrets and production data out of requests sent to external agents.
- Review a third-party skill’s license and fit before installing it. Use other collections as references.


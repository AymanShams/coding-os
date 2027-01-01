# First Codex Prompt

## Supervised change

~~~text
Use the project's instructions and the applicable Coding OS skills. In the
existing repository, make the following change within the limits I specify.

Requested behavior
{{what_the_user_should_be_able_to_do}}

Evidence of success
{{representative_input_expected_result_and_behavior_to_preserve}}

Limits
{{areas_excluded_and_actions_requiring_further_permission}}

Preserve unfinished changes. Inspect the current behavior and direct tests.
Verify the result at the entry point users use and report the exact candidate
and inputs checked. If prior work exists, reconcile it with the current Git
state and identify remaining validation.
~~~

## Documentation intake

Use this intake only for a requested software documentation set. Give a single brief, PRD or plan directly to its specialist.

```text
Use $codex-coding-os-master and $new-project-documentation-system.

Help me turn this idea or existing repository into stable project documentation before implementation.

My idea:
{{write_the_idea_here}}

Known context:
- Repository or source path:
- Target users:
- Problem:
- Desired outcome:
- Product surface:
- Data and integrations:
- Deadline:
- Budget or hosting constraints:
- Explicit non-goals:

Documentation work:
1. Reuse confirmed decisions and the existing `project-documentation-manifest.json`. If absent, create it as a documentation ledger with `execution_authority: false`.
2. Inventory and classify the sources.
3. Resolve conflicts using the strongest applicable source. Ask only about consequential choices still open. Pause affected sections and continue independent drafts.
4. Create a project brief.
5. Create the requested product documents, including PRD, app flow, tech stack, frontend guidance, backend structure, implementation plan, and any other source-supported artifact.
6. Treat generated documents as drafts until I approve them.
7. Create a source-locked TDD and alignment review after the controlled documents are approved.
8. Create stage-appropriate repository documentation and root/scoped agent instructions.
9. Run the documentation manifest and filled-artifact validators.
10. Report documentation completion separately from product implementation and campaign status.

Rules:
- Do not invent requirements or material decisions.
- Derive routine technical choices from existing sources. Label material assumptions.
- Preserve existing repository work.
- Do not store volatile campaign state in Git.
- Do not treat current-state files, active-slice files, work summaries, reviews, branches, pull requests, or chats as execution authority.
- Do not start implementation until I explicitly request manual coding or approve an exact automated campaign specification digest.

When the requested documents are ready, identify any consequential decision still needed for those documents. Leave implementation to my instructions.
```

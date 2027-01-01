# Codex Coding OS

Codex Coding OS helps you turn a software request into a working change,
verify the behavior people will use, and resume unfinished work. Install Core
for supervised Codex work. Choose Full when an approved unattended campaign
needs durable execution limits, recovery, or cancellation.

Consider three requests about the same checkout page.

| Request | What to deliver | How to check it |
|---|---|---|
| “Review whether we should offer guest checkout.” | A recommendation weighing conversion, repeat purchases and support costs. | Check where customers leave and which assumptions could change the decision. |
| “Add guest checkout.” | A working purchase path that preserves sign-in for returning customers. | Complete a guest order and a signed-in order. Check the resulting orders. |
| “Find defects in guest checkout before launch.” | Reproducible failures, their customer impact and the fixes that matter most. | Test cases such as a declined payment followed by a retry. Verify that the customer is charged only once. |

The requested outcome determines the role. A spreadsheet, source file or
technical tool can help answer a business question without turning it into
an engineering project or a compliance audit.

[Getting started](docs/getting-started.md) · [Philosophy](docs/philosophy.md) · [Releases](https://github.com/AymanShams/coding-os/releases)

## Install Core

Core provides the skill catalogue, templates and guidance for supervised
development. It excludes the campaign runtime, hook, database initialization
and managed campaign policy. The supervised workflow works with a single
model.

To ask a terminal-enabled agent to install Core for Codex on this account,
give it this prompt:

~~~text
Install Coding OS Core for Codex in my operating-system account. Use the latest
stable AymanShams/coding-os release that supports Core. Obtain its release ZIP,
matching SHA-256, source commit and bundle identity. Verify the ZIP against the
release checksum, then use the documented archive-mode installer. Preview once
and apply once if the plan is unambiguous.
Preserve my existing skill overrides, local changes and any Full installation.
Stop and explain if trust information is missing, Core is unavailable, the
preview shows a conflict, the intended result is unclear or an attempt fails.
Report the outcome without retrying.
~~~

Follow the [verified ZIP instructions](docs/getting-started.md#install-from-a-release-zip)
or use an exact clean tagged Git checkout. Run from the verified source root.
On Windows, preview the installation in PowerShell.

~~~powershell
$SourceCommit = (git rev-parse HEAD).Trim()
$BundleDigest = (Get-Content .\install-bundle.manifest.json -Raw | ConvertFrom-Json).aggregate_sha256
$Install = @{
  ExpectedSourceCommit = $SourceCommit
  ExpectedBundleSha256 = $BundleDigest
}
.\scripts\install.ps1 @Install -Profile Core -DryRun
~~~

If the preview matches the intended source and ownership, run
`.\scripts\install.ps1 @Install -Profile Core`. On Linux and macOS, select Core
using the same release identity.

~~~bash
source_commit="$(git rev-parse HEAD)"
bundle_digest="$(python3 -c 'import json; print(json.load(open("install-bundle.manifest.json"))["aggregate_sha256"])')"
bash ./scripts/install.sh --profile core --dry-run \
  --expected-source-commit "$source_commit" --expected-bundle-sha256 "$bundle_digest"
~~~

Repeat without `--dry-run` to apply the plan. For all options, run
`Get-Help .\scripts\install.ps1 -Full` or `bash ./scripts/install.sh --help`.
The installer uses the operating-system account profile's `.codex` directory,
and any other skills root is rejected. An upgrade without a profile preserves
the installed choice. For compatibility the existing command without a profile
selects Full on a fresh account. Core can be promoted to Full. Direct conversion
from Full to Core is unsupported in v1.7.0.

## Complete a supervised change

Open your project in Codex and describe the outcome in your own words. For
example, ask Codex to keep zero quantities in exported CSV rows, leave missing
quantities blank, and show the result of exporting both values through the same
entry point customers use. Include the existing project requirements and any
limits on edits or delivery.

1. Inspect the implementation, callers and tests. Preserve unfinished changes.
   Use coding discipline and the specialists the change needs.
2. Verify the behavior at the entry point users use. Record the input, expected
   output, observed result and revision or working-tree changes tested.
3. For consequential work, give an independent reviewer the original
   requirement and exact candidate. Resolve material findings and rerun the
   affected checks.
4. To resume, use the current request, Git state and observed validation. A short
   handoff can help locate work and decisions.

The [worked CSV examples](docs/worked-examples.md) cover a fix, a multi-session
feature, and an approved unattended campaign. The
[skill inventory](docs/full-skill-inventory.md) covers specialist dependencies.

## How we work

- **Keep the original request in view.** Carry the intended outcome, audience,
  controlling sources and agreed constraints through handoffs. Apply corrections
  to the parts they change. Preserve unrelated work. An example of a failure
  helps diagnose the problem without becoming a new assignment.
- **Ask about decisions that matter.** Resolve routine implementation choices
  from the project. Ask when a missing decision could change customer behavior,
  spending, priorities or a consequential commitment.
- **Match the depth to the decision.** For a comparison, explain the trade-offs
  and recommend a choice. For a requested challenge, test assumptions, evidence
  and failure modes. Use controlled-document conventions when a document
  prescribes, authorizes or controls work.
- **Verify the result people will use.** Check the actual output against the
  request. A passing build cannot tell you whether a customer can finish an
  order. Keep routine checks in the background and state any material gap.
- **Recover within scope.** When a method fails, try another authorized route.
  Continue independent work and name what remains blocked. If a write may
  already have happened, check the destination before attempting it again.

### When the same request changes hands

Suppose a team decides to offer guest checkout on the web and keep sign-in
on mobile. The launch note should say who can use it and when. The support
reply should tell a customer how to place an order on their device. If the
launch date changes, update both replies. Include the reason for the change
only where it helps the reader act or answers a question they asked.

When the team requests code, use the [coding skill](.agents/skills/ai-coding-discipline/SKILL.md)
and the specialist the change needs. A React rendering problem calls for
React guidance. A decision about whether to fund the redesign still needs
a business case.

If the team requests a patch, check what they will receive. Generate the
diff from the original and revised files. When the source and permissions
allow, check it from the directory where the recipient will apply it.
Confirm that the change lands in the intended location and preserve the
checked text in the reply or file.

### Choose how to execute

| Mode | When to use it | What directs the work |
|---|---|---|
| Ordinary Codex task | A decision, analysis, draft or directly requested software change. | The current request, relevant instructions, project sources and permissions. For manual code changes, use the canonical checkout and preserve unfinished work. |
| Automated campaign | Work that needs to survive restarts with fixed scope, bounded attempts, independent review and explicit delivery limits. | An approved specification, the engine and its persistent store. The managed runtime owns any temporary isolation it needs. |

A manual task can involve substantial engineering without requiring a campaign.
Codex discovers relevant skills natively. A skill supplies a method. It cannot
approve a purchase, authorize a push or expand the assignment. The engine
manages automated campaigns. It does not run ordinary Codex conversations.

The engine decides which step comes next and records progress in SQLite.
Repository state files, handoffs, comments, branch names, and caller-declared
roles do not authorize or block work.

## Install Full for unattended campaigns

Use Full when the user explicitly wants an assignment to continue unattended
with its scope, attempts and stopping decisions preserved across interruptions.
Full installs the campaign runtime and campaign hook, initializes the external
SQLite store, and records the runtime pin.

Select `-Profile Full` or `--profile full` with the verified source and
identity above. A verified release ZIP uses archive mode and preserves
universal policy. Changing managed universal policy requires verified tagged
source and explicit authority. See [Getting Started](docs/getting-started.md)
for complete options and [campaign host prerequisites](docs/getting-started.md#campaign-host-prerequisites).

Universal policy handling is tri-state. Omitting both policy action flags
preserves a previously managed global `AGENTS.md` and `default.rules` unchanged.
Explicit removal uses `-RemoveUniversalPolicy` on PowerShell or
`--remove-universal-policy` on Linux and macOS. Explicit installation uses
`-InstallUniversalPolicy` or `--install-universal-policy` together with a policy
authority source and reference. A campaign publication authority additionally
binds the campaign ID, node ID, authority epoch, cancellation epoch, exact
candidate source commit, and the `EXACT_FILE_REPLACE` effect. Legacy archival is
separately opt-in and keeps the source bytes unchanged.

### What a campaign can deliver

- **Local completion.** A [local-only campaign](docs/campaign-engine.md#local-implementation-campaigns)
  can finish after validation and independent review without publishing anything.
- **Several independent changes.** A [local portfolio](docs/campaign-engine.md#finite-local-portfolios)
  groups 2 to 32 local campaigns with separate worktrees and disjoint
  write paths under one approval. Each retains its own budget, results and
  stopping conditions. Integration remains a separate decision.
- **A published result.** When delivery is authorized, verify the target and
  the exact revision that reached it. Distinguish a local commit, a pushed
  branch, a merged change and a live installation.

The [system scope](docs/system-scope.md) describes the controlled delivery
trials and their limits. Compare actual outcomes, total usage including failed
attempts, and founder interventions before claiming savings.

## Engine

One immutable campaign specification binds the repository, worktree, branch,
base commit, allowed paths, finite dependency graph, validation commands,
reviewers, budgets, stop conditions, runtime pin, and publication authority.

The implementation lives in `scripts/agent/campaign_engine/`:

| Component | Responsibility |
|---|---|
| `model.py` | Immutable campaign contracts and typed state |
| `reducer.py` | The single pure lifecycle reducer |
| `store.py` | Durable SQLite state, revisions, fencing, leases, outbox, and evidence |
| `admission.py` | Exact repository, worktree, remote, base, scope, and installed-runtime checks |
| `supervisor.py` | Deterministic graph selection, worker dispatch, validation, waiting, recovery, and cancellation |
| `host.py` | Native idle-task creation, bind-before-turn, write boundaries, interruption, and receipts |
| `evidence.py` | Trusted command execution and exact-head evidence |
| `effects.py` | Idempotent push, pull request, comment, merge, and exact-file effects |
| `legacy.py` | Read-only inspection and evidence-preserving legacy archival |
| `cli.py` | Public executable interface |

The formal model is in `formal/Campaign.tla`. The executable reducer remains
the implementation authority.

## State and runtime identity

Volatile execution state is stored only at:

```text
%USERPROFILE%\.codex\coding-os-state\campaigns.sqlite3
```

The installed runtime is pinned by all six fields below:

- source commit
- bundle digest
- install transaction
- protocol version
- schema compatibility
- host capability probe version

Admission, approval, lifecycle resumption, action authorization, reconciliation,
and `doctor` reject an incomplete or mismatched pin. Cancellation remains
available so STOP cannot be blocked by a damaged runtime.

## Public commands

Use the installed executable:

```powershell
$Engine = "$env:USERPROFILE\.codex\coding-os\scripts\agent\campaign_engine\cli.py"
python -B $Engine --json doctor
python -B $Engine --json prepare --spec .\proposed.json --repository C:\path\to\project --output .\campaign.json
python -B $Engine --json admit --spec .\campaign.json
python -B $Engine --json approve --campaign-id '<id>' --specification-digest '<digest>'
python -B $Engine --json run --campaign-id '<id>'
python -B $Engine --json status --campaign-id '<id>'
python -B $Engine --json cancel --campaign-id '<id>'
python -B $Engine --json reconcile --operation-id '<operation-id>'
python -B $Engine --json legacy inspect --source "$env:USERPROFILE\.codex\case-state"
```

`prepare` derives engineering values and source bindings without starting a
campaign. The command examples are an agent reference. The founder approves
the outcome, cost, and delivery scope described in [Getting Started](docs/getting-started.md).

`run` advances until a named external event or terminal result. It does not
poll indefinitely. Every autonomous operation spends its durable budget token
before execution.

### Inspect an installation or upgrade

From a verified release ZIP or source checkout, run
`python -B scripts/inspect_install.py` and review its JSON profile and
integrity findings. Exit code 0 means the inspection completed and can include
detected drift. Exit code 1 means the inspection was incomplete. See
[inspect, upgrade and remove](docs/getting-started.md#inspect-upgrade-and-remove)
for recovery and legacy replacement instructions.

On Full, the installed `doctor` command can additionally verify the runtime and
store integrity. The default check runs no model turns and reports live skill
discovery as `not_checked`.

To test skill selection, try the three checkout requests above in separate
fresh chats against a disposable project. Leave skill names out of the prompts.
Check both the skill used and the answer or change it produced. The first
request should yield a business decision. Only the second asks for a code
change. The third calls for evidence of defects.

## Worker authority

Automated workers are created as idle native Codex tasks. The engine verifies
the returned native task identity, worktree, and sandbox, commits that exact
binding to SQLite, and only then starts the first turn.

- Implementers and the one combined repair receive only approved writable paths.
- Parents, reviewers, and closure reviewers receive read-only sandboxes.
- One-use leases bind the actor, native task, authority epoch, cancellation
  epoch, fencing epoch, repository, worktree, candidate head, and scope.
- Late or stale results are rejected.

Caller-declared roles, prompt text, process names, and lease-shaped strings are
not authority by themselves.

## Capability routing and security

Codex uses native skill discovery. The [v1.5.0 router source](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-routing)
is available for historical reference. Installation leaves the retired router inactive.
Manual tasks need no catalogue lookup or routing receipt.

Codex Security supplies 13 plugin-managed security workflows. Supabase and Neon
Postgres supply their own provider skills and connectors. These third-party
capabilities stay managed by Codex and are never copied into this repository.
The repository bundles provider-neutral security guidance, including PostgreSQL
roles, grants, row-level security, views, privileged functions, and regression
tests.

Secure-by-default guidance supports implementation that changes an actual auth,
permission, secret, public-endpoint, database-access, or frontend security
boundary. A Codex Security scan is selected only from explicit scan or finding
intent and the real review surface.

See [Security Capability Operating Model](docs/security-capability-operating-model.md)
for the complete skill map, selection rules, provider composition, fallback
limits, and retired-router migration.

## Validation and review

Campaigns distinguish three situations that can look like a request to try again.

| Situation | What can happen next |
|---|---|
| A commit was required, but the worker produced none. | If explicitly enabled and budgeted, one retry is possible when the original revision is still clean and the worker performed only verified reads or took no actions. Streamed tool actions count even when the final event omits them. A possible write blocks this retry. |
| A candidate failed a recognized acceptance assertion. | An approved correction allowance can fund one correction and a fresh validation run. A prior read-only retry does not consume that correction. A tool failure alone does not qualify. |
| Independent review found blocking defects. | One authorized repair can address the frozen set together, followed by full validation and closure review. A nonblocking observation does not open a new repair cycle. |

The trusted runner executes admitted commands without a shell and binds each
result to the exact executable, argument array, working directory, environment
allowlist, timeout, output limit, candidate head, worktree condition, and
required exit code. A nonzero process exit is failure even when output contains
passing assertions.

Reviewers evaluate the same frozen revision. For a software pass they identify
the behavior examined and cite the matching validation result.
When features interact, test the combined change against its intended target.
For multi-node merges, identify the [integration node](docs/campaign-engine.md#verifying-a-combined-release)
so that intermediate work stays local.
For example, after two reschedules and a retry, check that a single-charge
booking still has one charge, one occupied slot and the correct displayed total.
A portfolio of independent local results does not establish combined delivery.
Defects left unresolved or introduced
by the repair fail that node. A separately authorized
[review of an existing candidate](docs/campaign-engine.md#review-a-validated-commit-after-a-failed-review)
can recover an eligible failed review without reopening the original campaign
or resetting its budget.

## External effects

Manual publication follows the current request, repository checks and
permissions. For campaigns, the engine records pushes, pull requests,
comments and merges under stable operation IDs in a durable outbox.

```text
PREPARED -> EXECUTING -> CONFIRMED | FAILED | AMBIGUOUS | CANCELLED
```

An ambiguous mutation is reconciled by querying the external system. It is
never blindly repeated. Publication stays bound to the frozen candidate head
and the immutable required-effect sequence.

## STOP

Stop manual work immediately when asked. For an active campaign, use its
installed cancellation command. `cancel` durably increments the cancellation
epoch, cancels queued nodes,
invalidates leases, interrupts owned workers and process trees, prevents new
effects, rejects late results, reconciles uncertain effects, and ends the
campaign in `CANCELLED`. Restart recovery never resumes a cancelled campaign.

## Legacy engine retirement

`scripts/agent/case_state.py` is a permanent command stub. Every former mutation
returns `LEGACY_ENGINE_RETIRED` with exit code 78. The new engine never imports
or calls the retired engine.

Legacy state is copied into a verified read-only archive. Unresolved cases are
classified `LEGACY_ARCHIVED_UNRESOLVED`. Historical records are never activated
inside the new store and never translated into a new outcome.

Version 1.0 retired the former case registration and transition commands,
controller and broker lifecycle authority, actor-binding authority, review and
repair generation, session-state gates, current-state equality, active-slice
permission, handoff authority, path-only classification, anti-loop lifecycle
authority, and direct installed mutation rules.

Those paths were retired because they could form several competing authorities.
Stale repository or session metadata could disagree with the real Git head,
worker identity, review evidence, or external effect and then falsely stop work,
falsely permit work, or create another support cycle. The replacement puts every
lifecycle transition in one pure reducer, every volatile decision in one
external SQLite store, and every publication mutation behind one durable,
reconcilable outbox.

The denial stub is not a compatibility engine or fallback. What remains is
deliberately narrow: read-only legacy evidence, stable product specifications,
and exact-file replacement verification owned by the new engine. See
[Legacy Case Engine Retirement](docs/case-state-contract.md) for the complete
boundary and [Getting Started](docs/getting-started.md) for the 0.x upgrade.

## Repository adapters

Product repositories that opt into managed campaigns can use thin clients that
call the installed engine. Hosted checks never read live local SQLite state.
This repository's workflow has six job categories:

- `product-quality`
- `product-tests`
- `product-acceptance`
- `requested-documentation`
- `coding-os-adapter`
- `pr-metadata`

The three operating systems expand this repository’s six categories into
eight checks. For an authorized campaign merge use the exact required names
reported for the destination, including `product-acceptance (windows-latest)`,
`product-acceptance (ubuntu-latest)` and `product-acceptance (macos-latest)`
here. An empty list cannot establish that the checks passed. Local-only work
has no merge step.

Only explicitly requested documentation is checked by
`requested-documentation`. Adapter failures report adapter status and do not
claim that product behavior is defective.

## Comparing delivery effort

Use the optional [outcome comparison](docs/campaign-engine.md#optional-usage-comparison)
to compare similar changes. It includes failed attempts, retries and repair work,
and keeps measured token usage separate from the time you spent. A completed
campaign alone does not prove that the customer accepted a change.

## Development validation

Preparation fills omitted roles from the live model catalogue before approval.
Direct admission requires a complete set of supported choices.
Campaign specifications may select explicit native actor models and reasoning
efforts through an immutable `model_policy`. See the [model-selection contract](docs/campaign-engine.md#native-actor-model-selection).
Model choices apply to approved campaign roles and can include a specific
reviewer. The engine checks the model and reasoning effort before starting a
turn. A mismatch stops dispatch. Changing a campaign policy requires approval
of the revised specification.

The installed CLI can verify a policy using idle threads without a campaign
or model turn:

```powershell
python -B "$env:USERPROFILE\.codex\coding-os\scripts\agent\campaign_engine\cli.py" --json models --repository-root . --policy model-policy.json --verify-bindings
```

Run the focused engine suite first:

```powershell
python -B -m unittest tests.test_campaign_model_reducer -v
python -B -m unittest tests.test_campaign_store -v
python -B -m unittest tests.test_campaign_runtime_components tests.test_campaign_model_selection -v
```

Then run the repository pack validation and installer tests:

```powershell
.\scripts\validate-pack.ps1
python -B .\tests\test_install_transaction.py
.\tests\install-uninstall-smoke.ps1
```

The incident corpus is indexed at `tests/fixtures/incidents/index.json`. Every
indexed incident has one historical-failure fixture and one opposite-case
fixture.

## Source map

- [Campaign engine contract](docs/campaign-engine.md)
- [Legacy case engine retirement](docs/case-state-contract.md)
- [Getting started](docs/getting-started.md)
- [Review doctrine](docs/review-doctrine.md)
- [Security capability operating model](docs/security-capability-operating-model.md)
- [System scope](docs/system-scope.md)
- [Full skill inventory](docs/full-skill-inventory.md)
- [Publishing checklist](docs/publishing-checklist.md)
- [Changelog](CHANGELOG.md)

## Releases and build checks

- [GitHub Releases](https://github.com/AymanShams/coding-os/releases) for tagged versions, release notes, and downloads
- [GitHub pull requests](https://github.com/AymanShams/coding-os/pulls)
- [GitHub Actions](https://github.com/AymanShams/coding-os/actions)

## Package inventory

- [Bundled skills](docs/full-skill-inventory.md) for skill descriptions and origins
- [`pack.manifest.json`](pack.manifest.json) for package membership and version
- [`install-bundle.manifest.json`](install-bundle.manifest.json) for installed files and the bundle digest

## License

See `LICENSE.md`, `COMMERCIAL-USE.md`, `NOTICE.md`, and
`THIRD_PARTY_SKILLS.md`.

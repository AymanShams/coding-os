# Getting Started

Describe the customer behavior you want to change and point the agent to the
existing project requirements. Include any agreed spending or delivery limits.
The agent should prepare engineering details and ask only about unresolved
business choices. For example:

> Correct the order summary so refunds reduce the total and zero-value orders
> still count. Use the existing requirements and tests. Show the result for
> normal orders, refunds, and an empty order list before delivery.

Open the project in Codex. Use the current request, repository evidence and
relevant skills to make and verify the change. The
[worked examples](worked-examples.md) show how to complete a first change and
resume unfinished work. [Philosophy](philosophy.md) explains the working
agreement.

## Install an exact source commit

Select Core for supervised work and Full for approved unattended software
campaigns. Both install the shared skill catalogue. Full also installs the
campaign runtime, hook and compatibility client, and initializes the external
store. Core skips these runtime actions and leaves managed policy alone.

The package requires Python 3.11 or newer. The source checkout path requires
Git. Full campaign execution has additional
[host prerequisites](#campaign-host-prerequisites).

Choose the tag you want from [GitHub Releases](https://github.com/AymanShams/coding-os/releases)
and check out that tag in a clean [Coding OS repository](https://github.com/AymanShams/coding-os).
Run the source checkout commands below from the repository root. If you have
only a release ZIP, follow [Install from a release ZIP](#install-from-a-release-zip).

Codex discovers installed skills natively. The package keeps the retired
router inactive. The `doctor` command reports `native_skill_discovery` as
`not_checked` because only a running Codex task can show which skill Codex
selects. To verify selection, start a fresh task with a representative request
and check which skill Codex actually uses.

Use a clean checkout at the tag or commit you intend to install. On Windows,
preview the installation in PowerShell.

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

Repeat without `--dry-run` after checking the preview. An omitted profile
preserves an existing choice and defaults to Full on a fresh account.

### Install Full with optional managed policy

Select `-Profile Full` or `--profile full` with the same source identity. Use
an exact clean tagged Git checkout to install the optional managed universal
policy with explicit authority. For example, from PowerShell:

~~~powershell
.\scripts\install.ps1 @Install -Profile Full `
  -InstallUniversalPolicy `
  -PolicyAuthoritySource explicit-user-approval `
  -PolicyAuthorityReference "approved-tagged-installation"
~~~

On Linux and macOS, add `--install-universal-policy`,
`--policy-authority-source explicit-user-approval` and
`--policy-authority-reference approved-tagged-installation` to the verified
Full source checkout command when that policy installation is authorized.
The Full transaction installs the campaign hook, initializes the external store,
and records the six runtime pin fields.

`CodexHome` must be the operating-system account profile's `.codex` directory,
`%USERPROFILE%\.codex` on Windows. The public installers reject a command-line
or environment override that resolves elsewhere because the runtime bootstrap
uses that canonical account-profile path. `SkillsRoot` must be
`%USERPROFILE%\.codex\skills`, and any other skills root is rejected. Clean
first installs and current-profile reinstalls or uninstalls need no layout
migration. Pass `-LegacyOverlapMigration` only when upgrading an existing strict
v2 install in that exact nested layout. All other overlapping root layouts
remain invalid.

If a v2 install still lists `external-skill-overlay-pack` as a managed skill,
install [v1.4.3](https://github.com/AymanShams/coding-os/releases/tag/v1.4.3)
first with `-LegacyOverlapMigration` (`--legacy-overlap-migration` in Bash).
Once it records a v3 install manifest, follow the
[current upgrade instructions](#inspect-upgrade-and-remove) for the release that
includes `external-skill-management`. The installer stops if the old managed
skill contains an unrecorded file. Back up local changes before resolving that
ownership conflict.

The complete `runtime_pin` records source commit, bundle digest, install
transaction, protocol version, schema compatibility, and host capability probe
version. The source runtime record and installed bundle must agree with every
field.

When the optional `codex-design-artifacts` or `doc` skill is maintained by an
existing universal or plugin owner, pass `-PreserveSkill` with those exact names
(`--preserve-skill NAME`, repeated as needed, in Bash). The active skill directory
or its existing absence stays unchanged. Stock package files are retained under
the installed support root and remain hash-verified. The existing install
manifest records this ownership and preserves it on subsequent upgrades and
removal. Required managed skills and runtime files cannot use this option.
A modified managed skill without an explicit supported ownership migration stops
the upgrade before replacement unless its complete live tree already equals the incoming verified
bundle. That exact-match repair updates installation provenance without replacing
the identical skill directory. Extra or differing files still stop the upgrade,
and changes after preflight are rejected. Run the dry run first to verify that
boundary.

If the upgrade reports an unowned collision with your own
`external-skill-management` skill, move its entire folder to a backup location
outside `.codex/skills` before retrying. Keep the full folder and its contents.

If the old overlay installer added `CODING_OS_OVERLAY.md` inside a managed
skill such as `ai-coding-discipline`, move that extra file to a backup location
outside the managed skill. Retry after the dry run confirms that the file was
the only conflict. If the dry run still reports changes, preserve those edits
and resolve the ownership conflict before upgrading.

Use `-ArchiveLegacyState` only when the unchanged legacy source at
`$env:USERPROFILE\.codex\case-state` should be ingested as read-only evidence.
Universal policy handling is tri-state. Omitting both policy action flags
preserves a previously managed global `AGENTS.md` and `default.rules` unchanged.
Explicit removal uses `-RemoveUniversalPolicy` on PowerShell or
`--remove-universal-policy` on Linux and macOS. Explicit installation uses
`-InstallUniversalPolicy` or `--install-universal-policy` together with an
explicit policy authority source and reference. Campaign publication authority
also requires the exact campaign ID, node ID, authority epoch, cancellation
epoch, and candidate source commit.

### Install from a release ZIP

Choose a version on [GitHub Releases](https://github.com/AymanShams/coding-os/releases).
Download its ZIP and matching `.sha256` file into the same folder. Open
PowerShell in that folder and have the full source commit from the release notes
ready. The release ZIP has no `.git` directory. Use the release commit as the
source identity and verify the archive against its sidecar.

```powershell
$Version = Read-Host 'Release version without the v prefix'
$ZipPath = (Resolve-Path ".\codex-coding-os-v$Version.zip").Path
$ReleaseCommit = Read-Host 'Full 40-character source commit from the release notes'
$ExpectedZipSha = ((Get-Content "$ZipPath.sha256").Split()[0]).ToLowerInvariant()
$ActualZipSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $ZipPath).Hash.ToLowerInvariant()
if ($ActualZipSha -ne $ExpectedZipSha) { throw "Release ZIP digest mismatch." }

$ArchiveRoot = Join-Path ([IO.Path]::GetTempPath()) ([IO.Path]::GetRandomFileName())
New-Item -ItemType Directory -Path $ArchiveRoot | Out-Null
Expand-Archive -LiteralPath $ZipPath -DestinationPath $ArchiveRoot
Set-Location $ArchiveRoot

$BundleDigest = (Get-Content .\install-bundle.manifest.json | ConvertFrom-Json).aggregate_sha256
.\scripts\install.ps1 `
  -ArchiveMode -Profile Core -DryRun `
  -ExpectedSourceCommit $ReleaseCommit `
  -ExpectedBundleSha256 $BundleDigest
```

Repeat without `-DryRun` after reviewing the plan. Select `-Profile Full`
to install the campaign runtime. On Linux and macOS, download the ZIP and
sidecar into the same directory. From that directory, verify the SHA-256 digest,
then use `unzip` to extract into a clean directory.

~~~bash
read -r -p 'Release version without the v prefix: ' version
archive="codex-coding-os-v$version.zip"
python3 - "$archive" <<'PY'
import hashlib
import sys
from pathlib import Path

archive = Path(sys.argv[1])
expected = Path(f"{archive}.sha256").read_text().split()[0].lower()
actual = hashlib.sha256(archive.read_bytes()).hexdigest()
if actual != expected:
    raise SystemExit("Release ZIP digest mismatch.")
PY
~~~

After a successful digest check, use the same terminal and run:

~~~bash
archive_root="$(mktemp -d)"
unzip -q "$archive" -d "$archive_root"
cd "$archive_root"
read -r -p 'Full 40-character source commit from the release notes: ' release_commit
bundle_digest="$(python3 -c 'import json; print(json.load(open("install-bundle.manifest.json"))["aggregate_sha256"])')"
bash ./scripts/install.sh --archive-mode --profile core --dry-run \
  --expected-source-commit "$release_commit" --expected-bundle-sha256 "$bundle_digest"
~~~

Repeat without `--dry-run` to apply the plan. Select `--profile full` to
install the campaign runtime.

Archive mode preserves universal policy and cannot install or remove it. Use a
verified tagged Git checkout for `-InstallUniversalPolicy` or
`-RemoveUniversalPolicy`.

## Inspect, upgrade and remove

Run this from a verified release ZIP or source checkout, even when the installed
runtime cannot open.

~~~text
python -B scripts/inspect_install.py
~~~

The JSON reports the profile, file integrity, available campaign history and
recovery recommendations. Exit code 0 means the inspection completed. Check
`integrity.status` for drift. Exit code 1 means the inspection was incomplete.
For file diagnosis alone, add `--no-campaign-history`. Inspection does not
change managed files or campaign records. Use the installer preflight to
assess upgrade eligibility.

For a routine upgrade, preview the verified target release with `-DryRun` or
`--dry-run`. Omit the profile to retain the recorded choice. To promote Core
to Full, select Full explicitly. Direct Full-to-Core conversion is unsupported
in this release. Preserve local changes and resolve any ownership conflict
reported by the installer.

The preview sets `legacy_runtime_quiescence_required` when
`-LegacyRuntimeQuiescent` in PowerShell or `--legacy-runtime-quiescent` in
Bash is needed. This can apply to a pre-v1.7
Full runtime or retained campaign history when promoting Core to Full. Before
confirming, stop old campaign processes and pause scheduled and interactive
launchers for the duration. The installer can still block replacement for
active campaign work or unresolved effects. Resolve those through the owning
campaign runtime before you try again.

An admitted draft awaiting approval is tied to the installed Full runtime.
After replacing that runtime, prepare and admit it again if you still want to
run it. Completed records remain in campaign history.

To remove an installation, preview with `.\scripts\uninstall.ps1 -DryRun`
or `bash ./scripts/uninstall.sh --dry-run` from verified source, then apply the
supported uninstall after reviewing the plan. Uninstall removes owned content
and retains campaign records and externally maintained skills. Use the
verified installer's recovery path for an interrupted transaction. Keep the
prior verified release and ownership evidence. Use a tool that supports the
installed version and its pending transactions. Older tools can act on a
pending transaction before checking the installed version.

Full upgrades and interrupted recovery require the existing campaign history
to match the installation. If history is missing or belongs to a different
installation, restore the correct verified backup before retrying. Only an
installation that started without campaign history can initialize it.

### Restore access when a Full installation pointer is missing

From the matching verified release source, run the command below if the
installer reports that its committed pointer is missing. This restores the
original pointer from the completed transaction recorded by the installed
manifest. It leaves existing campaign history unchanged.

```powershell
python -B scripts/install_transaction.py restore-pointer --codex-home "$env:USERPROFILE/.codex" --skills-root "$env:USERPROFILE/.codex/skills"
```

```bash
python3 -B scripts/install_transaction.py restore-pointer --codex-home "$HOME/.codex" --skills-root "$HOME/.codex/skills"
```

The command stops if the pointer already exists, another installation
transaction is unfinished, or the journal, campaign history or files needed
for cancellation cannot be verified. Keep any existing pointer in place. If
the evidence is unavailable, use a verified backup from the same installation.
After restoration, use the installed campaign commands to inspect or stop
work. The ordinary checks on those commands still apply.

## Upgrade from a 0.x installation

Open PowerShell in the clean checkout of the target 1.x release tag. This
command uses that checkout's source commit and bundle digest. It installs the
managed universal policy and archives legacy state if the legacy directory exists.

```powershell
$InstallArgs = @{
  ExpectedSourceCommit = (git rev-parse HEAD).Trim()
  ExpectedBundleSha256 = (Get-Content .\install-bundle.manifest.json | ConvertFrom-Json).aggregate_sha256
  Profile = "Full"
  InstallUniversalPolicy = $true
  PolicyAuthoritySource = "explicit-user-approval"
  PolicyAuthorityReference = "approved-tagged-installation"
}
$LegacyRoot = "$env:USERPROFILE\.codex\case-state"
if (Test-Path -LiteralPath $LegacyRoot -PathType Container) {
  $InstallArgs.ArchiveLegacyState = $true
  $InstallArgs.LegacyStateRoot = $LegacyRoot
}
.\scripts\install.ps1 @InstallArgs
```

Add `-LegacyOverlapMigration` only for an existing strict v2 installation in
the canonical nested layout described above. Do not use it for a clean install
or an existing v3 install.

The upgrade archives old cases as read-only records. Former commands return
`LEGACY_ENGINE_RETIRED`. Open a fresh Codex task after changing managed rules or
skills so the task loads the current policy and available skills. Existing tasks
can retain the task-scoped instructions loaded before the upgrade.

## Enable security plugins

The repository installer does not install or copy Codex-managed plugins. After
the Coding OS install completes:

1. Open Codex Plugins.
2. Install Codex Security.
3. Install Supabase only for a Supabase project.
4. Install Neon Postgres only for a Neon project.
5. Connect only the provider used by the current project.
6. Restart Codex and open a new task.

Use [Security Capability Operating Model](security-capability-operating-model.md)
to select among all 13 Codex Security skills and compose frontend, Supabase,
Neon, or generic PostgreSQL work correctly. The retired router is not included or activated by installation.

## Skill output locations and billing reports

When using `doc`, `pdf`, or `playwright`, specify where to save the output or
use the active project’s convention. An `output/` path in an upstream example
shows one possible location.

For a `vercel-optimize` cost report, use `Total billed: <amount>` with the billed
amount returned for the requested period. Keep the report focused on the
observed amount and any savings supported by the evidence.

## Campaign host prerequisites

These steps apply to Full users preparing to run campaigns. Automated native
workers require a compatible authenticated Codex CLI. Campaign validation
needs Codex's read-only sandbox on Windows, Bubblewrap on Linux, or
`sandbox-exec` on macOS. GitHub delivery also requires authenticated `gh`.

Windows requires an initialized native `elevated` Codex sandbox. With Codex CLI
0.154.0 or a compatible version installed, open PowerShell as Administrator and
run its setup once for the account that will run campaigns:

```powershell
codex sandbox setup --elevated --current-user --codex-home "$env:USERPROFILE\.codex"
if ($LASTEXITCODE -ne 0) { throw 'Windows validation sandbox provisioning failed.' }
```

The [native Windows sandbox documentation](https://learn.chatgpt.com/docs/windows/windows-sandbox)
describes the backend. The [official setup command](https://github.com/openai/codex/blob/rust-v0.154.0/codex-rs/cli/src/sandbox_setup.rs)
provisions it and saves the configuration. Having `codex` on `PATH` alone does
not establish product-file read access.

Codex 0.154.0 performs directory-read grants in a background helper after the
setup request returns. From the verified Coding OS package source, finish this
setup before the first validation. Use the executable from the checksum-verified
official native package, with its sibling `codex-resources` directory intact:

```powershell
$NativeCodex = (Get-Command codex.exe -CommandType Application).Source
$NativeDigest = (Get-FileHash -LiteralPath $NativeCodex -Algorithm SHA256).Hash.ToLowerInvariant()
python -B scripts/prepare_windows_validation_boundary.py `
  --codex-executable $NativeCodex --expected-codex-sha256 $NativeDigest `
  --cwd (Get-Location).Path --output "$env:TEMP/coding-os-native-read-setup.json"
if ($LASTEXITCODE -ne 0) { throw 'Windows native directory-read setup did not complete.' }
```

The command checks the initialized backend, makes one public
[`windowsSandbox/setupStart` request](https://github.com/openai/codex/blob/rust-v0.154.0/codex-rs/app-server/src/request_processors/windows_sandbox_processor.rs),
and waits up to 60 seconds for fresh native read-grant completion matching the
exact helper binary and directory. It runs no model turn or project command.
The JSON receipt retains the source hashes, setup result, log generation, and
failure details. Missing, conflicting, or incomplete evidence stops setup.
This completion check supports the Codex 0.154.0 package layout and log contract.
The paired file-access test below must still pass before starting a campaign.

Linux must also permit Bubblewrap to create unprivileged user namespaces.
On Ubuntu 24.04 and later, an administrator may need to grant `userns` to the
installed Bubblewrap executable through an application-specific AppArmor
profile, as described in the [Ubuntu release notes](https://documentation.ubuntu.com/release-notes/24.04/).
Verify the prerequisite before starting a campaign:

```bash
bwrap --ro-bind / / --proc /proc --dev /dev --unshare-pid \
  --die-with-parent --chdir "$PWD" -- /usr/bin/true
```

The command must exit successfully. Keep the read-only mounts and the host's
system-wide namespace restrictions in place.

## Verify the installed runtime

```powershell
$Engine = "$env:USERPROFILE\.codex\coding-os\scripts\agent\campaign_engine\cli.py"
python -B $Engine --json doctor
```

Use `--live-host-probe` when the native Codex host is available and a live
bind-before-turn proof is required.

The default diagnostic runs no model turns. The live probe runs bounded model
turns in a disposable repository. `doctor` checks runtime and store integrity
and optionally the native host. It does not verify
validation file access.

Before the first campaign, run the file-access boundary test from the root of
the verified source checkout or extracted release ZIP:

```powershell
python -B -m unittest tests.test_campaign_validation_boundary.ValidationBoundaryTests.test_supported_boundary_reads_product_and_denies_engine_state_write -v
```

This test must pass. It reads a disposable product file and verifies that a
write to a separate engine-state marker is denied. A previous successful probe
does not prove that a new project's required tools or acceptance flow work.

## Admit a campaign

Tell the agent the customer outcome, existing project sources, permitted cost
and delivery scope. It should derive file layout, identifiers, test commands,
worktree details, and runtime values. It should ask only about unresolved
customer behavior, priorities, spending, commitments, or consequential actions.
Previously approved choices remain in force until relevant facts change.

The agent can prepare a proposed change before admission:

```powershell
python -B $Engine --json prepare --spec .\proposed.json --repository C:\path\to\project --output .\campaign.json
```

Preparation uses the existing sources and creates no documentation system or
campaign. The proposal must declare each node's source-linked acceptance
scenarios and required tools. See [Campaign Engine Contract](campaign-engine.md)
for those fields and the supported correction policy. The example below is a
technical reference for the agent, not a questionnaire for the founder.

[`templates/campaign.example.json`](../templates/campaign.example.json) illustrates
a prepared local-only specification. It links an outcome to an existing
requirement and test in this repository. The sample expects a commit and
has no authority to publish. Its SHA values and exact model choices are
examples, not portable defaults.

For a proposal, start with your own objective, paths, commands, budget, deadlines
and reviewers. Leave repository and installation identities, working directories
and source hashes for preparation to derive. Omit example model choices to let
preparation fill supported choices, or specify the exact ones you require.
Keep tests that define an expected outcome outside the change scope when possible.
For direct admission use the prepared specification unchanged. A model inspection
of a partial policy alone cannot prove the other roles will run.
Replace the sample `public_key_base64` with the canonical Base64 encoding of an
operator-owned 32-byte Ed25519 public key. Keep its private key outside Git and
outside the installed runtime. Repair and publication authorizations are
one-use external signatures over the engine's canonical receipt. The sample key
and checkout identities are test values. Use the prepared specification with
your own operator key and checkout before running these commands:

```powershell
python -B $Engine --json admit --spec .\campaign.json
python -B $Engine --json approve --campaign-id '<id>' --specification-digest '<digest>'
python -B $Engine --json run --campaign-id '<id>'
```

The admitted repository root, worktree, remote, branch, base commit, installed
source, bundle, transaction, protocol, schema, host capability, graph, scope,
validation, reviewers, budgets, deadlines, and publication sequence are exact.

## Inspect or stop

```powershell
python -B $Engine --json status --campaign-id '<id>'
python -B $Engine --json cancel --campaign-id '<id>'
```

`run` yields at named external events. It never hides an indefinite polling
loop. A cancelled campaign cannot resume automatically after restart.

Omit `--json` from `status` for the business outcome, progress, and reason for
waiting or stopping. Reading status creates no status-only commit or pull
request. A local Git push in a disposable acceptance fixture proves that local
delivery path. It does not prove a merged public release or independent adoption.
The standard effect backend supports `PUSH` to an explicitly authorized local
bare Git repository through its canonical `file://` URL. It verifies the exact
remote and candidate before pushing. Pull requests, comments and merges require
their GitHub provider identity.

## Inspect legacy evidence

```powershell
python -B $Engine --json legacy inspect --source "$env:USERPROFILE\.codex\case-state"
```

Legacy inspection is read-only and cannot create a campaign.

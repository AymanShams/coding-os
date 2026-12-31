param(
  [string]$Install,
  [switch]$ApplyOverlays,
  [switch]$List,
  [string]$TargetSkillsRoot = "$HOME\.agents\skills",
  [switch]$AllowUnpinned
)

$ErrorActionPreference = "Stop"

if ($ApplyOverlays) {
  throw "The -ApplyOverlays option has been retired. Rerun the install without -ApplyOverlays and read docs/coding-guidelines.md for the guidance."
}

function Resolve-InstallPath {
  param([Parameter(Mandatory = $true)][string]$Path)
  $Expanded = [Environment]::ExpandEnvironmentVariables($Path)
  $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Expanded)
}

function Invoke-Git {
  & $Git --no-replace-objects @args
  if ($LASTEXITCODE -ne 0) {
    throw "Git failed (exit $LASTEXITCODE): $($args -join ' ')"
  }
}

function Sync-ExternalRepo {
  param(
    [Parameter(Mandatory = $true)]$Source,
    [Parameter(Mandatory = $true)][string]$ClonePath
  )

  $PinnedCommit = [string]$Source.pinned_commit
  if ([string]::IsNullOrWhiteSpace($PinnedCommit)) {
    if (-not $AllowUnpinned) {
      throw "External source '$($Source.id)' is installable but not pinned. Add pinned_commit to external-skills/manifest.json or rerun with -AllowUnpinned after reviewing upstream."
    }

    $PinnedCommit = $null
    $Revision = 'HEAD'
  } else {
    $Revision = $PinnedCommit
  }

  $NewClone = -not (Test-Path -LiteralPath $ClonePath)
  if ($NewClone) {
    Invoke-Git clone --no-checkout -- $Source.repo $ClonePath | Out-Null
  } elseif (-not (Test-Path -LiteralPath (Join-Path $ClonePath '.git'))) {
    throw "External source cache is not a Git checkout: $ClonePath"
  } elseif (Invoke-Git -C $ClonePath rev-parse --show-prefix) {
    throw "External source cache is inside another Git checkout: $ClonePath"
  }
  Invoke-Git -C $ClonePath fetch --depth 1 origin $Revision | Out-Null
  $CommitRef = if ($PinnedCommit) { $PinnedCommit } else { 'FETCH_HEAD' }
  $ResolvedCommit = Invoke-Git -C $ClonePath rev-parse --verify "${CommitRef}^{commit}"
  if ($PinnedCommit -and $ResolvedCommit -ne $PinnedCommit) {
    throw "External source '$($Source.id)' resolved to $ResolvedCommit instead of pinned commit $PinnedCommit."
  }
  if ($NewClone) {
    Invoke-Git -C $ClonePath checkout --detach $ResolvedCommit | Out-Null
  }
  $ResolvedCommit
}

function Read-GitObject {
  param([string]$Repository, [string]$Command, [string]$ObjectId, [string]$Destination)

  # Use the native byte stream so PowerShell cannot convert binary data or line endings.
  $Start = [Diagnostics.ProcessStartInfo]::new()
  $Start.FileName = $Git
  $Start.WorkingDirectory = $Repository
  $Start.Arguments = "--no-replace-objects $Command $ObjectId"
  $Start.UseShellExecute = $false
  $Start.RedirectStandardOutput = $true
  $Start.StandardOutputEncoding = [Text.UTF8Encoding]::new($false, $true)
  $Process = [Diagnostics.Process]::Start($Start)
  try {
    if ($Destination) {
      $OutputFile = [IO.File]::Open($Destination, [IO.FileMode]::CreateNew)
      try {
        $Process.StandardOutput.BaseStream.CopyTo($OutputFile)
      } finally {
        $OutputFile.Dispose()
      }
    } else {
      $OutputText = $Process.StandardOutput.ReadToEnd()
    }
    $Process.WaitForExit()
    if ($Process.ExitCode -ne 0) {
      throw "Git could not read object $ObjectId (exit $($Process.ExitCode))."
    }
    if (-not $Destination) { $OutputText }
  } finally {
    $Process.Dispose()
  }
}

function Get-SkillPathParts {
  param([string]$Path)

  foreach ($Part in ($Path -split '/')) {
    if (-not $Part -or $Part.IndexOfAny([IO.Path]::GetInvalidFileNameChars()) -ge 0 -or
        $Part -match '[. ]$|^(?:CON|PRN|AUX|NUL|(?:COM|LPT)[1-9\u00b9\u00b2\u00b3])(?:\.|$)') {
      throw "Invalid skill path: $Path"
    }
    $Part
  }
}

function Stage-Skill {
  param([string]$Repository, [string]$Revision, [string]$SkillPath, [string]$Destination)

  $Tree = Invoke-Git -C $Repository rev-parse --verify "${Revision}:$SkillPath"
  $Entries = Read-GitObject -Repository $Repository -Command 'ls-tree -rz' -ObjectId $Tree
  [IO.Directory]::CreateDirectory($Destination) | Out-Null
  foreach ($Entry in ($Entries -split "`0" | Where-Object { $_ })) {
    if ($Entry -cnotmatch '\A100(?:644|755) blob ([a-f0-9]+)\t(.+)\z') {
      throw "Unsupported Git entry in selected skill '$SkillPath': $Entry"
    }
    $Blob = $Matches[1]
    $File = $Destination
    foreach ($Part in (Get-SkillPathParts -Path $Matches[2])) {
      $File = Join-Path $File $Part
    }
    [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($File)) | Out-Null
    Read-GitObject -Repository $Repository -Command 'cat-file blob' -ObjectId $Blob -Destination $File
  }
  if (-not (Test-Path -LiteralPath (Join-Path $Destination 'SKILL.md') -PathType Leaf)) {
    throw "SKILL.md is missing from selected skill '$SkillPath' at commit $Revision."
  }
}

$Git = (Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $Git) {
  throw 'git is required for external skill installation.'
}

$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$ManifestPath = Join-Path $RepoRoot "external-skills\manifest.json"
$ExternalRoot = Join-Path $RepoRoot ".external-sources"
$TargetSkillsRoot = Resolve-InstallPath $TargetSkillsRoot

if (-not (Test-Path $ManifestPath)) {
  throw "External skills manifest not found: $ManifestPath"
}

$Manifest = Get-Content -Raw -LiteralPath $ManifestPath | ConvertFrom-Json

if ($List) {
  $Manifest.sources | Select-Object id, repo, treatment, default_action, pin_status, pinned_commit, reviewed_at, license
  exit 0
}

if (-not $Install) {
  Write-Output "No external skill selected. Use -List to view options."
  exit 0
}

$Source = $Manifest.sources | Where-Object { $_.id -eq $Install } | Select-Object -First 1
if (-not $Source) {
  throw "Unknown external skill source: $Install"
}

if ($Source.treatment -ne "optional-install") {
  Write-Output "This source is marked $($Source.treatment). It will not be installed automatically."
  Write-Output "Repo: $($Source.repo)"
  exit 0
}

$ClonePath = Join-Path $ExternalRoot $Source.id
$Commit = Sync-ExternalRepo -Source $Source -ClonePath $ClonePath
if (-not $Source.expected_skill_paths) {
  throw "No skill paths are listed for external source '$($Source.id)'."
}
[IO.Directory]::CreateDirectory($TargetSkillsRoot) | Out-Null
$StagingRoot = Join-Path $TargetSkillsRoot ".external-skill-install-$([Guid]::NewGuid())"
[IO.Directory]::CreateDirectory($StagingRoot) | Out-Null
try {
  $Prepared = foreach ($RelPath in $Source.expected_skill_paths) {
    $Name = @(Get-SkillPathParts -Path $RelPath)[-1]
    $Staged = Join-Path $StagingRoot $Name
    if (Test-Path -LiteralPath $Staged) {
      throw "More than one selected skill would install into '$Name'."
    }
    Stage-Skill -Repository $ClonePath -Revision $Commit -SkillPath $RelPath -Destination $Staged
    $Target = Join-Path $TargetSkillsRoot $Name
    $Backup = $null
    if (Test-Path -LiteralPath $Target) {
      if (-not (Test-Path -LiteralPath $Target -PathType Container)) {
        throw "The target skill path is not a directory: $Target"
      }
      $Backup = "$Target.backup-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
      if (Test-Path -LiteralPath $Backup) {
        throw "A backup already exists at '$Backup'. Retry after the current second to keep the existing backup intact."
      }
    }
    [pscustomobject]@{ Staged = $Staged; Target = $Target; Backup = $Backup; BackedUp = $false; Installed = $false }
  }

  try {
    foreach ($Skill in $Prepared) {
      if ($Skill.Backup) {
        [IO.Directory]::Move($Skill.Target, $Skill.Backup)
        $Skill.BackedUp = $true
      }
      [IO.Directory]::Move($Skill.Staged, $Skill.Target)
      $Skill.Installed = $true
    }
  } catch {
    foreach ($Skill in $Prepared) {
      if ($Skill.Installed) {
        [IO.Directory]::Move($Skill.Target, $Skill.Staged)
      }
      if ($Skill.BackedUp) {
        [IO.Directory]::Move($Skill.Backup, $Skill.Target)
      }
    }
    throw
  }
} finally {
  # Only remove this invocation's staging directory under the resolved target root.
  $ResolvedStaging = (Resolve-Path -LiteralPath $StagingRoot).ProviderPath
  $ResolvedTarget = (Resolve-Path -LiteralPath $TargetSkillsRoot).ProviderPath
  if ([IO.Path]::GetDirectoryName($ResolvedStaging).TrimEnd('\', '/') -eq $ResolvedTarget.TrimEnd('\', '/')) {
    Remove-Item -LiteralPath $ResolvedStaging -Recurse -Force
  }
}

Write-Output "Installed external skills:"
$Prepared | ForEach-Object { Write-Output " - $($_.Target)" }

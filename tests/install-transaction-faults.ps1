$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Engine = Join-Path $RepoRoot "scripts\install_transaction.py"
$Bundle = Get-Content -Raw -LiteralPath (Join-Path $RepoRoot "install-bundle.manifest.json") | ConvertFrom-Json
$BundleHash = [string]$Bundle.aggregate_sha256
$SourceCommit = (& git -C $RepoRoot rev-parse HEAD).Trim()

function Invoke-Engine {
  param([string[]]$Arguments)
  & python -B $Engine --json @Arguments | Out-Host
  $Code = $LASTEXITCODE
  return $Code
}

function New-SyntheticRoots {
  $Root = Join-Path ([System.IO.Path]::GetTempPath()) ("ccos-hard-fault-" + [guid]::NewGuid().ToString("N"))
  New-Item -ItemType Directory -Force -Path $Root | Out-Null
  return [pscustomobject]@{
    Root = $Root
    Skills = Join-Path $Root "skills"
    Codex = Join-Path $Root "codex-home"
  }
}

$Scenarios = foreach ($ProfileName in @("full", "core")) {
  @{ Profile = $ProfileName; Operation = "install"; Point = "PROMOTION:middle"; ExpectedExit = 86 }
  @{ Profile = $ProfileName; Operation = "install"; Point = "CURRENT_POINTER_COMMITTED"; ExpectedExit = 86 }
  @{ Profile = $ProfileName; Operation = "uninstall"; Point = "PROMOTION:middle"; ExpectedExit = 86 }
}

foreach ($Scenario in $Scenarios) {
  $Roots = New-SyntheticRoots
  try {
    $InstallArgs = @(
      "install", "--source-root", $RepoRoot,
      "--skills-root", $Roots.Skills,
      "--codex-home", $Roots.Codex,
      "--expected-bundle-sha256", $BundleHash,
      "--expected-source-commit", $SourceCommit,
      "--profile", $Scenario.Profile,
      "--archive-mode"
    )
    if ($Scenario.Operation -eq "uninstall") {
      $Code = Invoke-Engine -Arguments $InstallArgs
      if ($Code -ne 0) { throw "Fault precondition install failed." }
    }
    $env:CCOS_INSTALL_TEST_MODE = "1"
    $env:CCOS_INSTALL_TEST_FAIL_AFTER = $Scenario.Point
    $env:CCOS_INSTALL_TEST_HARD_CRASH = "1"
    if ($Scenario.Operation -eq "install") {
      $Code = Invoke-Engine -Arguments $InstallArgs
    } else {
      $Code = Invoke-Engine -Arguments @("uninstall", "--skills-root", $Roots.Skills, "--codex-home", $Roots.Codex)
    }
    if ($Code -ne $Scenario.ExpectedExit) { throw "Expected hard crash exit $($Scenario.ExpectedExit), got $Code." }
    Remove-Item Env:CCOS_INSTALL_TEST_MODE, Env:CCOS_INSTALL_TEST_FAIL_AFTER, Env:CCOS_INSTALL_TEST_HARD_CRASH -ErrorAction SilentlyContinue
    if ($Scenario.Operation -eq "install") {
      $Code = Invoke-Engine -Arguments $InstallArgs
      if ($Code -ne 0) { throw "Install recovery invocation failed." }
      $Current = Get-Content -Raw -LiteralPath (Join-Path $Roots.Codex ".coding-os-install\current.json") | ConvertFrom-Json
      if ($Current.status -ne "committed") { throw "Recovered install did not commit." }
      $Manifest = Get-Content -Raw -LiteralPath (Join-Path $Roots.Codex "coding-os\install-manifest.json") | ConvertFrom-Json
      if ($Manifest.profile -ne $Scenario.Profile) { throw "Recovered install profile mismatch." }
      if ($Scenario.Profile -eq "full") {
        if ($Manifest.runtime_pin.source_commit -ne $SourceCommit) { throw "Recovered install source pin mismatch." }
        if ($Manifest.runtime_pin.bundle_digest -ne $BundleHash) { throw "Recovered install bundle pin mismatch." }
      }
    } else {
      $Code = Invoke-Engine -Arguments @("uninstall", "--skills-root", $Roots.Skills, "--codex-home", $Roots.Codex)
      if ($Code -ne 0) { throw "Uninstall recovery invocation failed." }
      $Current = Get-Content -Raw -LiteralPath (Join-Path $Roots.Codex ".coding-os-install\current.json") | ConvertFrom-Json
      if ($Current.status -ne "uninstalled") { throw "Recovered uninstall did not commit." }
    }
    if ($Scenario.Profile -eq "core") {
      foreach ($RelativePath in @("coding-os-state", "hooks\campaign-engine", "hooks.json")) {
        if (Test-Path -LiteralPath (Join-Path $Roots.Codex $RelativePath)) {
          throw "Core recovery created an unexpected path: $RelativePath"
        }
      }
    }
  } finally {
    Remove-Item Env:CCOS_INSTALL_TEST_MODE, Env:CCOS_INSTALL_TEST_FAIL_AFTER, Env:CCOS_INSTALL_TEST_HARD_CRASH -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $Roots.Root) {
      $ResolvedTestRoot = (Resolve-Path -LiteralPath $Roots.Root).ProviderPath
      if ($ResolvedTestRoot -ne [IO.Path]::GetFullPath($Roots.Root)) {
        throw "Fault root unexpectedly resolved outside its disposable directory."
      }
      Remove-Item -LiteralPath $ResolvedTestRoot -Recurse -Force
    }
  }
}

Write-Output "Transactional hard-crash recovery tests passed."

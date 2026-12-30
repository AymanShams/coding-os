"""Exercise the PowerShell installer against a local pinned upstream."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ID = "forrestchang-andrej-karpathy-skills"
SKILL = "karpathy-guidelines"
OVERLAY = "CODING_OS_OVERLAY.md"
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")
GIT = shutil.which("git")


def snapshot(root: Path) -> dict[str, bytes | None]:
    """Compare file contents and directory presence inside a fixture."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes() if path.is_file() else None
        for path in root.rglob("*")
    }


@unittest.skipUnless(POWERSHELL and GIT, "requires PowerShell and Git")
class ExternalSkillInstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="coding-os-external-skill-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.upstream = self.root / "upstream"
        self.upstream.mkdir()
        self.git("init", "--quiet")
        self.git("config", "user.email", "coding-os-test@example.invalid")
        self.git("config", "user.name", "Coding OS fixture")
        upstream_skill = self.upstream / "skills" / SKILL
        upstream_skill.mkdir(parents=True)
        upstream_file = upstream_skill / "SKILL.md"
        upstream_file.write_bytes(b"# Pinned upstream skill\n")
        self.git("add", "--", "skills")
        self.git("commit", "--quiet", "-m", "pin")
        self.pinned_commit = self.git("rev-parse", "HEAD")
        upstream_file.write_bytes(b"# Later upstream revision\n")
        self.git("commit", "--quiet", "-am", "later upstream")

        self.distribution = self.root / "distribution"
        self.script = self.distribution / "scripts" / "install-external-skills.ps1"
        self.script.parent.mkdir(parents=True)
        shutil.copy2(ROOT / "scripts" / self.script.name, self.script)
        manifest_path = self.distribution / "external-skills" / "manifest.json"
        manifest_path.parent.mkdir()
        manifest = json.loads((ROOT / "external-skills/manifest.json").read_text(encoding="utf-8"))
        source = next(row for row in manifest["sources"] if row["id"] == SOURCE_ID)
        self.assertEqual(source["treatment"], "optional-install")
        self.assertNotIn("overlay_paths", source)
        source.update(repo=self.upstream.as_uri(), pinned_commit=self.pinned_commit)
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.target = self.root / "skills with spaces"

    def git(self, *arguments: str) -> str:
        result = subprocess.run(
            [GIT, "-C", str(self.upstream), *arguments],
            check=True,
            capture_output=True,
            text=True,
            env=self.env,
        )
        return result.stdout.strip()

    def install(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                POWERSHELL, "-NoProfile", "-NonInteractive", "-File", str(self.script),
                "-TargetSkillsRoot", str(self.target), *arguments,
            ],
            capture_output=True,
            text=True,
            errors="replace",
            env=self.env,
            timeout=60,
        )

    def assert_succeeded(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def create_skill(self, name: str, content: bytes) -> Path:
        path = self.target / name
        path.mkdir(parents=True)
        (path / "SKILL.md").write_bytes(content)
        (path / OVERLAY).write_bytes(b"personal companion\n")
        return path

    def test_retired_flag_fails_before_creating_targets_or_cache(self) -> None:
        before = snapshot(self.distribution)
        result = self.install("-ApplyOverlays")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("option has been retired", result.stderr)
        self.assertIn("docs/coding-guidelines.md", result.stderr)
        self.assertFalse(self.target.exists())
        self.assertEqual(snapshot(self.distribution), before)

    def test_legacy_install_command_preserves_existing_files(self) -> None:
        self.create_skill(SKILL, b"# Local edits\n")
        self.create_skill(f"{SKILL}.backup-20260101-010203", b"# Older backup\n")
        self.create_skill("ai-coding-discipline", b"# Managed skill\n")
        self.create_skill("claude-unrelated", b"# Separate personal skill\n")
        before = snapshot(self.root)
        result = self.install("-Install", SOURCE_ID, "-ApplyOverlays")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("option has been retired", result.stderr)
        self.assertEqual(snapshot(self.root), before)

    def test_list_is_read_only(self) -> None:
        before = snapshot(self.distribution)
        result = self.install("-List")
        self.assert_succeeded(result)
        self.assertIn("forrestchang", result.stdout)
        self.assertFalse(self.target.exists())
        self.assertEqual(snapshot(self.distribution), before)

    def test_reference_only_source_is_read_only(self) -> None:
        before = snapshot(self.distribution)
        result = self.install("-Install", "anthropics-skills")
        self.assert_succeeded(result)
        self.assertIn("reference-only", result.stdout)
        self.assertFalse(self.target.exists())
        self.assertEqual(snapshot(self.distribution), before)

    def test_install_keeps_pin_and_leaves_other_skill_folders_intact(self) -> None:
        protected = [
            self.create_skill(name, name.encode())
            for name in ("ai-coding-discipline", "claude-unrelated", f"{SKILL}.backup-old")
        ]
        before = {path: snapshot(path) for path in protected}
        self.assert_succeeded(self.install("-Install", SOURCE_ID))
        self.assertEqual(snapshot(self.target / SKILL), {"SKILL.md": b"# Pinned upstream skill\n"})
        self.assertEqual({path: snapshot(path) for path in protected}, before)
        cached = self.distribution / ".external-sources" / SOURCE_ID
        head = subprocess.check_output(
            [GIT, "-C", str(cached), "rev-parse", "HEAD"], text=True, env=self.env
        )
        self.assertEqual(head.strip(), self.pinned_commit)

    def test_refresh_preserves_customized_destination_in_new_backup(self) -> None:
        target = self.create_skill(SKILL, b"# Local edits\n")
        (target / "personal.md").write_bytes(b"other local material\n")
        old_backup = self.create_skill(f"{SKILL}.backup-old", b"# Earlier backup\n")
        old_contents = snapshot(old_backup)
        target_contents = snapshot(target)
        self.assert_succeeded(self.install("-Install", SOURCE_ID))
        backups = set(self.target.glob(f"{SKILL}.backup-*")) - {old_backup}
        self.assertEqual(len(backups), 1)
        self.assertEqual(snapshot(backups.pop()), target_contents)
        self.assertEqual(snapshot(old_backup), old_contents)
        self.assertEqual(snapshot(target), {"SKILL.md": b"# Pinned upstream skill\n"})

    def test_refresh_rejects_timestamp_collision_without_altering_backup(self) -> None:
        self.create_skill(SKILL, b"# Local edits\n")
        self.create_skill(f"{SKILL}.backup-20000101-001122", b"# Existing backup\n")
        before = snapshot(self.target)
        env = dict(
            self.env,
            CCOS_TEST_INSTALL_SCRIPT=str(self.script),
            CCOS_TEST_SKILL_ROOT=str(self.target),
            CCOS_TEST_SOURCE_ID=SOURCE_ID,
        )
        result = subprocess.run(
            [
                POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
                "function Get-Date { param([string]$Format) '20000101-001122' }; "
                "& $env:CCOS_TEST_INSTALL_SCRIPT -TargetSkillsRoot $env:CCOS_TEST_SKILL_ROOT "
                "-Install $env:CCOS_TEST_SOURCE_ID",
            ],
            capture_output=True,
            text=True,
            errors="replace",
            env=env,
            timeout=60,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("A backup already exists", result.stderr)
        self.assertEqual(snapshot(self.target), before)


if __name__ == "__main__":
    unittest.main()

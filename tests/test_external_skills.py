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
PINNED_FILES = {
    "SKILL.md": b"# Pinned upstream skill\n$Format:%H$\n",
    "references": None,
    "references/bytes.bin": b"\x00\x80\xff\r\n",
}
LATEST_FILES = {**PINNED_FILES, "SKILL.md": b"# Later upstream revision\n"}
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
        (upstream_skill / "references").mkdir(parents=True)
        (self.upstream / ".gitattributes").write_text(
            "SKILL.md export-subst\nbytes.bin export-ignore\n", encoding="utf-8"
        )
        upstream_file = upstream_skill / "SKILL.md"
        upstream_file.write_bytes(PINNED_FILES["SKILL.md"])
        (upstream_skill / "references" / "bytes.bin").write_bytes(
            PINNED_FILES["references/bytes.bin"]
        )
        self.git("add", "--", ".gitattributes", "skills")
        self.git("commit", "--quiet", "-m", "pin")
        self.pinned_commit = self.git("rev-parse", "HEAD")
        upstream_file.write_bytes(LATEST_FILES["SKILL.md"])
        self.git("commit", "--quiet", "-am", "later upstream")
        self.latest_commit = self.git("rev-parse", "HEAD")

        self.distribution = self.root / "distribution"
        self.script = self.distribution / "scripts" / "install-external-skills.ps1"
        self.script.parent.mkdir(parents=True)
        shutil.copy2(ROOT / "scripts" / self.script.name, self.script)
        self.manifest_path = self.distribution / "external-skills" / "manifest.json"
        self.manifest_path.parent.mkdir()
        self.manifest = json.loads(
            (ROOT / "external-skills/manifest.json").read_text(encoding="utf-8")
        )
        self.source = next(row for row in self.manifest["sources"] if row["id"] == SOURCE_ID)
        self.assertEqual(self.source["treatment"], "optional-install")
        self.assertNotIn("overlay_paths", self.source)
        self.set_source(repo=self.upstream.as_uri(), pinned_commit=self.pinned_commit)
        self.cached = self.distribution / ".external-sources" / SOURCE_ID
        self.target = self.root / "skills with spaces"

    def set_source(self, **updates: object) -> None:
        self.source.update(updates)
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def git(self, *arguments: str, repo: Path | None = None) -> str:
        result = subprocess.run(
            [GIT, "-C", str(repo or self.upstream), *arguments],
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
        self.assertEqual(snapshot(self.target / SKILL), PINNED_FILES)
        self.assertEqual({path: snapshot(path) for path in protected}, before)
        self.assertEqual(self.git("rev-parse", "HEAD", repo=self.cached), self.pinned_commit)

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
        self.assertEqual(snapshot(target), PINNED_FILES)

    def test_refresh_excludes_dirty_cache_contents(self) -> None:
        self.assert_succeeded(self.install("-Install", SOURCE_ID))
        cached_skill = self.cached / "skills" / SKILL
        (cached_skill / "SKILL.md").write_bytes(b"# Staged change\n")
        (cached_skill / "staged.md").write_bytes(b"staged addition\n")
        self.git("add", "--", f"skills/{SKILL}", repo=self.cached)
        (cached_skill / "SKILL.md").write_bytes(b"# Unstaged change\n")
        (cached_skill / OVERLAY).write_bytes(b"untracked companion\n")
        (self.cached / ".git" / "info" / "exclude").write_bytes(b"ignored.md\n")
        (cached_skill / "ignored.md").write_bytes(b"ignored file\n")
        cache_before = snapshot(cached_skill)
        index_before = self.git("diff", "--cached", repo=self.cached)
        self.assert_succeeded(self.install("-Install", SOURCE_ID))
        self.assertEqual(snapshot(cached_skill), cache_before)
        self.assertEqual(self.git("diff", "--cached", repo=self.cached), index_before)
        self.assertEqual(snapshot(self.target / SKILL), PINNED_FILES)

    def test_clean_refresh_installs_new_pin(self) -> None:
        self.assert_succeeded(self.install("-Install", SOURCE_ID))
        self.set_source(pinned_commit=self.latest_commit)
        self.assert_succeeded(self.install("-Install", SOURCE_ID))
        self.assertEqual(snapshot(self.target / SKILL), LATEST_FILES)
        [backup] = self.target.glob(f"{SKILL}.backup-*")
        self.assertEqual(snapshot(backup), PINNED_FILES)

    def test_missing_selected_path_preserves_all_installed_skills(self) -> None:
        self.create_skill(SKILL, b"# Local edits\n")
        before = snapshot(self.target)
        self.set_source(expected_skill_paths=self.source["expected_skill_paths"] + ["skills/absent"])
        result = self.install("-Install", SOURCE_ID)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("skills/absent", result.stderr)
        self.assertEqual(snapshot(self.target), before)

    def test_failed_fetch_keeps_target_and_cached_checkout(self) -> None:
        self.assert_succeeded(self.install("-Install", SOURCE_ID))
        target_before = snapshot(self.target)
        cached_skill = self.cached / "skills" / SKILL
        cache_before = snapshot(cached_skill)
        missing_upstream = (self.root / "missing upstream").as_uri()
        self.git("remote", "set-url", "origin", missing_upstream, repo=self.cached)
        result = self.install("-Install", SOURCE_ID)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("Git failed", result.stderr)
        self.assertEqual(snapshot(self.target), target_before)
        self.assertEqual(snapshot(cached_skill), cache_before)

    def test_unpinned_source_requires_opt_in_and_uses_fetched_head(self) -> None:
        self.set_source(pinned_commit="")
        result = self.install("-Install", SOURCE_ID)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("not pinned", result.stderr)
        self.assertFalse(self.cached.exists())
        self.assert_succeeded(self.install("-Install", SOURCE_ID, "-AllowUnpinned"))
        self.assertEqual(snapshot(self.target / SKILL), LATEST_FILES)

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

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import inspect_install as inspector
from tests.test_install_transaction import SyntheticEnvironment, it as installer


def write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_json(path: Path, value: object) -> bytes:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    write(path, data)
    return data


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def records(directory: Path) -> dict[str, bytes | tuple[int, int]]:
    result = {}
    for file in directory.rglob("*"):
        if not file.is_file():
            continue
        name = file.relative_to(directory).as_posix()
        if name.endswith("-shm"):
            # Windows locks a byte range in shared memory while the writer is
            # open. The inspector should leave that shared-memory file alone.
            info = file.stat()
            result[name] = (info.st_size, info.st_mtime_ns)
        else:
            result[name] = file.read_bytes()
    return result


def create_install(root: Path, *, core: bool) -> Path:
    support = root / "coding-os"
    skill = root / "skills" / "alpha" / "SKILL.md"
    write(skill, b"# synthetic skill\n")
    pack = write_json(support / "pack.manifest.json", {
        "installation": {"profiles": {"core": {
            "skills": ["alpha"], "support_items": ["README.md"],
            "runtime_files": ["scripts/install_transaction.py"],
            "excluded_skill_files": [".agents/skills/alpha/campaign.py"],
        }}},
    })
    installed = {
        ".agents/skills/alpha/SKILL.md": skill.read_bytes(),
        "README.md": b"readme",
        "scripts/install_transaction.py": b"raise AssertionError('must never execute')",
        "pack.manifest.json": pack,
    }
    campaign = {
        ".agents/skills/alpha/campaign.py": b"raise AssertionError('must never execute')",
        "scripts/agent/campaign_engine/cli.py": b"raise AssertionError('must never execute')",
        "scripts/agent/campaign_engine/runtime_bootstrap.py": b"raise AssertionError('must never execute')",
        "hooks/campaign-engine/campaign_hook.py": b"raise AssertionError('must never execute')",
    }
    if not core:
        installed.update(campaign)
        installed[".agents/skills/doc/SKILL.md"] = b"# bundled doc"
        write(root / "skills" / "doc" / "SKILL.md", b"# separately owned doc")
    for name, data in installed.items():
        if name == ".agents/skills/alpha/campaign.py":
            write(skill.parent / "campaign.py", data)
        elif name != ".agents/skills/alpha/SKILL.md":
            write(support / name, data)
    rows = {
        name: (len(data), sha(data))
        for name, data in (installed | campaign).items()
    }
    bundle_digest = inspector._digest_entries(rows, inspector.BUNDLE_PROTOCOL)
    bundle = write_json(support / "install-bundle.manifest.json", {
        "protocol": inspector.BUNDLE_PROTOCOL,
        "entries": [{"path": name, "size": size, "sha256": digest} for name, (size, digest) in rows.items()],
        "aggregate_sha256": bundle_digest,
    })
    transaction_id = "b" * 32
    runtime_pin = None if core else {
        "source_commit": "a" * 40,
        "bundle_digest": bundle_digest,
        "install_transaction": transaction_id,
        "protocol_version": "ccos-campaign-v1",
        "schema_compatibility": "campaign-store-v1",
        "host_capability_probe_version": "native-bind-before-turn-scoped-tools-v3",
    }
    targets = {
        "skills_root": str(root / "skills"),
        "support_root": str(support),
        "managed_skills": [{"name": "alpha", "path": str(skill.parent), "sha256": "a" * 64}],
        "payload_layout": {
            "skill_source_root": ".agents/skills",
            "skill_entry_paths": [name for name in installed if name.startswith(".agents/skills/")],
            "support_entry_paths": [name for name in installed if not name.startswith(".agents/skills/")],
        },
    }
    if not core:
        hook_root = root / "hooks" / "campaign-engine"
        hook_bytes = campaign["hooks/campaign-engine/campaign_hook.py"]
        write(hook_root / "campaign_hook.py", hook_bytes)
        targets["campaign_hook"] = {
            "managed": True,
            "path": str(hook_root),
            "sha256": inspector._digest_entries(
                {"campaign_hook.py": (len(hook_bytes), sha(hook_bytes))}, inspector.TREE_PROTOCOL
            ),
        }
        owned = {"matcher": "*", "hooks": [{"type": "command", "command": "synthetic"}]}
        write_json(root / "hooks.json", {"hooks": {"PreToolUse": [owned, {"unrelated": True}]}})
        targets["hooks_configuration"] = {
            "managed": True,
            "owned_entries": [{
                "event": "PreToolUse",
                "digest": sha(json.dumps(owned, sort_keys=True, separators=(",", ":")).encode("utf-8")),
            }],
        }
    manifest_path = support / "install-manifest.json"
    manifest = {
        "manifest_version": 4 if core else 3,
        "transaction_protocol": inspector.TRANSACTION_PROTOCOL,
        "package": {"name": "codex-coding-os", "version": "v1.7.0" if core else "v1.4.1",
                    "bundle_sha256": bundle_digest},
        "source": {"git_commit": "a" * 40, "bundle_manifest_sha256": sha(bundle)},
        "transaction": {"id": transaction_id},
        "runtime_pin": runtime_pin,
        "targets": targets,
        "preserved_paths": {"skills": {} if core else {
            "doc": {"managed": False, "path": str(root / "skills" / "doc")},
        }},
        "generated_files": [{"path": "install-manifest.json", "hash_authority": "current-pointer"}],
    }
    pointer = {
        "protocol": inspector.TRANSACTION_PROTOCOL,
        "status": "committed",
        "transaction_id": transaction_id,
        "install_manifest_path": str(manifest_path),
        "bundle_sha256": bundle_digest,
        "runtime_pin": runtime_pin,
    }
    if core:
        manifest["profile"] = "core"
        pointer["profile"] = "core"
    pointer["install_manifest_sha256"] = sha(write_json(manifest_path, manifest))
    write_json(root / ".coding-os-install" / "current.json", pointer)
    return skill


class InspectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="ccos-inspector-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "codex"

    def test_cli_inspects_absent_install_without_creating_it(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(REPO_ROOT / "scripts/inspect_install.py"), "--codex-home", str(self.root)],
            text=True, capture_output=True, check=True,
        )
        self.assertEqual(json.loads(result.stdout)["profile"], "absent")
        self.assertFalse(self.root.exists())

    def test_core_profile_matches_verified_projection(self) -> None:
        create_install(self.root, core=True)
        before = records(self.root)
        result = inspector.inspect_install(self.root)
        self.assertEqual((result["status"], result["profile"]), ("complete", "core"), result)
        self.assertEqual(result["integrity"]["status"], "matches_record")
        self.assertEqual(result["campaign"]["availability"], "not_installed")
        self.assertEqual(result["campaign"]["history"]["status"], "absent")
        self.assertEqual(records(self.root), before)

    def test_inspects_records_written_by_the_installer(self) -> None:
        for profile in ("core", "full"):
            with self.subTest(profile=profile):
                parent = self.root.parent / profile
                parent.mkdir()
                environment = SyntheticEnvironment(parent)
                environment.pack["installation"]["profiles"] = {"core": {
                    "support_items": ["payload/doc.txt"],
                    "runtime_files": ["scripts/install_transaction.py"],
                    "skills": ["alpha"],
                }}
                write_json(environment.source / "pack.manifest.json", environment.pack)
                environment.bundle = installer.build_bundle_manifest(environment.source)
                environment.bundle_hash = environment.bundle["aggregate_sha256"]
                options = environment.archive_options(skills_root=environment.codex / "skills", profile=profile)
                outcome = installer.install(options)
                self.assertEqual(outcome["status"], "committed")
                repeated = installer.install(environment.archive_options(skills_root=environment.codex / "skills"))
                self.assertEqual(repeated["status"], "already_committed")
                before = records(environment.codex)
                result = inspector.inspect_install(environment.codex, campaign_history=False)
                self.assertEqual((result["status"], result["profile"]), ("complete", profile), result)
                self.assertEqual(result["integrity"]["status"], "matches_record", result)
                self.assertEqual(result["pending_transactions"], [])
                self.assertEqual(records(environment.codex), before)
                if profile == "full":
                    self.assertEqual(result["install_guard"], "present")
                    (environment.codex / ".coding-os-install" / "install.lock").unlink()
                    environment.state_db.unlink()
                    before = records(environment.codex)
                    result = inspector.inspect_install(environment.codex, campaign_history=False)
                    self.assertEqual(result["status"], "incomplete", result)
                    self.assertEqual(result["install_guard"], "missing")
                    self.assertEqual(result["campaign"]["state_file"], "missing")
                    self.assertIn(
                        {"path": ".coding-os-install/install.lock", "status": "missing"},
                        result["integrity"]["findings"],
                    )
                    self.assertEqual(records(environment.codex), before)

    def test_legacy_full_reports_pinned_skill_drift_and_preserves_unowned_skills(self) -> None:
        skill = create_install(self.root, core=False)
        first = inspector.inspect_install(self.root, campaign_history=False)
        self.assertEqual(first["profile"], "full", first)
        self.assertEqual(first["integrity"]["status"], "matches_record", first)
        self.assertEqual(first["install_guard"], "not_required")
        self.assertEqual(first["campaign"]["availability"], "campaign_state_unavailable")
        self.assertEqual(first["preserved_skills"], ["doc"])
        write(self.root / "skills" / "doc" / "user.txt", b"preserve this")
        write(skill, b"modified")
        write(self.root / "skills" / "alpha" / "unexpected.txt", b"extra")
        (self.root / "coding-os" / "README.md").unlink()
        before = records(self.root)
        result = inspector.inspect_install(self.root)
        self.assertEqual(result["campaign"]["availability"], "integrity_blocked", result)
        self.assertEqual(result["integrity"]["findings"], [
            {"path": "coding-os/README.md", "status": "missing"},
            {"path": "skills/alpha/SKILL.md", "status": "modified"},
            {"path": "skills/alpha/unexpected.txt", "status": "unexpected"},
        ])
        self.assertEqual(records(self.root), before)

    def test_full_history_must_match_the_installed_runtime_identity(self) -> None:
        create_install(self.root, core=False)
        pointer = json.loads((self.root / ".coding-os-install/current.json").read_bytes())
        pin = pointer["runtime_pin"]
        database = self.root / "coding-os-state/campaigns.sqlite3"
        database.parent.mkdir(parents=True)
        with closing(sqlite3.connect(database)) as connection, connection:
            connection.executescript("""
                CREATE TABLE runtime_installations (installation_id TEXT PRIMARY KEY, installation_json TEXT);
                CREATE TABLE campaigns (campaign_id TEXT, state TEXT, store_revision INTEGER);
                CREATE TABLE leases (state TEXT);
                CREATE TABLE external_effect_outbox (state TEXT);
                PRAGMA user_version=1;
            """)
            connection.execute(
                "INSERT INTO runtime_installations VALUES (?, ?)",
                (pin["install_transaction"], json.dumps({"installation_id": pin["install_transaction"], **pin})),
            )
        before = records(self.root)
        matched = inspector.inspect_install(self.root)
        self.assertEqual(matched["status"], "complete", matched)
        self.assertEqual(matched["campaign"]["history"]["status"], "observed")
        self.assertEqual(records(self.root), before)

        with closing(sqlite3.connect(database)) as connection, connection:
            connection.execute("DELETE FROM runtime_installations")
            connection.execute(
                "INSERT INTO runtime_installations VALUES (?, ?)",
                ("another-installation", json.dumps({"installation_id": "another-installation", **pin})),
            )
        before = records(self.root)
        unrelated = inspector.inspect_install(self.root)
        self.assertEqual(unrelated["status"], "incomplete", unrelated)
        self.assertEqual(unrelated["campaign"]["availability"], "campaign_history_unverified")
        self.assertIn("does not contain the installed runtime identity", unrelated["campaign"]["history"]["reason"])
        self.assertEqual(records(self.root), before)
        skipped = inspector.inspect_install(self.root, campaign_history=False)
        self.assertEqual(skipped["status"], "complete", skipped)
        self.assertEqual(skipped["campaign"]["history"]["status"], "skipped")

        with closing(sqlite3.connect(database)) as connection, connection:
            connection.execute(
                "INSERT INTO runtime_installations VALUES (?, ?)",
                (pin["install_transaction"], json.dumps({"installation_id": pin["install_transaction"], **pin, "source_commit": "different"})),
            )
        before = records(self.root)
        mismatched = inspector.inspect_install(self.root)
        self.assertEqual(mismatched["status"], "incomplete", mismatched)
        self.assertIn("identity differs", mismatched["campaign"]["history"]["reason"])
        self.assertEqual(records(self.root), before)

    def test_incomplete_transaction_and_digest_mismatch_are_reported(self) -> None:
        create_install(self.root, core=True)
        write_json(self.root / ".coding-os-install/transactions/123/journal.json",
                   {"status": "IN_PROGRESS", "phase": "PROMOTING"})
        manifest = self.root / "coding-os" / "install-manifest.json"
        write(manifest, manifest.read_bytes() + b" ")
        before = records(self.root)
        result = inspector.inspect_install(self.root)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["pending_transactions"], [{"id": "123", "status": "IN_PROGRESS"}])
        self.assertIn("install manifest bytes differ from the current pointer", result["issues"])
        self.assertEqual(records(self.root), before)

    def test_noncanonical_pointer_is_unverified(self) -> None:
        create_install(self.root, core=True)
        pointer = self.root / ".coding-os-install/current.json"
        value = json.loads(pointer.read_bytes())
        value["install_manifest_path"] = str(self.root.parent / "outside.json")
        write_json(pointer, value)
        result = inspector.inspect_install(self.root)
        self.assertEqual(result["status"], "incomplete")
        self.assertIn("install pointer references a noncanonical manifest path", result["issues"])

    def test_committed_pointer_missing_its_manifest_is_incomplete(self) -> None:
        create_install(self.root, core=True)
        path = self.root / "coding-os" / "install-manifest.json"
        path.unlink()
        before = records(self.root)
        result = inspector.inspect_install(self.root)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["profile"], "unknown")
        self.assertTrue(any("missing file" in issue for issue in result["issues"]))
        self.assertEqual(records(self.root), before)

    def test_managed_policy_separates_block_changes_from_unrelated_text(self) -> None:
        environment = SyntheticEnvironment(self.root.parent, git_source=True)
        environment.prepare_legacy_policy()
        options = environment.policy_options(skills_root=environment.codex / "skills")
        self.assertEqual(installer.install(options)["status"], "committed")
        agents = environment.codex / "AGENTS.md"
        original = agents.read_bytes()
        write(agents, original + b"\nAdditional user instructions.\n")
        result = inspector.inspect_install(environment.codex, campaign_history=False)
        self.assertEqual(result["integrity"]["status"], "matches_record", result)
        self.assertEqual(result["policy"]["global_agents"], "matches_release_block")
        self.assertEqual(result["policy"]["default_rules"], "matches_record")
        modified = original.replace(b"The installed campaign engine", b"The modified campaign engine")
        self.assertNotEqual(modified, original)
        write(agents, modified)
        (environment.codex / "rules" / "default.rules").unlink()
        result = inspector.inspect_install(environment.codex, campaign_history=False)
        self.assertEqual(result["policy"], {
            "global_agents": "managed_block_modified",
            "default_rules": "missing",
        })

    def test_uninstall_retains_inspectable_campaign_history(self) -> None:
        environment = SyntheticEnvironment(self.root.parent)
        environment.pack["installation"]["profiles"] = {"core": {
            "support_items": ["payload/doc.txt"],
            "runtime_files": ["scripts/install_transaction.py"],
            "skills": ["alpha"],
        }}
        write_json(environment.source / "pack.manifest.json", environment.pack)
        bundle = installer.build_bundle_manifest(environment.source)
        environment.bundle_hash = bundle["aggregate_sha256"]
        skills = environment.codex / "skills"
        self.assertEqual(installer.install(environment.archive_options(skills_root=skills))["status"], "committed")
        with sqlite3.connect(environment.state_db) as writer:
            writer.execute("ALTER TABLE campaigns ADD COLUMN campaign_id TEXT")
            writer.execute("ALTER TABLE campaigns ADD COLUMN store_revision INTEGER")
            writer.execute("INSERT INTO campaigns VALUES ('COMPLETED', 'retained-campaign', 42)")
        writer.close()
        outcome = installer.uninstall(installer.UninstallOptions(skills_root=skills, codex_home=environment.codex))
        self.assertEqual(outcome["status"], "uninstalled")
        before = records(environment.codex)
        result = inspector.inspect_install(environment.codex)
        self.assertEqual((result["status"], result["profile"]), ("complete", "uninstalled"), result)
        self.assertEqual(result["campaign"]["availability"], "not_installed")
        self.assertEqual(result["campaign"]["history"]["campaigns_by_state"], {"COMPLETED": 1})
        self.assertEqual(records(environment.codex), before)

    def test_reports_legacy_without_claiming_integrity(self) -> None:
        write(self.root / "coding-os-starter" / "install-manifest.txt",
              b"ManifestVersion=2\nPackage=codex-coding-os-starter\n")
        result = inspector.inspect_install(self.root)
        self.assertEqual((result["status"], result["profile"]), ("incomplete", "legacy"))
        self.assertEqual(result["integrity"]["status"], "unverified")

    def make_wal(self) -> tuple[Path, sqlite3.Connection]:
        database = self.root / "coding-os-state" / "campaigns.sqlite3"
        database.parent.mkdir(parents=True)
        writer = sqlite3.connect(database)
        self.addCleanup(writer.close)
        writer.execute("PRAGMA journal_mode=WAL")
        writer.execute("PRAGMA wal_autocheckpoint=0")
        writer.executescript("""
            CREATE TABLE campaigns (campaign_id TEXT, state TEXT, store_revision INTEGER);
            CREATE TABLE leases (state TEXT);
            CREATE TABLE external_effect_outbox (state TEXT);
            PRAGMA user_version=1;
        """)
        writer.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        writer.execute("INSERT INTO campaigns VALUES ('committed-in-wal', 'RUNNING', 7)")
        writer.execute("INSERT INTO leases VALUES ('ACTIVE')")
        writer.execute("INSERT INTO external_effect_outbox VALUES ('AMBIGUOUS')")
        writer.commit()
        writer.execute("INSERT INTO campaigns VALUES ('uncommitted', 'RUNNING', 8)")
        return database, writer

    def test_reads_committed_wal_history_without_updating_live_sidecars(self) -> None:
        database, _writer = self.make_wal()
        self.assertGreater(database.with_name(database.name + "-wal").stat().st_size, 0)
        before = records(self.root)
        result = inspector.inspect_install(self.root)
        history = result["campaign"]["history"]
        self.assertEqual((result["status"], result["profile"]), ("incomplete", "absent"))
        self.assertTrue(any("without an installation pointer" in issue for issue in result["issues"]))
        self.assertEqual(history["status"], "observed", history)
        self.assertEqual(history["campaigns_by_state"], {"RUNNING": 1})
        self.assertEqual(history["recent_campaigns"], [
            {"campaign_id": "committed-in-wal", "state": "RUNNING", "store_revision": 7},
        ])
        self.assertEqual(history["active_leases"], 1)
        self.assertEqual(history["unsettled_effects_by_state"], {"AMBIGUOUS": 1})
        self.assertEqual(records(self.root), before)

    def test_closed_wal_history_creates_no_sidecar_at_source(self) -> None:
        database, writer = self.make_wal()
        writer.close()
        self.assertFalse(database.with_name(database.name + "-wal").exists())
        before = records(self.root)
        result = inspector.inspect_install(self.root)
        self.assertEqual(result["campaign"]["history"]["status"], "observed", result)
        self.assertEqual(records(self.root), before)

    def test_changed_wal_history_remains_unverified(self) -> None:
        _database, writer = self.make_wal()
        original = inspector._database_signature
        calls = 0

        def append_between_reads(root: Path, database: Path) -> dict:
            nonlocal calls
            calls += 1
            if calls == 2:
                writer.commit()
            return original(root, database)

        with mock.patch.object(inspector, "_database_signature", side_effect=append_between_reads):
            result = inspector.inspect_install(self.root)
        self.assertEqual(result["status"], "incomplete", result)
        self.assertEqual(result["campaign"]["history"]["status"], "unavailable")
        self.assertIn("changed during inspection", result["campaign"]["history"]["reason"])

    def test_unknown_history_schema_stays_unavailable(self) -> None:
        _database, writer = self.make_wal()
        writer.execute("PRAGMA user_version=99")
        writer.commit()
        before = records(self.root)
        result = inspector.inspect_install(self.root)
        self.assertEqual(result["status"], "incomplete", result)
        self.assertEqual(result["campaign"]["history"], {
            "status": "unavailable", "reason": "unsupported campaign database schema 99",
        })
        self.assertEqual(records(self.root), before)


if __name__ == "__main__":
    unittest.main()

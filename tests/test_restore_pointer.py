from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.agent.campaign_engine import cli
from scripts.agent.campaign_engine.model import CampaignSpec
from scripts.agent.campaign_engine.runtime_bootstrap import RuntimeLayout
from scripts.agent.campaign_engine.store import CampaignStore
from tests.test_campaign_store import make_spec
from tests.test_install_transaction import SyntheticEnvironment, it, write_text


class RestorePointerTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="ccos-restore-pointer-")
        self.addCleanup(temporary.cleanup)
        self.env = SyntheticEnvironment(Path(temporary.name))
        self.env.skills = self.env.codex / "skills"
        self.env.pack["installation"]["profiles"] = {"core": {
            "support_items": ["payload/doc.txt"],
            "runtime_files": ["scripts/install_transaction.py"],
            "skills": ["alpha"],
        }}
        write_text(self.env.source / "pack.manifest.json", json.dumps(self.env.pack))
        relative = Path("scripts/agent/campaign_engine")
        shutil.copytree(
            REPO_ROOT / relative, self.env.source / relative,
            dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"),
        )
        self.refresh_bundle()
        self.full = it.install(self.env.archive_options(profile="full"))
        self.state = self.env.codex / ".coding-os-install"
        self.pointer = self.state / "current.json"
        self.support = self.env.codex / "coding-os"
        self.layout = RuntimeLayout(
            self.env.root, self.env.codex, self.support, self.env.skills, self.env.state_db,
            self.support / "install-manifest.json", self.support / "install-bundle.manifest.json",
        )

    def refresh_bundle(self) -> None:
        self.env.bundle_hash = it.build_bundle_manifest(self.env.source)["aggregate_sha256"]

    def restore(self) -> tuple[int, dict]:
        result = subprocess.run(
            [sys.executable, "-B", str(REPO_ROOT / "scripts/install_transaction.py"), "--json",
             "restore-pointer", "--codex-home", str(self.env.codex), "--skills-root", str(self.env.skills)],
            cwd=self.env.root, check=False, capture_output=True, text=True, timeout=30,
        )
        self.assertTrue(result.stdout, result.stderr)
        return result.returncode, json.loads(result.stdout)

    def campaign(self, *args: str) -> tuple[int, dict]:
        output = io.StringIO()
        with redirect_stdout(output):
            status = cli.main([*args, "--json"], injected_runtime=self.layout)
        return status, json.loads(output.getvalue())

    def journal(self, transaction: str) -> Path:
        return self.state / "transactions" / transaction / "journal.json"

    def database_files(self) -> dict[str, bytes]:
        return {path.name: path.read_bytes() for path in self.env.state_db.parent.glob("campaigns.sqlite3*")}

    def test_restores_exact_pointer_from_latest_of_two_completed_installs(self) -> None:
        write_text(self.env.source / "payload/doc.txt", "second release\n")
        self.refresh_bundle()
        upgraded = it.install(self.env.archive_options())
        self.assertNotEqual(self.full["transaction_id"], upgraded["transaction_id"])
        self.assertTrue(self.journal(self.full["transaction_id"]).exists())
        original = self.pointer.read_bytes()
        database = self.database_files()
        self.pointer.unlink()
        code, result = self.campaign("status")
        self.assertNotEqual(code, 0, result)
        self.assertEqual(result["code"], "RUNTIME_BOOTSTRAP_FAILED")
        code, result = self.restore()
        self.assertEqual(code, 0, result)
        self.assertEqual(result["transaction_id"], upgraded["transaction_id"])
        self.assertEqual(self.pointer.read_bytes(), original)
        self.assertEqual(self.database_files(), database)
        code, result = self.campaign("status")
        self.assertEqual(code, 0, result)

    def test_restores_access_to_cancel_during_unrelated_skill_drift(self) -> None:
        pin = self.full["runtime_pin"]
        spec = make_spec("pointer-cancel").to_dict()
        spec.pop("specification_digest")
        spec.update(
            installed_source_commit=pin["source_commit"], installed_bundle_digest=pin["bundle_digest"],
            install_transaction=pin["install_transaction"],
        )
        with CampaignStore(self.env.state_db) as store:
            store.create_campaign(CampaignSpec.from_dict(spec))
        write_text(self.env.skills / "alpha/SKILL.md", "# unrelated skill edit\n")
        self.pointer.unlink()
        request = ("cancel", "--campaign-id", "pointer-cancel", "--reason", "isolated restore test")
        code, result = self.campaign(*request)
        self.assertNotEqual(code, 0, result)
        self.assertEqual(result["code"], "RUNTIME_BOOTSTRAP_FAILED")
        database = self.database_files()
        code, result = self.restore()
        self.assertEqual(code, 0, result)
        self.assertEqual(self.database_files(), database)
        code, result = self.campaign(*request)
        self.assertEqual(code, 0, result)
        self.assertEqual(result["campaign_state"], "CANCELLED")
        self.assertTrue(result["runtime_verification"]["cancel_exception"])

    def test_refuses_existing_pointer_pending_transaction_and_conflicting_receipt(self) -> None:
        original = self.pointer.read_bytes()
        code, result = self.restore()
        self.assertEqual(code, 2, result)
        self.assertIn("already exists", result["message"])
        self.assertEqual(self.pointer.read_bytes(), original)
        self.pointer.unlink()
        path = self.journal(self.full["transaction_id"])
        receipt = json.loads(path.read_bytes())
        for change, error in (
            ({"status": "IN_PROGRESS"}, "pending installation transaction"),
            ({"new_pointer_sha256": "a" * 64}, "pointer evidence differs"),
        ):
            with self.subTest(change=change):
                write_text(path, json.dumps({**receipt, **change}))
                code, result = self.restore()
                self.assertEqual(code, 2, result)
                self.assertIn(error, result["message"])
                self.assertFalse(self.pointer.exists())

    def test_refuses_changed_cancellation_file_and_unrelated_history(self) -> None:
        self.pointer.unlink()
        module = self.support / "scripts/agent/campaign_engine/model.py"
        original = module.read_bytes()
        write_text(module, "# changed cancellation module\n")
        code, result = self.restore()
        self.assertEqual(code, 2, result)
        self.assertIn("cancellation runtime", result["message"])
        module.write_bytes(original)

        other = self.env.root / "different-campaigns.sqlite3"
        other_pin = {**self.full["runtime_pin"], "install_transaction": "a" * 32}
        with CampaignStore(other) as store:
            store.record_runtime_installation({"installation_id": "a" * 32, **other_pin})
        other.replace(self.env.state_db)
        database = self.database_files()
        code, result = self.restore()
        self.assertEqual(code, 2, result)
        self.assertIn("installed runtime identity", result["message"])
        self.assertFalse(self.pointer.exists())
        self.assertEqual(self.database_files(), database)


if __name__ == "__main__":
    unittest.main(verbosity=2)

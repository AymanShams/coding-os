"""Inspect a Coding OS install using only data and this verified release script.

This command has no installation or campaign authority. Treat the result as
observations to inform recovery, never as clearance to replace a live runtime.
"""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import tempfile
from typing import Any


TRANSACTION_PROTOCOL = "ccos-install-transaction-v1"
BUNDLE_PROTOCOL = "CCOS-INSTALL-BUNDLE-v1"
TREE_PROTOCOL = "CCOS-TREE-v1"
CAMPAIGN_INSTALL_GUARD = "shared-install-lock-v1"
RUNTIME_PIN_FIELDS = frozenset({
    "source_commit", "bundle_digest", "install_transaction", "protocol_version",
    "schema_compatibility", "host_capability_probe_version",
})
SKILL_SOURCE = ".agents/skills"
LEGACY_PACKAGES = {"codex-coding-os", "codex-coding-os-starter"}
PRESERVABLE_SKILLS = {"codex-design-artifacts", "doc"}
DATABASE_COPY_LIMIT = 256 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024
HISTORY_LIMIT = 20


class InspectionError(ValueError):
    """The inspected evidence is unsafe, malformed, or incomplete."""


def _relative(value: Any) -> str:
    if (
        not isinstance(value, str)
        or any(char in value for char in '\\:<>"|?*')
        or any(ord(char) < 32 for char in value)
        or any(part in {"", ".", ".."} or part.endswith((".", " ")) for part in value.split("/"))
    ):
        raise InspectionError("invalid relative path in installation inventory")
    return value


def _object(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InspectionError(f"{label} is malformed")
    return value


def _hex_digest(value: Any, length: int = 64) -> str:
    if not isinstance(value, str) or re.fullmatch(f"[0-9a-f]{{{length}}}", value) is None:
        raise InspectionError("invalid digest in installation inventory")
    return value


def _metadata(path: Path, root: Path) -> os.stat_result | None:
    """Read metadata without following an on-disk link in the inspected path."""
    current = root
    for part in ("", *path.relative_to(root).parts):
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            return None
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise InspectionError(f"symbolic link or reparse point at {current}")
    return info


def _file_info(path: Path, root: Path) -> os.stat_result | None:
    info = _metadata(path, root)
    if info is not None and not stat.S_ISREG(info.st_mode):
        raise InspectionError(f"expected a regular file at {path}")
    return info


def _json(path: Path, root: Path) -> tuple[dict[str, Any], str]:
    if _file_info(path, root) is None:
        raise InspectionError(f"missing file at {path}")
    raw = path.read_bytes()
    try:
        data = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeError, ValueError) as exc:
        raise InspectionError(f"invalid JSON at {path}") from exc
    return _object(data, str(path)), hashlib.sha256(raw).hexdigest()


def _as_relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _file_digest(path: Path, *, limit: int | None = None) -> str:
    with path.open("rb") as stream:
        if limit is not None:
            digest = hashlib.sha256()
            remaining = limit
            while remaining:
                chunk = stream.read(min(CHUNK_SIZE, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                digest.update(chunk)
            if remaining or stream.read(1):
                raise InspectionError("campaign database or WAL changed during inspection")
            return digest.hexdigest()
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _digest_entries(rows: dict[str, tuple[int, str]], domain: str) -> str:
    digest = hashlib.sha256(domain.encode("ascii") + b"\0")
    for relative in sorted(rows, key=lambda value: value.encode("utf-8")):
        size, sha256 = rows[relative]
        digest.update(relative.encode("utf-8") + b"\0")
        digest.update(str(size).encode("ascii") + b"\0")
        digest.update(bytes.fromhex(sha256))
    return digest.hexdigest()


def _bundle_entries(bundle: dict[str, Any]) -> dict[str, tuple[int, str]]:
    if bundle.get("protocol") != BUNDLE_PROTOCOL or not isinstance(bundle.get("entries"), list):
        raise InspectionError("installed bundle format is unsupported")
    rows = {}
    seen = set()
    for entry in bundle["entries"]:
        entry = _object(entry, "bundle entry")
        name = _relative(entry.get("path"))
        size = entry.get("size")
        if type(size) is not int or size < 0 or name.casefold() in seen:
            raise InspectionError("invalid size or conflicting path in installed bundle")
        seen.add(name.casefold())
        rows[name] = (size, _hex_digest(entry.get("sha256")))
    if _digest_entries(rows, BUNDLE_PROTOCOL) != bundle.get("aggregate_sha256"):
        raise InspectionError("installed bundle inventory does not match its digest")
    return rows


def _check_file(
    root: Path,
    path: Path,
    findings: list[dict[str, str]],
    sha256: str,
    size: int | None = None,
) -> None:
    label = _as_relative(path, root)
    try:
        info = _file_info(path, root)
        if info is None:
            findings.append({"path": label, "status": "missing"})
        elif (size is not None and info.st_size != size) or _file_digest(path) != sha256:
            findings.append({"path": label, "status": "modified"})
    except (OSError, InspectionError):
        findings.append({"path": label, "status": "unreadable_or_unsafe"})


def _tree(root: Path, directory: Path, findings: list[dict[str, str]]) -> list[Path]:
    """Enumerate owned files without following links or special files."""
    files = []
    try:
        info = _metadata(directory, root)
        if info is None:
            return files
        if not stat.S_ISDIR(info.st_mode):
            raise InspectionError(f"expected a directory at {directory}")
        for child in sorted(directory.iterdir()):
            try:
                child_info = _metadata(child, root)
                if child_info is not None and stat.S_ISDIR(child_info.st_mode):
                    files.extend(_tree(root, child, findings))
                elif child_info is not None and stat.S_ISREG(child_info.st_mode):
                    files.append(child)
                else:
                    raise InspectionError(f"unsafe file at {child}")
            except (OSError, InspectionError):
                findings.append({"path": _as_relative(child, root), "status": "unreadable_or_unsafe"})
    except (OSError, InspectionError):
        findings.append({"path": _as_relative(directory, root), "status": "unreadable_or_unsafe"})
    return files


def _layout_entries(
    manifest: dict[str, Any],
    profile: str,
    rows: dict[str, tuple[int, str]],
    preserved: set[str],
) -> dict[Path, tuple[int, str]]:
    layout = _object(manifest.get("payload_layout"), "installed payload layout")
    if layout.get("skill_source_root") != SKILL_SOURCE:
        raise InspectionError("unsupported installed skill source root")
    skill_paths = layout.get("skill_entry_paths")
    support_paths = layout.get("support_entry_paths")
    if not isinstance(skill_paths, list) or not isinstance(support_paths, list):
        raise InspectionError("malformed split payload inventory")
    selected = [_relative(path) for path in skill_paths + support_paths]
    if len(selected) != len(set(selected)) or not set(selected) <= rows.keys():
        raise InspectionError("split payload inventory differs from the installed bundle")
    if (profile == "full" and set(selected) != rows.keys()) or "pack.manifest.json" not in selected:
        raise InspectionError("installed split payload inventory is incomplete")
    expected = {}
    for relative in selected:
        path = Path(relative)
        is_skill = relative.startswith(f"{SKILL_SOURCE}/")
        if is_skill != (relative in skill_paths):
            raise InspectionError("installed split payload places an entry in the wrong root")
        if is_skill:
            if len(path.parts) < 4:
                raise InspectionError("installed skill inventory omits an owning skill")
            skill_name = path.parts[2]
            target = Path("skills").joinpath(*path.parts[2:])
            if skill_name in preserved:
                target = Path("coding-os") / path
        else:
            target = Path("coding-os") / path
        expected[target] = rows[relative]
    return expected


def _managed_skills(
    root: Path, targets: dict[str, Any], expected: dict[Path, tuple[int, str]]
) -> set[str]:
    records = targets.get("managed_skills")
    if not isinstance(records, list):
        raise InspectionError("malformed managed skill inventory")
    names = set()
    for skill in records:
        skill = _object(skill, "managed skill record")
        name = _relative(skill.get("name"))
        if "/" in name or name in names or skill.get("path") != str(root / "skills" / name):
            raise InspectionError("invalid managed skill ownership")
        names.add(name)
    if names != {path.parts[1] for path in expected if path.parts[0] == "skills"}:
        raise InspectionError("managed skill ownership differs from the payload inventory")
    return names


def _core_entries(pack: dict[str, Any], rows: dict[str, tuple[int, str]]) -> set[str]:
    installation = _object(pack.get("installation"), "release installation contract")
    profiles = _object(installation.get("profiles"), "release profiles")
    core = _object(profiles.get("core"), "Core release profile")
    prefixes = []
    for key in ("support_items", "runtime_files", "skills"):
        values = core.get(key)
        if not isinstance(values, list):
            raise InspectionError("invalid Core release inventory")
        prefixes.extend(
            f"{SKILL_SOURCE}/{_relative(item)}" if key == "skills" else _relative(item)
            for item in values
        )
    selected = {"pack.manifest.json"} | {
        path for path in rows if any(path == prefix or path.startswith(f"{prefix}/") for prefix in prefixes)
    }
    excluded = core.get("excluded_skill_files", [])
    if not isinstance(excluded, list):
        raise InspectionError("invalid excluded Core skills inventory")
    excluded_paths = {_relative(path) for path in excluded}
    if not excluded_paths <= selected or any(not path.startswith(f"{SKILL_SOURCE}/") for path in excluded_paths):
        raise InspectionError("Core exclusions differ from the available skill files")
    return selected - excluded_paths


def _check_hook(root: Path, targets: dict[str, Any], findings: list[dict[str, str]]) -> None:
    directory = root / "hooks" / "campaign-engine"
    record = _object(targets.get("campaign_hook"), "campaign hook record")
    if record.get("managed") is not True or record.get("path") != str(directory):
        raise InspectionError("invalid campaign hook ownership")
    wanted = _hex_digest(record.get("sha256"))
    files = _tree(root, directory, findings)
    try:
        actual = _digest_entries(
            {_as_relative(path, directory): (path.stat().st_size, _file_digest(path)) for path in files},
            TREE_PROTOCOL,
        )
        if actual != wanted:
            status = "missing" if _metadata(directory, root) is None else "modified"
            findings.append({"path": _as_relative(directory, root), "status": status})
    except (OSError, InspectionError):
        findings.append({"path": _as_relative(directory, root), "status": "unreadable_or_unsafe"})

    config = _object(targets.get("hooks_configuration"), "hook registration record")
    owned = config.get("owned_entries")
    if config.get("managed") is not True or not isinstance(owned, list) or len(owned) != 1:
        raise InspectionError("invalid campaign hook registration ownership")
    entry = _object(owned[0], "recorded campaign hook group")
    event, digest = entry.get("event"), _hex_digest(entry.get("digest"))
    if event != "PreToolUse":
        raise InspectionError("unsupported campaign hook event")
    config_path = root / "hooks.json"
    try:
        if _file_info(config_path, root) is None:
            findings.append({"path": "hooks.json", "status": "missing"})
            return
        document, _ = _json(config_path, root)
        groups = _object(document.get("hooks"), "hooks configuration").get(event, [])
        if not isinstance(groups, list):
            raise InspectionError("malformed hook groups")
        group_digests = [
            hashlib.sha256(
                json.dumps(group, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            for group in groups
        ]
        if group_digests.count(digest) != 1:
            findings.append({"path": "hooks.json", "status": "managed_hook_missing_or_changed"})
    except (OSError, InspectionError):
        findings.append({"path": "hooks.json", "status": "unreadable_or_unsafe"})


def _policy_status(
    root: Path,
    path: Path,
    stock: str,
    record: dict[str, Any],
    rows: dict[str, tuple[int, str]],
) -> str:
    if record.get("path") != str(path):
        return "unreadable_or_unsafe"
    try:
        if _file_info(path, root) is None:
            return "missing"
        raw = path.read_bytes()
        installed_digest = _hex_digest(record.get("installed_sha256"))
        if hashlib.sha256(raw).hexdigest() == installed_digest:
            return "matches_record"
        markers = [record.get(key) for key in ("marker_start", "marker_end")]
        if any(not isinstance(marker, str) or not marker for marker in markers):
            return "unreadable_or_unsafe"
        start, end = [marker.encode("utf-8") for marker in markers]
        if start == end or raw.count(start) != 1 or raw.count(end) != 1:
            return "managed_block_missing_or_ambiguous"
        begin, finish = raw.index(start), raw.index(end)
        if finish < begin:
            return "managed_block_missing_or_ambiguous"
        finish += len(end)
        # Older install records pin the entire file. The corresponding release
        # block can establish whether a difference is inside or outside the
        # markers. An upgrade can also preserve policy from an older release.
        source = root / "coding-os" / stock
        if stock not in rows or _file_info(source, root) is None:
            return "managed_block_unverified"
        expected = source.read_bytes()
        if (len(expected), hashlib.sha256(expected).hexdigest()) != rows[stock]:
            return "managed_block_unverified"
        expected = expected.rstrip(b"\r\n")
        if not expected.startswith(start) or not expected.endswith(end):
            return "managed_block_unverified"
        if raw[begin:finish].replace(b"\r\n", b"\n") == expected.replace(b"\r\n", b"\n"):
            return "matches_release_block"
        restored = raw[:begin] + expected + raw[finish:]
        if hashlib.sha256(restored).hexdigest() == installed_digest:
            return "managed_block_modified"
        return "managed_block_unverified"
    except (OSError, InspectionError, UnicodeError):
        return "unreadable_or_unsafe"


def _check_policy(
    root: Path, targets: dict[str, Any], rows: dict[str, tuple[int, str]],
    output: dict[str, Any], findings: list[dict[str, str]],
) -> None:
    for key, live, stock in (
        ("global_agents", "AGENTS.md", "universal/AGENTS.automation-case-policy.md"),
        ("default_rules", "rules/default.rules", "universal/rules/gh-pr-merge-authority.rules"),
    ):
        record = targets.get(key)
        if record is None or isinstance(record, dict) and record.get("managed") is False:
            output["policy"][key] = "not_managed"
            continue
        status = (
            _policy_status(root, root / live, stock, record, rows)
            if isinstance(record, dict) and record.get("managed") is True
            else "unreadable_or_unsafe"
        )
        output["policy"][key] = status
        if status in ("missing", "managed_block_modified", "managed_block_missing_or_ambiguous", "unreadable_or_unsafe"):
            findings.append({"path": live, "status": status})
        elif status == "managed_block_unverified":
            output["issues"].append(f"The managed block in {live} could not be verified against the available release material.")


def _inspect_payload(
    root: Path, pointer: dict[str, Any], output: dict[str, Any]
) -> bool:
    support = root / "coding-os"
    manifest_path = support / "install-manifest.json"
    if pointer.get("install_manifest_path") != str(manifest_path):
        raise InspectionError("install pointer references a noncanonical manifest path")
    manifest, manifest_digest = _json(manifest_path, root)
    if manifest_digest != pointer.get("install_manifest_sha256"):
        raise InspectionError("install manifest bytes differ from the current pointer")
    version = manifest.get("manifest_version")
    profile = manifest.get("profile", "full" if version == 3 else None)
    if (
        (version, profile) not in ((3, "full"), (4, "core"))
        or pointer.get("profile", "full") != profile
        or manifest.get("transaction_protocol") != TRANSACTION_PROTOCOL
    ):
        raise InspectionError("unsupported or conflicting installation profile records")

    targets = _object(manifest.get("targets"), "installation target inventory")
    if targets.get("skills_root") != str(root / "skills") or targets.get("support_root") != str(support):
        raise InspectionError("installation target roots are not canonical")
    package = _object(manifest.get("package"), "installation package record")
    source = _object(manifest.get("source"), "installation source record")
    transaction = _object(manifest.get("transaction"), "installation transaction record")
    commit = _hex_digest(source.get("git_commit"), length=40)
    digest = _hex_digest(package.get("bundle_sha256"))
    pin = manifest.get("runtime_pin")
    if (
        pointer.get("bundle_sha256") != digest
        or pointer.get("transaction_id") != transaction.get("id")
        or pointer.get("runtime_pin") != pin
        or (profile == "core" and pin is not None)
    ):
        raise InspectionError("installation identity conflicts with the current pointer")
    if profile == "full":
        pin = _object(pin, "campaign runtime pin")
        if (
            set(pin) != RUNTIME_PIN_FIELDS
            or any(not isinstance(value, str) or not value for value in pin.values())
            or pin.get("source_commit") != commit
            or pin.get("bundle_digest") != digest
            or pin.get("install_transaction") != transaction.get("id")
        ):
            raise InspectionError("campaign runtime pin conflicts with installed provenance")

    output["profile"] = profile
    output["release"] = {"version": package.get("version"), "source_commit": commit, "bundle_sha256": digest}
    bundle_path = support / "install-bundle.manifest.json"
    bundle, bundle_hash = _json(bundle_path, root)
    if source.get("bundle_manifest_sha256") != bundle_hash or bundle.get("aggregate_sha256") != digest:
        raise InspectionError("installed bundle manifest differs from its source pin")
    rows = _bundle_entries(bundle)
    if profile == "core":
        pack, pack_digest = _json(support / "pack.manifest.json", root)
        if rows.get("pack.manifest.json", (None, None))[1] != pack_digest:
            raise InspectionError("installed pack manifest differs from its source pin")
        layout = _object(targets.get("payload_layout"), "installed payload layout")
        for key in ("skill_entry_paths", "support_entry_paths"):
            if not isinstance(layout.get(key), list):
                raise InspectionError("malformed Core payload inventory")
        selected = {_relative(path) for path in layout["skill_entry_paths"] + layout["support_entry_paths"]}
        if selected != _core_entries(pack, rows):
            raise InspectionError("installed Core inventory differs from the release profile")
    paths = _object(manifest.get("preserved_paths"), "preserved paths")
    preserved = _object(paths.get("skills"), "preserved skills")
    if not set(preserved) <= PRESERVABLE_SKILLS or any(
        not isinstance(record, dict) or record.get("managed") is not False
        or record.get("path") != str(root / "skills" / name)
        for name, record in preserved.items()
    ):
        raise InspectionError("invalid preserved skill ownership")
    output["preserved_skills"] = sorted(preserved)
    expected = _layout_entries(targets, profile, rows, set(preserved))
    names = _managed_skills(root, targets, expected)
    findings: list[dict[str, str]] = output["integrity"]["findings"]
    for target, (size, sha256) in expected.items():
        _check_file(root, root / target, findings, sha256, size)
    pinned_drift = bool(findings)
    output["integrity"]["checked_files"] = len(expected)

    expected_support = {root / target for target in expected if target.parts[0] == "coding-os"}
    expected_support.update({manifest_path, bundle_path})
    generated = manifest.get("generated_files")
    if not isinstance(generated, list):
        raise InspectionError("malformed generated support inventory")
    for record in generated:
        record = _object(record, "generated support entry")
        relative = _relative(record.get("path"))
        if relative != "install-manifest.json":
            generated_path = support / relative
            expected_support.add(generated_path)
            _check_file(root, generated_path, findings, _hex_digest(record.get("sha256")))
    managed_directories = {support: expected_support}
    for name in sorted(names):
        managed_directories[root / "skills" / name] = {
            root / target for target in expected if target.parts[:2] == ("skills", name)
        }
    for directory, allowed in managed_directories.items():
        for unexpected in sorted(set(_tree(root, directory, findings)) - allowed):
            findings.append({"path": _as_relative(unexpected, root), "status": "unexpected"})
    if profile == "full":
        _check_hook(root, targets, findings)
        guard = manifest.get("campaign_install_guard")
        if guard == CAMPAIGN_INSTALL_GUARD:
            lock = root / ".coding-os-install" / "install.lock"
            try:
                guard_status = "present" if _file_info(lock, root) is not None else "missing"
            except (OSError, InspectionError):
                guard_status = "unreadable_or_unsafe"
            if guard_status != "present":
                findings.append({"path": _as_relative(lock, root), "status": guard_status})
                output["issues"].append("The shared campaign install lock is unavailable.")
        elif guard is None:
            guard_status = "not_required"
        else:
            guard_status = "unverified"
            output["issues"].append("The recorded campaign install guard is unsupported.")
        output["install_guard"] = guard_status
    _check_policy(root, targets, rows, output, findings)
    output["integrity"]["status"] = "drift" if findings else "matches_record"
    return pinned_drift


def _pending_transactions(root: Path) -> list[dict[str, str]]:
    directory = root / ".coding-os-install" / "transactions"
    info = _metadata(directory, root)
    if info is None:
        return []
    if not stat.S_ISDIR(info.st_mode):
        raise InspectionError("installation transaction directory is invalid")
    pending = []
    for child in sorted(directory.iterdir()):
        child_info = _metadata(child, root)
        if child_info is None or not stat.S_ISDIR(child_info.st_mode):
            continue
        journal = child / "journal.json"
        if _file_info(journal, root) is None:
            pending.append({"id": child.name, "status": "MISSING_JOURNAL"})
            continue
        record, _ = _json(journal, root)
        status = record.get("status")
        if status not in ("COMMITTED", "ROLLED_BACK", "NOOP"):
            pending.append({
                "id": child.name,
                "status": status if status in ("IN_PROGRESS", "RECOVERY_FAILED") else "UNKNOWN",
            })
    return pending


def _unrecorded_profile(root: Path, uninstalled: bool = False) -> str:
    for directory in ("coding-os", "coding-os-starter"):
        support = root / directory
        if _metadata(support, root) is None:
            continue
        if uninstalled:
            raise InspectionError("support files remain after the uninstall pointer was committed")
        modern = support / "install-manifest.json"
        legacy = support / "install-manifest.txt"
        if _file_info(modern, root) is not None:
            data, _ = _json(modern, root)
            if data.get("manifest_version") == 2 and isinstance(data.get("package"), str) and data["package"] in LEGACY_PACKAGES:
                return "legacy"
        elif _file_info(legacy, root) is not None:
            lines = legacy.read_text(encoding="utf-8-sig").splitlines()
            if "ManifestVersion=2" in lines and any(f"Package={name}" in lines for name in LEGACY_PACKAGES):
                return "legacy"
        raise InspectionError("support files exist without a verified committed install pointer")
    return "uninstalled" if uninstalled else "absent"


def _database_signature(root: Path, database: Path) -> dict[Path, tuple[int, int, int, int, int]]:
    if _file_info(database.with_name(database.name + "-journal"), root) is not None:
        raise InspectionError("campaign database has a rollback journal")
    paths = {}
    for path in (database, database.with_name(database.name + "-wal")):
        info = _file_info(path, root)
        if info is not None:
            paths[path] = (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
    return paths


def _snapshot_database(root: Path, database: Path, destination: Path) -> None:
    """Read a stable bounded copy of the database and WAL without opening live SQLite."""
    before = _database_signature(root, database)
    if database not in before:
        raise InspectionError("campaign database disappeared during inspection")
    if sum(identity[2] for identity in before.values()) > DATABASE_COPY_LIMIT:
        raise InspectionError("campaign database and WAL exceed the inspection size limit")
    digests = {}
    for path, (_, _, size, _, _) in before.items():
        with path.open("rb") as source, (destination / path.name).open("xb") as copy:
            digest = hashlib.sha256()
            remaining = size
            while remaining:
                chunk = source.read(min(CHUNK_SIZE, remaining))
                if not chunk:
                    break
                copy.write(chunk)
                digest.update(chunk)
                remaining -= len(chunk)
            if remaining or source.read(1):
                raise InspectionError("campaign database or WAL changed during inspection")
            digests[path] = digest.hexdigest()
    if (
        _database_signature(root, database) != before
        or any(_file_digest(path, limit=before[path][2]) != digest for path, digest in digests.items())
        or _database_signature(root, database) != before
    ):
        raise InspectionError("campaign database or WAL changed during inspection")


def _campaign_history(root: Path, expected_pin: dict[str, Any] | None = None) -> dict[str, Any]:
    database = root / "coding-os-state" / "campaigns.sqlite3"
    try:
        if _file_info(database, root) is None:
            return {"status": "absent"}
        temporary_root = Path(tempfile.gettempdir()).resolve()
        if temporary_root.is_relative_to(root):
            raise InspectionError("temporary storage must be outside the inspected Codex home")
        with tempfile.TemporaryDirectory(prefix="coding-os-inspect-", dir=temporary_root) as folder:
            destination = Path(folder)
            _snapshot_database(root, database, destination)
            uri = (destination / database.name).as_uri() + "?mode=ro"
            with closing(sqlite3.connect(uri, uri=True, timeout=0.25)) as connection:
                connection.execute("PRAGMA trusted_schema=OFF")
                connection.execute("PRAGMA query_only=ON")
                connection.execute("BEGIN")
                version, = connection.execute("PRAGMA user_version").fetchone()
                if version != 1:
                    raise InspectionError(f"unsupported campaign database schema {version}")
                if connection.execute("PRAGMA quick_check(1)").fetchone() != ("ok",):
                    raise InspectionError("captured campaign database failed SQLite quick_check")
                if expected_pin is not None:
                    transaction = expected_pin["install_transaction"]
                    row = connection.execute(
                        "SELECT installation_json FROM runtime_installations WHERE installation_id=?",
                        (transaction,),
                    ).fetchone()
                    if row is None:
                        raise InspectionError("campaign history does not contain the installed runtime identity")
                    try:
                        recorded = json.loads(row[0])
                    except (TypeError, ValueError) as exc:
                        raise InspectionError("campaign history contains an invalid runtime identity") from exc
                    if recorded != {"installation_id": transaction, **expected_pin}:
                        raise InspectionError("campaign history runtime identity differs from the installed runtime")
                for table in ("campaigns", "leases", "external_effect_outbox"):
                    row = connection.execute(
                        "SELECT type FROM sqlite_schema WHERE name=?",
                        (table,),
                    ).fetchone()
                    if row != ("table",):
                        raise InspectionError(f"unsupported campaign database object {table}")
                states = dict(connection.execute("SELECT state, count(*) FROM campaigns GROUP BY state"))
                if any(not isinstance(state, str) for state in states):
                    raise InspectionError("campaign database contains an invalid campaign state")
                latest = connection.execute(
                    "SELECT campaign_id, state, store_revision FROM campaigns ORDER BY rowid DESC LIMIT ?",
                    (HISTORY_LIMIT,),
                )
                entries = [
                    {"campaign_id": identifier, "state": state, "store_revision": revision}
                    for identifier, state, revision in latest
                ]
                if any(
                    not isinstance(entry["campaign_id"], str)
                    or type(entry["store_revision"]) is not int for entry in entries
                ):
                    raise InspectionError("campaign database contains invalid campaign history")
                open_leases, = connection.execute("SELECT count(*) FROM leases WHERE state='ACTIVE'").fetchone()
                open_effects = dict(connection.execute(
                    "SELECT state, count(*) FROM external_effect_outbox "
                    "WHERE state IN ('PREPARED', 'EXECUTING', 'AMBIGUOUS') GROUP BY state"
                ))
                return {
                    "status": "observed",
                    "schema_version": version,
                    "campaigns_by_state": states,
                    "recent_campaigns": entries,
                    "active_leases": open_leases,
                    "unsettled_effects_by_state": open_effects,
                }
    except (InspectionError, OSError, sqlite3.Error) as exc:
        return {"status": "unavailable", "reason": str(exc)}


def inspect_install(codex_home: Path, *, campaign_history: bool = True) -> dict[str, Any]:
    root = Path(os.path.abspath(codex_home.expanduser()))
    pointer_path = root / ".coding-os-install" / "current.json"
    output: dict[str, Any] = {
        "status": "complete",
        "profile": "unknown",
        "release": None,
        "integrity": {"status": "unverified", "checked_files": 0, "findings": []},
        "preserved_skills": [],
        "policy": {},
        "install_guard": "not_applicable",
        "pending_transactions": [],
        "issues": [],
    }
    root_checked = False
    pinned_drift = False
    expected_pin = None
    try:
        _metadata(root, Path(root.anchor))
        root_checked = True
        pending = _pending_transactions(root)
        output["pending_transactions"] = pending
        pointer_digest = None
        if _file_info(pointer_path, root) is None:
            output["profile"] = _unrecorded_profile(root)
        else:
            pointer, pointer_digest = _json(pointer_path, root)
            if pointer.get("protocol") != TRANSACTION_PROTOCOL:
                raise InspectionError("unsupported current install pointer protocol")
            if pointer.get("status") == "uninstalled":
                output["profile"] = _unrecorded_profile(root, uninstalled=True)
            elif pointer.get("status") == "committed":
                pinned_drift = _inspect_payload(root, pointer, output)
                if output["profile"] == "full":
                    expected_pin = pointer["runtime_pin"]
            else:
                raise InspectionError("current install pointer is not in a supported state")
        current_pointer = _file_info(pointer_path, root)
        if (
            (_file_digest(pointer_path) if current_pointer is not None else None) != pointer_digest
            or _pending_transactions(root) != pending
        ):
            raise InspectionError("installation records changed during inspection")
        if pending:
            output["issues"].append("Installation has unfinished transaction records.")
        if output["profile"] == "legacy":
            output["issues"].append("Legacy install identified. Its payload could not be verified.")
    except (InspectionError, OSError, UnicodeError) as exc:
        output["integrity"]["status"] = "unverified"
        output["issues"].append(str(exc))

    state_file = "unverified"
    if root_checked:
        try:
            state = _file_info(root / "coding-os-state" / "campaigns.sqlite3", root)
            state_file = "present" if state is not None and state.st_size > 0 else "missing"
        except (InspectionError, OSError):
            state_file = "unreadable_or_unsafe"
    if not campaign_history:
        history = {"status": "skipped"}
    elif root_checked:
        history = _campaign_history(root, expected_pin)
    else:
        history = {"status": "unavailable", "reason": "cannot safely access the inspected Codex home"}
    if history["status"] == "unavailable":
        output["issues"].append("Campaign history could not be verified from a stable read-only copy.")
    if output["profile"] == "full" and state_file != "present":
        output["issues"].append("The Full installation has no readable, nonempty campaign database.")
    elif output["profile"] == "absent" and state_file == "present":
        output["issues"].append("Campaign records exist without an installation pointer. Preserve the records while checking install provenance.")
    if any(item["status"] == "unreadable_or_unsafe" for item in output["integrity"]["findings"]):
        output["issues"].append("One or more managed paths could not be safely inspected.")
    if output["issues"]:
        output["status"] = "incomplete"
    profile, integrity = output["profile"], output["integrity"]["status"]
    if profile in {"core", "absent", "uninstalled"}:
        availability = "not_installed"
    elif profile == "full" and not output["pending_transactions"] and integrity != "unverified":
        if pinned_drift:
            availability = "integrity_blocked"
        elif output["install_guard"] not in {"not_required", "present"}:
            availability = "install_guard_unavailable"
        elif state_file != "present":
            availability = "campaign_state_unavailable"
        elif history["status"] == "unavailable":
            availability = "campaign_history_unverified"
        elif integrity == "drift":
            availability = "installation_drift"
        else:
            availability = "payload_matches_record"
    else:
        availability = "unverified"
    output["campaign"] = {"availability": availability, "state_file": state_file, "history": history}

    recommendations = []
    if output["pending_transactions"]:
        recommendations.append("Resolve the unfinished transaction through the supported installer recovery procedure.")
    if profile == "legacy":
        recommendations.append("Consult the legacy installation migration instructions for this release.")
    if integrity == "drift":
        output["integrity"]["findings"].sort(key=lambda item: (item["path"], item["status"]))
        counts = Counter(item["status"] for item in output["integrity"]["findings"])
        output["integrity"]["findings_by_status"] = dict(sorted(counts.items()))
        recommendations.append("Preserve local changes and compare the reported paths with verified release material.")
    if (
        history.get("active_leases")
        or history.get("unsettled_effects_by_state")
        or any(history.get("campaigns_by_state", {}).get(state) for state in (
            "APPROVED", "RUNNING", "WAITING_EXTERNAL", "WAITING_HUMAN",
        ))
    ):
        recommendations.append("Resolve existing campaign work through its supported owner before replacing the runtime.")
    output["upgrade"] = {
        "recommendations": recommendations,
        "note": "Use the verified installer preflight to determine upgrade readiness.",
    }
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=Path.home() / ".codex")
    parser.add_argument("--no-campaign-history", action="store_true")
    args = parser.parse_args()
    result = inspect_install(args.codex_home, campaign_history=not args.no_campaign_history)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())

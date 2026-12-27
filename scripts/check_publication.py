"""Screen public release material without logging the matched text."""

import argparse
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
DOMAINS = {"gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "live.com", "msn.com", "yahoo.com", "ymail.com", "icloud.com", "me.com", "mac.com", "proton.me", "protonmail.com", "pm.me", "aol.com", "zoho.com", "fastmail.com", "gmx.com", "gmx.net", "mail.com", "yandex.com", "yandex.ru", "hey.com", "tutanota.com", "tuta.io", "qq.com", "163.com", "126.com"}
ALLOW_USERS = {"test", "private-user", "runner", "runneradmin", "example", "ci", "actions", "github-actions", "codespace", "vscode", "circleci", "travis", "gitlab-runner", "ubuntu", "vssadministrator", "jenkins", "buildkite", "docker", "azp", "public", "default", "shared"}
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]{1,96}@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)")
HOME_RE = re.compile(r"""(?i)(?:^|[\s"'(=,;])(?:[A-Za-z]:[\\/]+Users[\\/]+|/Users/|(?:/var)?/home/)([^\s\\/"'`<>:;,#?)\]]+)""")
EXCLUSIONS = Path(__file__).resolve().parents[1] / ".release-exclusions.local.txt"
TERMS = tuple(
    line.strip().casefold() for line in EXCLUSIONS.read_text("utf-8-sig").splitlines()
    if line.strip() and not line.strip().startswith("#")
) if EXCLUSIONS.is_file() else ()


def scan(text: str, label: str, hits: set[tuple[str, str]]) -> None:
    if TERMS:
        folded = text.casefold()
        if any(term in folded for term in TERMS):
            hits.add(("local-exclusion", label))
    for m in EMAIL_RE.finditer(text):
        dom = m.group(1).lower()
        if any(dom == d or dom.endswith("." + d) for d in DOMAINS):
            hits.add(("personal-email", label))
    for m in HOME_RE.finditer(text):
        user = m.group(1)
        u = user.lower()
        if user[0] not in "$%{[*." and u not in ALLOW_USERS and not u.startswith(("test-", "example-", "runner-")):
            hits.add(("home-path", label))


def scan_path(path: Path, hits: set[tuple[str, str]]) -> None:
    scan(path.name, "path-name", hits)
    items = [path] if path.is_file() else (i for i in path.rglob("*") if ".git" not in i.parts)
    for item in items:
        if item is not path:
            scan(item.relative_to(path).as_posix(), "path-name", hits)
        if item.is_file() and item.suffix.lower() == ".zip":
            with zipfile.ZipFile(item) as zf:
                for info in zf.infolist():
                    scan(info.filename, "zip-name", hits)
                    if not info.is_dir():
                        scan(zf.read(info).decode("utf-8", "replace"), "zip-content", hits)
        elif item.is_file():
            scan(item.read_bytes().decode("utf-8", "replace"), "file-content", hits)


def scan_git(base: str, hits: set[tuple[str, str]]) -> None:
    if not re.fullmatch(r"(?:0|[0-9a-f]{40})", base):
        raise SystemExit(2)
    rev = "HEAD" if re.fullmatch(r"0+", base) else f"{base}..HEAD"
    res = subprocess.run(["git", "log", "--format=%an%n%ae%n%cn%n%ce%n%B", rev, "--"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode: raise SystemExit(2)
    scan(res.stdout, "git-log", hits)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="")
    ap.add_argument("paths", nargs="*")
    args = ap.parse_args()
    hits: set[tuple[str, str]] = set()
    ep = os.environ.get("GITHUB_EVENT_PATH")
    if ep and Path(ep).is_file():
        pr = (json.loads(Path(ep).read_bytes().decode("utf-8", "replace")) or {}).get("pull_request") or {}
        if isinstance(pr, dict):
            scan(f"{pr.get('title') or ''}\n{pr.get('body') or ''}", "github-event", hits)
            scan((pr.get("head") or {}).get("ref", ""), "branch", hits)
    scan(os.environ.get("GITHUB_REF_NAME", ""), "ref", hits)
    if args.base:
        scan_git(args.base, hits)
    for raw in args.paths:
        p = Path(raw)
        if not p.exists(): return 2
        scan_path(p, hits)
    for kind, src in sorted(hits):
        print(f"blocked:{kind}:{src}", file=sys.stderr)
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())

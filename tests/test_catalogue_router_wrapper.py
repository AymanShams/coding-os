"""Ensure the retired catalogue router cannot return through the install bundle."""

import json
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
RETIRED_ROUTER_PATHS = (
    ".agents/skills/catalogue-router",
    "capability-index",
    "capability-routing",
    "hooks/capability-router",
)


class CatalogueRouterWrapperTests(unittest.TestCase):
    def test_retired_router_sources_are_absent(self) -> None:
        for relative in RETIRED_ROUTER_PATHS:
            with self.subTest(path=relative):
                root = REPO_ROOT / relative
                self.assertFalse(root.is_file() or root.is_symlink())
                self.assertFalse(any(entry.is_file() for entry in root.rglob("*")))

    def test_retired_router_is_not_in_pack_or_install_bundle(self) -> None:
        pack = json.loads((REPO_ROOT / "pack.manifest.json").read_text(encoding="utf-8"))
        bundle = json.loads((REPO_ROOT / "install-bundle.manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn(
            "catalogue-router", {item["name"].casefold() for item in pack["bundled_skills"]}
        )
        for entry in bundle["entries"]:
            path = entry["path"].replace("\\", "/").casefold()
            with self.subTest(path=path):
                self.assertFalse(
                    any(
                        path == prefix or path.startswith(prefix + "/")
                        for prefix in RETIRED_ROUTER_PATHS
                    )
                )


if __name__ == "__main__":
    unittest.main()

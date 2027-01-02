#!/usr/bin/env python3
"""Exercise branch builds and the staged dev workflow in a disposable local repository."""
from pathlib import Path
from datetime import datetime
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import build
import package


class ChannelTests(unittest.TestCase):
    def test_eastern_midnight(self):
        for instant, expected in [
            ("2026-12-25T00:07:41+00:00", "2026.12.24"),
            ("2026-12-25T04:59:59+00:00", "2026.12.24"),
            ("2026-12-25T05:00:00+00:00", "2026.12.25"),
            ("2026-07-02T03:59:59+00:00", "2026.07.01"),
            ("2026-07-02T04:00:00+00:00", "2026.07.02"),
        ]:
            self.assertEqual(package.eastern_date(datetime.fromisoformat(instant)), expected)

    def test_retired_revision(self):
        self.assertEqual(package.next_version("2026.12.24", ["2026.12.24.02"]), "2026.12.24.03")
        self.assertEqual(package.next_version("2026.12.25", ["2026.12.24.03"]), "2026.12.25.02")
        self.assertEqual(package.next_version("2026.12.26", ["2026.12.25.02"]), "2026.12.26.01")
        base = "bbe1aaed386fe1fd03d6ab7c7e25e338282bdc6d"
        old, new = b"2026.12.25.01", b"2026.12.24.03"
        self.assertTrue(package.is_date_correction("dev", base, old, new))
        self.assertFalse(package.is_date_correction("main", base, old, new))
        self.assertFalse(package.is_date_correction("dev", "1" * 40, old, new))
        self.assertFalse(package.is_date_correction("dev", base, old, new + b"changed"))

    def test_ordering(self):
        day = "2026.12.24"
        for old, new in [([], ".01"), ([day], ".01"), ([day + ".01"], ".02"),
                         ([day + ".09", day + ".01"], ".10"), (["2026.12.23.99"], ".01")]:
            version = package.next_version(day, old)
            self.assertEqual(version, day + new)
            self.assertGreater(version, max(old, default=""))
        for old in [day + ".99", "2026.12.25.01"]:
            with self.assertRaises(ValueError):
                package.next_version(day, [old])

    def test_channel_selection(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ca").mkdir()
            shutil.copyfile(ROOT / build.CA, root / build.CA)
            for branch in ("dev", "main"):
                (root / build.NAME).write_bytes(build.build(ROOT, branch))
                self.assertEqual(build.detect_branch(root), branch)
                build.sync_template(root, branch, "2026.12.25.02", False)
                ca = ET.parse(root / build.CA)
                self.assertEqual(ca.findtext("PluginURL"), build.channel_url(branch))
                self.assertNotIn("crimson-core-login.plg", (root / build.CA).read_text(encoding="utf8"))
                self.assertIn(f"/{branch}/src/", ca.findtext("Icon"))
                self.assertEqual(ca.findtext("Date"), "2026-12-25")
                with self.assertRaises(ValueError):
                    build.sync_template(root, "main" if branch == "dev" else "dev", "2026.12.25.02", True)
            (root / build.NAME).write_text('<PLUGIN pluginURL="https://example.org/other.plg"/>')
            with self.assertRaises(ValueError):
                build.detect_branch(root)

    def test_staged_package_tags_reserve_versions(self):
        refs = "\n".join(["refs/tags/dev-2026.12.24.01", "refs/tags/packages-2026.12.24.02",
                          "refs/tags/v2026.12.24.03", "refs/tags/dev-unrelated"])
        with patch.object(package, "git", return_value=refs):
            self.assertEqual(list(package.known_versions())[1:],
                             ["2026.12.24.01", "2026.12.24.02", "2026.12.24.03"])

    def test_dev_finalize(self):
        with TemporaryDirectory() as temp:
            repo = Path(temp)
            for name in ("src", "ca", "scripts", "companion"):
                shutil.copytree(ROOT / name, repo / name, ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copyfile(ROOT / ".gitignore", repo / ".gitignore")
            (repo / "VERSION").write_text("2020.01.01.01\n")
            (repo / "CHANGELOG.md").write_text("# Changes\n\n## 2020.01.01.01\n\n- Initial build\n")

            def run(*args, success=True):
                proc = subprocess.run(args, cwd=repo, capture_output=True, text=True)
                self.assertEqual(proc.returncode == 0, success, proc.stdout + proc.stderr)
                return proc.stdout.strip()

            run("git", "init", "-b", "dev")
            run("git", "config", "user.name", "Test")
            run("git", "config", "user.email", "test@example.org")
            run(sys.executable, "scripts/build.py")
            run("git", "add", ".")
            run("git", "commit", "-m", "Base")
            base = run("git", "rev-parse", "HEAD")
            finalize = ["bash", "scripts/dev_finalize.sh", "--message", "Test update"]
            (repo / "src/README.md").write_text("Updated\n")
            run("git", "add", "src")
            run(*finalize, success=False)
            run(sys.executable, "scripts/build.py")
            run(sys.executable, "scripts/package.py", "guard", "--branch", "dev", "--base", base, success=False)
            run("git", "add", *package.MANIFESTS)
            run(*finalize, "--note", "Updated the plugin description.")
            first = ET.parse(repo / build.NAME).getroot()
            self.assertGreater(first.get("version"), "2020.01.01.01")
            self.assertEqual(first.get("pluginURL"), build.channel_url("dev"))
            login = ET.parse(repo / "crimson-core-login.plg").getroot()
            self.assertEqual(login.get("version"), first.get("version"))
            self.assertEqual(login.get("pluginURL"), build.channel_url("dev", "crimson-core-login"))
            self.assertIn("/download/dev-" + first.get("version") + "/", login.findtext("FILE/URL"))
            self.assertFalse(run("git", "status", "--porcelain"))
            (repo / "guide.md").write_text("Documentation only\n")
            run("git", "add", "guide.md")
            run(*finalize)
            self.assertEqual(ET.parse(repo / build.NAME).getroot().get("version"), first.get("version"))
            run("git", "switch", "-c", "main")
            run(*finalize, success=False)
            run(sys.executable, "scripts/package.py", "prepare", "--branch", "main", "--note", "Stable.")
            main = ET.parse(repo / build.NAME).getroot()
            self.assertGreater(main.get("version"), first.get("version"))
            self.assertEqual(main.get("pluginURL"), build.channel_url("main"))
            main_login = ET.parse(repo / "crimson-core-login.plg").getroot()
            self.assertEqual(main_login.get("version"), main.get("version"))
            self.assertEqual(main_login.get("pluginURL"), build.channel_url("main", "crimson-core-login"))
            self.assertIn("/download/packages-" + main.get("version") + "/", main_login.findtext("FILE/URL"))
            self.assertNotIn("/dev/", main_login.get("pluginURL"))
            run(sys.executable, "scripts/build.py", "--check")
            run(sys.executable, "scripts/build.py", "--check", "--branch", "dev", success=False)
            (repo / "crimson-core-login.plg").write_bytes(ET.tostring(login))
            run(sys.executable, "scripts/package.py", "guard", "--branch", "main", success=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)

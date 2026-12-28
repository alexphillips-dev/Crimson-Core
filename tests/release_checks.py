"""Exercise publication checks without creating remote branches, tags or releases."""
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build
import release


class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.version = build.release_notes(build.ROOT)[0]

    def test_tag_requires_exact_main_and_version(self):
        sha = "a" * 40
        with patch.object(release, "git", return_value=sha), patch.object(release.package, "guard") as guard:
            release.check_tag("v" + self.version, sha)
            guard.assert_called_once_with("main", None)
            for tag, head in (("v0", sha), ("v" + self.version, "b" * 40)):
                with self.assertRaises(SystemExit):
                    release.check_tag(tag, head)
        with patch.object(release, "git", side_effect=[sha, "b" * 40]):
            with self.assertRaises(SystemExit):
                release.check_tag("v" + self.version, sha)

    def test_check_must_match_workflow_branch_sha_and_latest_run(self):
        run = dict(path=".github/workflows/ci.yml", head_branch="main", head_sha="abc", conclusion="success")
        for changes in (None, {"path": "other"}, {"head_branch": "dev"}, {"head_sha": "old"},
                        {"conclusion": "failure"}, {"conclusion": None}):
            runs = [run] if changes is None else [dict(run, **changes)]
            if changes and "conclusion" in changes:
                runs.append(run)
            with patch.object(release, "gh", return_value=json.dumps({"workflow_runs": runs})):
                if changes:
                    with self.assertRaises(SystemExit):
                        release.passed("main", "abc")
                else:
                    release.passed("main", "abc")

    def test_dev_preflight_verifies_published_bytes_without_actions(self):
        for action in ("prepare", "archive"):
            argv = ["release.py", action, "--note", "Test candidate"]
            with self.subTest(action=action), patch.object(sys, "argv", argv), \
                    patch.object(release, "refresh"), patch.object(release, "git", return_value="dev"), \
                    patch.object(release, "run"), patch.object(release, "archive"), \
                    patch.object(release, "prepare"), patch.object(release.package, "verify_remote") as remote, \
                    patch.object(release, "gh") as gh:
                release.main()
                remote.assert_called_once_with("dev")
                gh.assert_not_called()
        with patch.object(release, "gh") as gh, self.assertRaises(SystemExit):
            release.passed("dev", "abc")
        gh.assert_not_called()

    def test_sync_preserves_main_validation_and_pushes_dev_without_hooks(self):
        with patch.object(sys, "argv", ["release.py", "sync"]), patch.object(release, "refresh"), \
                patch.object(release, "git", return_value="abc"), patch.object(release, "on_branch"), \
                patch.object(release, "run") as run, patch.object(release, "passed") as passed, \
                patch.object(release, "verify") as verify, patch.object(release, "prepare"), \
                patch.object(release.package, "verify_remote"):
            release.main()
            passed.assert_called_once_with("main", "abc")
            verify.assert_called_once_with("v" + self.version)
            run.assert_any_call("git", "push", "--no-verify", "origin", "HEAD:refs/heads/dev")

    def test_release_title_is_the_numeric_version(self):
        tag = "v" + self.version
        for title in (self.version, tag, "Crimson Core " + self.version, ""):
            metadata = json.dumps({"tag_name": tag, "name": title})
            with self.subTest(title=title), patch.object(release, "check_tag"), \
                    patch.object(release, "git", return_value="abc"), \
                    patch.object(release, "gh", side_effect=["abc", metadata]), \
                    patch.object(release, "run") as run, patch.object(release, "verify_files"), \
                    patch.object(release.package, "verify_remote") as remote:
                if title == self.version:
                    release.verify(tag)
                    remote.assert_called_once_with("main")
                else:
                    with self.assertRaisesRegex(SystemExit, "Release title"):
                        release.verify(tag)
                    run.assert_not_called()

    def test_publication_notes_match_installer_and_history(self):
        previous, sha = "v2020.01.01.01", "a" * 40
        body = release.publication_notes(previous, sha)
        self.assertTrue(body.startswith("## Crimson Core " + self.version + "\n"))
        self.assertIn(build.channel_url("main"), body)
        self.assertIn("### Changes\n\n" + build.release_notes(build.ROOT)[1], body)
        self.assertIn(build.sha256((build.ROOT / build.NAME).read_bytes()), body)
        self.assertIn(f"/compare/{previous}...{sha}", body)
        for invalid in ("", "v" + self.version, "main", "v9999.12.31.01"):
            with self.assertRaises(SystemExit):
                release.publication_notes(invalid, sha)

    def test_edited_download_or_checksum_is_rejected(self):
        data = (build.ROOT / build.NAME).read_bytes()
        installer = self.root / build.NAME
        checksums = self.root / "SHA256SUMS"
        installer.write_bytes(data)
        checksums.write_bytes(f"{build.sha256(data)}  {build.NAME}\n".encode())
        release.verify_files(self.root)
        installer.write_bytes(data + b" ")
        with self.assertRaises(SystemExit):
            release.verify_files(self.root)
        installer.write_bytes(data)
        checksums.write_bytes(b"")
        with self.assertRaises(SystemExit):
            release.verify_files(self.root)

    def test_ca_channel_and_metadata(self):
        path = self.root / build.CA
        path.parent.mkdir()
        shutil.copyfile(build.ROOT / build.CA, path)
        for branch in ("main", "dev"):
            build.sync_template(self.root, branch, self.version, False)
            build.sync_template(self.root, branch, self.version, True)
            xml = ET.parse(path).getroot()
            self.assertEqual(xml.findtext("Beta"), str(branch == "dev"))
            self.assertEqual(xml.findtext("PluginURL"), build.channel_url(branch))
            self.assertEqual(len(xml.findall("Screenshot")), 3)
            for image in xml.findall("Screenshot") + xml.findall("Icon"):
                base = f"{build.RAW}/{branch}/"
                self.assertTrue(image.text.startswith(base))
                self.assertTrue((build.ROOT / image.text.removeprefix(base)).is_file())
        original = path.read_text(encoding="utf-8")
        for old in ("<Beta>True", "/dev/screenshots/", "https://github.com/", "<PluginURL>", "7.2.0"):
            path.write_text(original.replace(old, old + "wrong"), encoding="utf-8")
            with self.assertRaises(ValueError, msg=old):
                build.sync_template(self.root, "dev", self.version, True)

    def test_archive_integrity_no_overwrite(self):
        # Export the actual tracked commit into an isolated directory.
        with patch.object(build, "ROOT", self.root), patch.object(release.package, "guard"):
            release.archive(self.version)
            with self.assertRaises(SystemExit):
                release.archive(self.version)
        path, = (self.root / "Archives").glob("*.zip")
        self.assertEqual(build.sha256(path.read_bytes()), Path(str(path) + ".sha256").read_text().split()[0])
        with zipfile.ZipFile(path) as z:
            for name in (".github/workflows/ci.yml", "src/CrimsonCore.page", build.NAME):
                self.assertIn("Crimson-Core/" + name, z.namelist())


if __name__ == "__main__":
    unittest.main(verbosity=2)

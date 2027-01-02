"""Exercise publication checks without creating remote branches, tags or releases."""
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent
import unittest
from unittest.mock import call, patch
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
                patch.object(release, "check_origin") as origin, \
                patch.object(release, "git", return_value="abc"), patch.object(release, "on_branch"), \
                patch.object(release, "run") as run, patch.object(release, "passed") as passed, \
                patch.object(release, "verify") as verify, patch.object(release, "prepare"), \
                patch.object(release, "stage_packages") as stage, \
                patch.object(release.package, "verify_remote"):
            release.main()
            passed.assert_called_once_with("main", "abc")
            verify.assert_called_once_with("v" + self.version)
            origin.assert_called_once_with()
            stage.assert_called_once_with("dev")
            run.assert_any_call("git", "push", "--no-verify", "origin", "HEAD:refs/heads/dev")

    def test_packages_are_verified_before_branch_publication_and_tags_are_never_replaced(self):
        sha = "a" * 40
        names = {build.package_name(plugin, self.version) for plugin in build.PLUGINS}
        metadata = json.dumps(dict(isDraft=False, isPrerelease=True, assets=[{"name": n} for n in names]))
        for channel, prefix in (("dev", "dev-"), ("main", "packages-")):
            ref = "refs/tags/" + prefix + self.version
            for existing in ("", sha, "b" * 40):
                with self.subTest(channel=channel, existing=existing), \
                        patch.object(release, "clean"), patch.object(release, "check_origin"), \
                        patch.object(release.package, "guard"), patch.object(release, "run") as run, \
                        patch.object(release, "git", side_effect=["base", sha, "VERSION", existing,
                                                                 existing or sha, sha]), \
                        patch.object(build, "check"), patch.object(build, "payload", return_value=b"payload"), \
                        patch.object(release, "gh", side_effect=[metadata if existing else
                                                               subprocess.CalledProcessError(1, "gh")]), \
                        patch.object(release.package, "verify_packages") as verify:
                    # A package URL is only public after gh creates its release.
                    # The retry path already proved an existing release is present.
                    def verify_after_publication(name):
                        self.assertEqual(name, channel)
                        if not existing:
                            self.assertEqual(run.call_args.args[:3], ("gh", "release", "create"))
                    verify.side_effect = verify_after_publication
                    if existing and existing != sha:
                        with self.assertRaisesRegex(SystemExit, "another commit"):
                            release.stage_packages(channel)
                        verify.assert_not_called()
                    else:
                        release.stage_packages(channel)
                        verify.assert_called_once_with(channel)
                    pushes = [c for c in run.call_args_list if c.args[:2] == ("git", "push")]
                    creates = [c for c in run.call_args_list if c.args[:3] == ("gh", "release", "create")]
                    if existing:
                        self.assertFalse(pushes or creates)
                    else:
                        flags = ["--no-verify"] if channel == "dev" else []
                        self.assertEqual(pushes, [call("git", "push", *flags, "origin", sha + ":" + ref)])
                        self.assertEqual(len(creates), 1)
                        self.assertEqual({Path(p).name for p in creates[0].args[4:6]}, names)
                        for option in ("--verify-tag", "--latest=false", "--prerelease"):
                            self.assertIn(option, creates[0].args)

    def test_verification_downloads_both_public_manifests_and_both_archives(self):
        branch = build.detect_branch(build.ROOT)
        with patch.object(release.package, "verify_url") as verify, patch.object(release.package, "guard"):
            release.package.verify_remote(branch)
            self.assertEqual([c.args[0] for c in verify.call_args_list],
                             [build.channel_url(branch, p) for p in build.PLUGINS] +
                             [build.package_url(p, self.version, branch) for p in build.PLUGINS])
        with patch.object(release.package, "urlopen", side_effect=lambda *a, **kw: BytesIO(b"changed")), \
                patch.object(release.package.time, "sleep"), self.assertRaises(SystemExit):
            release.package.verify_url("https://example.test/asset", build.sha256(b"expected"), 128)

    def test_package_failure_blocks_dev_push(self):
        script = (build.ROOT / "scripts/dev_finalize.sh").read_text(encoding="utf8")
        self.assertIn("set -euo pipefail", script)
        self.assertLess(script.index("scripts/release.py publish-dev"), script.index("git push --no-verify"))
        with patch.object(sys, "argv", ["release.py", "sync"]), patch.object(release, "refresh"), \
                patch.object(release, "git", return_value="abc"), patch.object(release, "on_branch"), \
                patch.object(release, "run") as run, patch.object(release, "passed"), \
                patch.object(release, "verify"), patch.object(release, "prepare"), \
                patch.object(release, "stage_packages", side_effect=SystemExit("package mismatch")), \
                self.assertRaisesRegex(SystemExit, "package mismatch"):
            release.main()
        self.assertFalse(any(c.args[:2] == ("git", "push") for c in run.call_args_list))

    def test_exact_fetch_and_push_destinations(self):
        fetch, push = sorted(release.ORIGINS)
        with patch.object(release.subprocess, "check_output", side_effect=[fetch + "\n", push + "\n"]) as remote:
            release.check_origin()
            self.assertEqual([call.args[0] for call in remote.call_args_list], [
                ["git", "remote", "get-url", "--all", "origin"],
                ["git", "remote", "get-url", "--push", "--all", "origin"],
            ])
        for extra in ["", "elsewhere\n", fetch + "\nelsewhere\n", fetch + "\n" + push + "\n", push + "\n\n"]:
            for urls in ([extra, push], [fetch, extra]):
                with self.subTest(urls=urls), patch.object(release.subprocess, "check_output", side_effect=urls):
                    with self.assertRaisesRegex(SystemExit, "Unexpected origin"):
                        release.check_origin()

    @unittest.skipIf(sys.platform == "win32", "Run the workflow shell under Linux")
    def test_dev_finalize_refuses_a_second_destination_before_fetch(self):
        # Simulate a staged edit and an extra push URL. Every git call is a
        # local stub, so the test cannot fetch, commit or push anything.
        fake = self.root / "git"
        fake.write_text(dedent("""\
            #!/bin/bash
            case "$*" in
                "branch --show-current") echo dev ;;
                "diff --cached --quiet") exit 1 ;;
                "diff --quiet"|"ls-files --others --exclude-standard") ;;
                "rev-parse HEAD") echo abc ;;
                "remote get-url --all origin") echo https://github.com/alexphillips-dev/Crimson-Core.git ;;
                "remote get-url --push --all origin")
                    echo https://github.com/alexphillips-dev/Crimson-Core.git
                    echo elsewhere ;;
                *) echo "Unexpected command $*" >&2; exit 99 ;;
            esac
        """))
        fake.chmod(0o755)
        env = dict(os.environ, PYTHON=sys.executable, PATH=str(self.root) + os.pathsep + os.environ["PATH"])
        result = subprocess.run(["bash", "scripts/dev_finalize.sh", "--push", "--message", "test"],
                                cwd=build.ROOT, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Unexpected origin", result.stderr)

    @unittest.skipIf(sys.platform == "win32", "Run the workflow shell under Linux")
    def test_release_retry_verifies_without_republishing(self):
        workflow = (build.ROOT / ".github/workflows/ci.yml").read_text(encoding="utf8")
        publish, verify = workflow.split("- name: Publish a newer stable installer\n")[1].split(
            "- name: Verify public assets, checksums and provenance\n")
        self.assertNotIn("if:", verify.partition("run: |")[0])
        publish = dedent(publish.split("run: |\n")[1])
        verify = dedent(verify.split("run: |\n")[1])
        # Run the workflow shell with local stand-ins only. A failed verification
        # must still fail the retried job, even if the release is already public.
        stubs = r"""
            export LC_ALL=C RUNNER_TEMP="$PWD" GITHUB_REF_NAME=v2026.12.30.02
            gh() {
                case "$1 $2" in
                    "release list") echo "$latest" ;;
                    "release create") echo created ;;
                    *) exit 81 ;;
                esac
            }
            python3() {
                case "$2" in
                    check-tag) echo checked ;;
                    check-assets) echo verified; return "$status" ;;
                    *) [[ "$1" == -B ]] || exit 82 ;;
                esac
            }
            sleep() { :; }
        """
        for latest, allowed, created in [("", True, True), ("v2026.12.30.01", True, True),
                                         ("v2026.12.30.02", True, False), ("v2026.12.30.03", False, False)]:
            result = subprocess.run(["bash", "-eu", "-c", f"latest={latest}\n" + stubs + publish],
                                    cwd=self.root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0 if allowed else 1, result.stderr)
            self.assertIn("checked", result.stdout)
            self.assertEqual("created" in result.stdout, created)
        for status in (0, 1):
            result = subprocess.run(["bash", "-eu", "-c", f"status={status}\n" + stubs + verify],
                                    cwd=self.root, capture_output=True, text=True)
            self.assertEqual(result.returncode, status, result.stderr)
            self.assertEqual(result.stdout.count("verified"), 1 if not status else 3)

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
                    verified = [Path(c.args[3]).name for c in run.call_args_list if c.args[1] == "attestation"]
                    self.assertEqual(verified, [*release.release_files(), "SHA256SUMS"])
                else:
                    with self.assertRaisesRegex(SystemExit, "Release title"):
                        release.verify(tag)
                    run.assert_not_called()

    def test_publication_notes_match_installer_and_history(self):
        previous, sha = "v2020.01.01.01", "a" * 40
        body = release.publication_notes(previous, sha)
        self.assertTrue(body.startswith("## Crimson Core " + self.version + "\n"))
        self.assertIn(build.channel_url("main"), body)
        self.assertIn(build.channel_url("main", "crimson-core-login"), body)
        self.assertIn("### Changes\n\n" + build.release_notes(build.ROOT)[1], body)
        self.assertIn(build.sha256((build.ROOT / build.NAME).read_bytes()), body)
        self.assertIn(f"/compare/{previous}...{sha}", body)
        for invalid in ("", "v" + self.version, "main", "v9999.12.31.01"):
            with self.assertRaises(SystemExit):
                release.publication_notes(invalid, sha)

    def test_edited_download_or_checksum_is_rejected(self):
        for plugin in build.PLUGINS:
            name = plugin + ".plg"
            shutil.copyfile(build.ROOT / name, self.root / name)
            version = ET.parse(self.root / name).getroot().get("version")
            (self.root / build.package_name(plugin, version)).write_bytes(
                build.payload(build.ROOT, build.detect_branch(build.ROOT), plugin))
        checksums = self.root / "SHA256SUMS"

        def sign():
            checksums.write_bytes(b"".join(build.checksum((self.root / name).read_bytes(), name)
                                           for name in release.release_files()))

        sign()
        release.verify_files(self.root)
        for name in release.release_files():
            path = self.root / name
            data = path.read_bytes()
            path.write_bytes(data + b" ")
            sign()
            with self.assertRaises(SystemExit, msg=name):
                release.verify_files(self.root)
            path.write_bytes(data)
        checksums.write_bytes(b"")
        with self.assertRaises(SystemExit):
            release.verify_files(self.root)

    def test_local_release_checksum_has_exact_bytes_and_is_checked(self):
        for directory in ("scripts", "src", "companion"):
            shutil.copytree(build.ROOT / directory, self.root / directory)
        for name in ("VERSION", "CHANGELOG.md"):
            shutil.copyfile(build.ROOT / name, self.root / name)
        command = [sys.executable, "-B", "scripts/build.py", "--release"]
        subprocess.run(command, cwd=self.root, check=True, capture_output=True)
        dist = self.root / "dist"
        sums = dist / "SHA256SUMS"
        files = sorted(p.name for p in dist.iterdir() if p.name != "SHA256SUMS")
        self.assertEqual(files, sorted([*release.package.MANIFESTS,
                         *(build.package_name(p, self.version) for p in build.PLUGINS)]))
        expected = b"".join(f"{build.sha256((dist / name).read_bytes())}  {name}\n".encode("ascii")
                             for name in files)
        self.assertEqual(sums.read_bytes(), expected)
        with patch.object(build, "ROOT", dist):
            release.verify_files(dist)
        command.append("--check")
        subprocess.run(command, cwd=self.root, check=True, capture_output=True)
        for damage in (b"broken", expected.replace(b"\n", b"\r\n"), None):
            if damage is None:
                sums.unlink()
            else:
                sums.write_bytes(damage)
            result = subprocess.run(command, cwd=self.root, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"SHA256SUMS", result.stderr)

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
            self.assertEqual([Path(image.text).name for image in xml.findall("Screenshot")],
                             ["dashboard.png", "settings.png"])
            self.assertNotIn("login", path.read_text(encoding="utf8").lower())
            for image in xml.findall("Screenshot") + xml.findall("Icon"):
                base = f"{build.RAW}/{branch}/"
                self.assertTrue(image.text.startswith(base))
                self.assertTrue((build.ROOT / image.text.removeprefix(base)).is_file())
        original = path.read_text(encoding="utf-8")
        for old in ("<Beta>True", "/dev/screenshots/", "https://github.com/", "<PluginURL>", "7.2.0"):
            path.write_text(original.replace(old, old + "wrong"), encoding="utf-8")
            with self.assertRaises(ValueError, msg=old):
                build.sync_template(self.root, "dev", self.version, True)

    def test_archive_rolls_back_partial_export_and_allows_retry(self):
        path = self.root / "Archives" / f"Crimson-Core-dev-{self.version}.zip"
        sums = Path(str(path) + ".sha256")
        original = Path.open
        link = os.link

        def full_disk(file, *args, **kwargs):
            if file.name == sums.name:
                raise OSError("No space for the checksum")
            return original(file, *args, **kwargs)

        def interrupted(source, target):
            link(source, target)
            # The link may exist even if control never returns to the caller.
            raise OSError("Interrupted before ZIP publication")

        def competing_writer(source, target):
            if target == path:
                sums.unlink()
                sums.write_bytes(b"concurrent checksum")
                path.write_bytes(b"concurrent ZIP")
            link(source, target)

        with patch.object(build, "ROOT", self.root), patch.object(release.package, "guard"):
            with patch.object(Path, "open", full_disk), self.assertRaisesRegex(OSError, "No space"):
                release.archive(self.version)
            self.assertEqual(list(path.parent.iterdir()), [])
            with patch.object(os, "link", interrupted), self.assertRaisesRegex(OSError, "Interrupted"):
                release.archive(self.version)
            self.assertEqual(list(path.parent.iterdir()), [])
            with patch.object(os, "link", competing_writer), self.assertRaises(FileExistsError):
                release.archive(self.version)
            self.assertEqual(sums.read_bytes(), b"concurrent checksum")
            self.assertEqual(path.read_bytes(), b"concurrent ZIP")
            sums.unlink()
            path.unlink()
            release.archive(self.version)
            self.assertEqual(sums.read_text().split()[0], build.sha256(path.read_bytes()))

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

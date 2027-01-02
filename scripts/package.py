#!/usr/bin/env python3
"""Prepare and verify branch packages using the FolderView Plus versioning rules."""
import argparse
from datetime import datetime, timezone
import re
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.dont_write_bytecode = True
import build

ROOT = build.ROOT
MANIFESTS = tuple(plugin + ".plg" for plugin in build.PLUGINS)
INPUTS = ("src", "companion", "scripts/build.py", "scripts/distribution.py", "scripts/login-motion.js", "scripts/installer",
          "VERSION", "CHANGELOG.md", *MANIFESTS)
VERSION = r"[0-9]{4}\.[0-9]{2}\.[0-9]{2}(?:\.[0-9]{2})?"
# This label was already published when the builder still used UTC.
RETIRED_VERSION = "2026.12.25.01"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, encoding="utf8").strip()


def eastern_date(instant):
    try:
        eastern = ZoneInfo("America/New_York")
    except ZoneInfoNotFoundError:
        if sys.platform != "win32":
            raise
        # Windows ships its own time zone database, even without Python tzdata.
        command = (
            f"$t = [DateTimeOffset]::FromUnixTimeSeconds({int(instant.timestamp())}); "
            "[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId($t, 'Eastern Standard Time')"
            ".ToString('yyyy.MM.dd', [Globalization.CultureInfo]::InvariantCulture)"
        )
        return subprocess.check_output(["powershell.exe", "-NoProfile", "-NonInteractive",
                                        "-Command", command], text=True).strip()
    return instant.astimezone(eastern).strftime("%Y.%m.%d")


def next_version(today, versions):
    # Plugin Manager compares strings. A third revision digit would sort below .99.
    highest = max(versions, default="")
    if highest[:10] > today:
        raise ValueError(f"Eastern date {today} precedes published version {highest}")
    revision = int(highest[11:] or 0) + 1 if highest.startswith(today) else 1
    if f"{today}.{revision:02d}" == RETIRED_VERSION:
        revision += 1
    if revision > 99:
        raise ValueError("Daily revision limit reached. Use the next Eastern date.")
    return f"{today}.{revision:02d}"


def known_versions():
    yield build.release_notes(ROOT)[0]
    refs = git("for-each-ref", "--format=%(refname)", "refs/heads/dev", "refs/heads/main",
               "refs/remotes/origin/dev", "refs/remotes/origin/main", "refs/tags/v*",
               "refs/tags/dev-*", "refs/tags/packages-*")
    for ref in refs.splitlines():
        if ref.startswith("refs/tags/"):
            match = re.fullmatch(r"refs/tags/(?:v|dev-|packages-)(" + VERSION + ")", ref)
            if match:
                yield match[1]
        elif git("ls-tree", "--name-only", ref, "--", build.NAME):
            yield ET.fromstring(git("show", f"{ref}:{build.NAME}")).attrib["version"]


def prepare(branch, notes):
    if not notes or any(not n.strip() or "\n" in n or "\r" in n for n in notes):
        raise ValueError("Give one --note per change")
    today = eastern_date(datetime.now(timezone.utc))
    version = next_version(today, known_versions())
    log = ROOT / "CHANGELOG.md"
    intro, marker, history = log.read_text(encoding="utf8").partition("## ")
    if not marker:
        raise ValueError("Missing changelog history")
    entry = "\n".join("- " + n.strip() for n in notes)
    log.write_bytes(f"{intro}## {version}\n\n{entry}\n\n## {history}".encode("utf8"))
    (ROOT / "VERSION").write_bytes(f"{version}\n".encode("ascii"))
    subprocess.run([sys.executable, "scripts/build.py", "--branch", branch], cwd=ROOT, check=True)
    print(f"Prepared {branch} {version}")


def is_date_correction(branch, base, previous, current):
    # Permit only the original dev installer with its two date labels corrected.
    return (branch == "dev" and base == "bbe1aaed386fe1fd03d6ab7c7e25e338282bdc6d"
            and previous.replace(RETIRED_VERSION.encode(), b"2026.12.24.03") == current)


def guard(branch, base):
    version = build.release_notes(ROOT)[0]
    for plugin in build.PLUGINS:
        build.check(ROOT, (ROOT / (plugin + ".plg")).read_bytes(), branch, plugin)
    data = (ROOT / build.NAME).read_bytes()
    build.sync_template(ROOT, branch, version, True)
    if version == RETIRED_VERSION:
        raise ValueError("This version was already published. Prepare the next revision.")
    if not re.fullmatch(VERSION, version) or len(version) != 13 or version.endswith(".00"):
        raise ValueError("New packages require YYYY.MM.DD.01 through YYYY.MM.DD.99")
    if base and base != "0" * 40:
        if not re.fullmatch("[0-9a-f]{40}", base):
            raise ValueError("Expected the previous commit SHA")
        if git("diff", "--name-only", base, "--", *INPUTS) and git("ls-tree", "--name-only", base, "--", build.NAME):
            previous = subprocess.check_output(["git", "show", f"{base}:{build.NAME}"], cwd=ROOT)
            old = ET.fromstring(previous).attrib["version"]
            if version <= old and not is_date_correction(branch, base, previous, data):
                raise ValueError(f"Package inputs changed. Version {version} must exceed {old}")
    print(f"Verified {branch} {version} ({build.sha256(data)})")


def verify_url(url, digest, limit):
    """Download anonymously, using the same public address that Unraid receives."""
    for attempt in range(12):
        try:
            with urlopen(url, timeout=15) as response:
                data = response.read(limit + 1)
                if len(data) <= limit and build.sha256(data) == digest:
                    print(f"Verified {url}")
                    return
        except URLError as error:
            print(error, file=sys.stderr)
        if attempt < 11:
            time.sleep(5)
    raise SystemExit(f"Published file still differs at {url}")


def verify_packages(branch):
    version = build.release_notes(ROOT)[0]
    for plugin in build.PLUGINS:
        xml = ET.parse(ROOT / (plugin + ".plg"))
        url = build.package_url(plugin, version, branch)
        if xml.findtext("FILE/URL") != url:
            raise ValueError("Unexpected package URL")
        verify_url(url, xml.findtext("FILE/SHA256"), 64 * 1024 * 1024)


def verify_remote(branch):
    guard(branch, None)
    for plugin in build.PLUGINS:
        data = (ROOT / (plugin + ".plg")).read_bytes()
        verify_url(build.channel_url(branch, plugin), build.sha256(data), len(data))
    verify_packages(branch)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "guard", "verify-remote"])
    parser.add_argument("--branch", choices=build.CHANNELS, required=True)
    parser.add_argument("--note", action="append")
    parser.add_argument("--base", help="previous branch tip for the version bump check")
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.branch, args.note)
    elif args.action == "guard":
        guard(args.branch, args.base)
    else:
        verify_remote(args.branch)

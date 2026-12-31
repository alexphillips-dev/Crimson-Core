#!/usr/bin/env python3
"""Build Crimson Core entirely from local source using the Python standard library."""
import argparse
import base64
from datetime import datetime
import hashlib
from io import BytesIO
import json
import lzma
from pathlib import Path
import re
import subprocess
import tarfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
NAME = "crimson-core.plg"
RAW = "https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core"
CHANNELS = {"dev": "Crimson Core - Dev", "main": "Crimson Core"}
CA = "ca/crimson-core.xml"
SCREENSHOTS = ("dashboard", "settings", "login")
ADDED_SCENES = ("storm","neon","singularity","ghost","divide","iron","grid","forest","station","stream")
ADDED_FONTS = ("inter","ibm-plex-sans","ibm-plex-mono","fira-code","rajdhani","orbitron","source-sans-3","exo-2")
LANGUAGES = ("es", "zh-CN")
CATALOGS = ("panel", "editor", "timing", "ports", "panels", "apps")
REQUIRED = ("lib/runtime-files.json", "lib/Locale.php", "locale.js", "light.js", "sidebar.css", "sidebar.js",
            *(f"lang/{locale}/{group}.json" for locale in LANGUAGES for group in CATALOGS),
            *(f"assets/fonts/{face}-ext.woff2" for face in ("oxanium", "space-grotesk", "jetbrains-mono", "inter")),
            *(f"assets/fonts/{face}-{suffix}.woff2" for face in ("jetbrains-mono", "inter") for suffix in ("italic", "ext-italic")),
            "festivals.js", "holiday-preview.js", "holiday-preview.css", "holiday-manager.js", "holiday-manager.css", "calendar-license.txt", "lib/CalendarIndex.php", *(f"calendars/{key}.json" for key in
                 "us international ca au gb ie de fr nl be ch at es pt it pl se no dk fi mx nz jp kr cn tw sg in ph br ar za".split()), "lib/Calendar.php", "lib/Profiles.php", "lib/Integrations.php", "lib/Health.php", "lib/Uploads.php",
            "lib/Temperatures.php", "temperatures.js", "temperatures.css", "lib/Ports.php", "ports.js", "ports.css", "panels.js", "panels.css", "disclosures.js", "list.js", "timing.js", "compare.js", "apps.js", "apps-preview.css", "appearance-base.js", "lib/AssetVersions.php",
            "stripes.css", "views-editors.css", "views-tools.css", "dashboard.js", "views-dashboard.css", "views-lists.css", "views-devices.css", "views-plugins.css",
            "integration-dashboard.css", "integration-tables.css", "integration-compose.css",
            "integration-utilities.css", "integration-updates.css",
            "lib/Companions.php", "integration-storage.css", "integration-monitor.css", "integration-companions.css",
            "picture.php", "review.js", "gallery.js", "profiles.js", "health.js", "artwork.css", "extras.css", "assets/fonts/Additional-OFL.txt",
            *(f"assets/fonts/{font}.woff2" for font in ADDED_FONTS),
            *(f"assets/{art}-wide.svg" for art in ADDED_SCENES),
            *(f"assets/login-{art}.svg" for art in ADDED_SCENES),
            *(f"assets/texture-{texture}.svg" for texture in ("circuit","terrain","hex","rain")),
            "assets/login-holidays/canada.svg", "assets/login-holidays/australia.svg",
            "CrimsonCore.page", "CrimsonCoreHook.page", "LICENSE.txt", "crimson-core.png", "README.md",
            "lib/Login.php", "lib/LoginRecovery.php", "login-sync.php", "login.css", "login-preview.js", "login-palettes.json", "login-holidays.json",
            *(f"assets/login-{art}.svg" for art in ("tower","relay","orbit","reactor","horizon","dial")),
            *(f"assets/login-holidays/{day}.svg" for day in (
                "newyear", "king", "valentine", "presidents", "patrick", "easter", "mothers", "memorial",
                "fathers", "juneteenth", "joint", "fourth", "labor", "october", "halloween", "veterans",
                "thanksgiving", "eve", "christmas", "countdown",
                "anzac", "bastille", "bonfire", "carnival", "diwali", "festive", "harvest", "heritage",
                "kingsday", "lanterns", "lights", "lunar", "matariki", "midautumn", "midsummer",
                "muertos", "remember", "spring", "winter",
                "earthday", "arborday", "holi", "mardigras", "dragonboat", "tanabata", "chuseok", "oktoberfest",
                "onam", "boxing", "epiphany", "peaceday", "seollal", "goldenweek", "saints", "family")),
            "lib/Conflicts.php", "lib/Panel.php", "lib/Theme.php", "lib/Recovery.php", "save.php", "tokens.css", "theme.css",
            "views.css", "apps.css", "assets/grain.svg", "assets/navigation.svg", "assets/badges.svg", "integration.js", "integration.css", "settings.css", "settings.js", "appearance.js", "scenes.js",
            "assets/dial.svg", "assets/signal-tower.svg", "assets/wordmark.svg", "assets/icon.svg",
            "assets/relay.svg", "assets/reactor.svg", "assets/orbit.svg", "assets/horizon.svg",
            "assets/dial-wide.svg", "assets/relay-wide.svg",
            "assets/reactor-wide.svg", "assets/orbit-wide.svg", "assets/horizon-wide.svg",
            "assets/fonts/oxanium.woff2", "assets/fonts/space-grotesk.woff2",
            "assets/fonts/jetbrains-mono.woff2", "assets/fonts/OFL.txt")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def runtime_inventory(src):
    """Verify runtime code and artwork during health and snapshot checks.

    AssetVersions contains the inventory digest. The inventory cannot hash
    itself, and Plugin Manager personalizes the README after installation.
    """
    def digest(name):
        # Regional calendars have their own digest list accepting LF and CRLF.
        if name in ("lib/AssetVersions.php", "lib/runtime-files.json") or name.startswith("calendars/"):
            return None
        if name.endswith((".php", ".js", ".css", ".page", ".svg", ".json")):
            return sha256((src / name).read_bytes())
        return None

    return {name: digest(name) for name in sorted(REQUIRED)}


def checksum(data):
    # Keep local Windows exports byte-identical to the Linux release workflow.
    return f"{sha256(data)}  {NAME}\n".encode("ascii")


def channel_url(branch):
    if branch not in CHANNELS:
        raise ValueError("Expected dev or main")
    return f"{RAW}/{branch}/{NAME}"


def detect_branch(root):
    if (root / ".git").exists():
        branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=root, text=True).strip()
        if branch in CHANNELS:
            return branch
    # A detached checkout or source ZIP carries its own update channel.
    url = ET.parse(root / NAME).getroot().get("pluginURL")
    for branch in CHANNELS:
        if url == channel_url(branch):
            return branch
    raise ValueError("Cannot determine channel. Specify --branch dev or --branch main.")


def sync_template(root, branch, version, check_only):
    path = root / CA
    original = path.read_text(encoding="utf8")
    text = original
    expected = {"PluginURL": channel_url(branch), "Icon": f"{RAW}/{branch}/src/crimson-core.png",
                "Beta": "False" if branch == "main" else "True",
                "Date": version[:10].replace(".", "-")}
    for tag, value in expected.items():
        text, count = re.subn(f"<{tag}>[^<]*</{tag}>", f"<{tag}>{value}</{tag}>", text)
        if count != 1:
            raise ValueError(f"Expected one {tag} in {CA}")
    images = [f"{RAW}/{branch}/screenshots/{name}.png" for name in SCREENSHOTS]
    for name, url in zip(SCREENSHOTS, images):
        pattern = rf"<Screenshot>[^<]+/screenshots/{name}\.png</Screenshot>"
        text = re.sub(pattern, f"<Screenshot>{url}</Screenshot>", text)
    xml = ET.fromstring(text)
    project = "https://github.com/alexphillips-dev/Crimson-Core"
    expected.update(Plugin="True", PluginAuthor="alexphillips-dev", Project=project,
                    Support=project + "/issues", MinVer="7.2.0", Name="Crimson Core",
                    Category="Tools:System", CA="AddOn")
    if xml.tag != "Containers" or [el.text for el in xml.findall("Screenshot")] != images:
        raise ValueError(f"Invalid template or screenshots in {CA}")
    for tag, value in expected.items():
        if len(xml.findall(tag)) != 1 or xml.findtext(tag) != value:
            raise ValueError(f"Invalid {tag} in {CA}")
    for tag in ("Overview", "Description", "ExtraSearchTerms"):
        if not xml.findtext(tag, "").strip():
            raise ValueError(f"Missing {tag} in {CA}")
    if text != original:
        if check_only:
            raise ValueError(f"Stale {CA} for {branch}")
        path.write_bytes(text.encode("utf8"))


def source_tar(root, branch="dev"):
    """Package exactly the runtime manifest, including from a ZIP without Git."""
    src = root / "src"
    if src.is_symlink() or not src.is_dir():
        raise ValueError("Expected a real src directory")
    files = set(REQUIRED)
    directories = {parent.as_posix() for name in files for parent in Path(name).parents}
    for filename in REQUIRED:
        if (src / filename).is_symlink() or not (src / filename).is_file() or not (src / filename).stat().st_size:
            raise ValueError("Missing required file: src/" + filename)
    output = BytesIO()
    with tarfile.open(fileobj=output, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for path in sorted(src.rglob("*"), key=lambda p: p.relative_to(src).as_posix()):
            if path.is_symlink() or not re.fullmatch(r"[A-Za-z0-9_][-A-Za-z0-9_.]*", path.name):
                raise ValueError(f"Invalid source path: {path}")
            info = tarfile.TarInfo(path.relative_to(src).as_posix())
            if info.name in directories and path.is_dir():
                info.type = tarfile.DIRTYPE
                info.mode = 0o755
                archive.addfile(info)
            elif info.name in files and path.is_file():
                content = path.read_bytes()
                if info.name == "lib/runtime-files.json" and json.loads(content) != runtime_inventory(src):
                    raise ValueError("Stale runtime file list. Regenerate with python3 scripts/scenes.py")
                info.mode = 0o644
                info.size = len(content)
                archive.addfile(info, BytesIO(content))
            else:
                raise ValueError(f"Unexpected path outside the runtime manifest: {path}")
        content = release_info(root, branch)
        info = tarfile.TarInfo("release.json")
        info.size = len(content)
        archive.addfile(info, BytesIO(content))
    return output.getvalue()


def release_notes(root):
    version = (root / "VERSION").read_text(encoding="utf8").strip()
    if not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}(?:\.\d{2})?", version):
        raise ValueError("Expected VERSION in YYYY.MM.DD or YYYY.MM.DD.NN format")
    datetime.strptime(version[:10], "%Y.%m.%d")
    entries = re.split(r"^## +", (root / "CHANGELOG.md").read_text(encoding="utf8"), flags=re.M)
    if len(entries) < 2 or entries[1].splitlines()[0].strip() != version:
        raise ValueError("The first CHANGELOG.md entry must be '## " + version + "'")
    notes = entries[1].partition("\n")[2].strip()
    if not notes:
        raise ValueError("Missing change notes")
    return version, notes


def release_info(root, branch):
    """Keep only the build identity used by Settings and diagnostics."""
    version, _ = release_notes(root)
    return json.dumps(dict(version=version, channel=branch)).encode()


def manifest(root, payload, branch):
    version, notes = release_notes(root)
    templates = root / "scripts" / "installer"
    common = (templates / "common.sh").read_text(encoding="utf8")
    common += (templates / "queue.sh").read_text(encoding="utf8")
    files = sorted((*REQUIRED, "release.json"))
    common = common.replace("@RUNTIME_FILES@", "\n".join("    " + path for path in files))
    url = channel_url(branch)
    common = common.replace("@PLUGIN_URL@", url).replace("@VERSION@", version)
    install = common + (templates / "install.sh").read_text(encoding="utf8")
    remove = common + (templates / "remove.sh").read_text(encoding="utf8")
    encoded = base64.encodebytes(payload).decode("ascii").strip()
    install = install.replace("@PAYLOAD@", encoded).replace("@SHA256@", sha256(payload))
    install = install.replace("@TITLE@", CHANNELS[branch])
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by scripts/build.py. Edit src/ and scripts/installer/ instead. -->
<PLUGIN name="crimson-core" author="alexphillips-dev" version="{version}" min="7.2.0"
        launch="Settings/CrimsonCore" icon="crimson-core.png" pluginURL="{url}">
<CHANGES>
### {version} · {CHANNELS[branch]}
{escape(notes)}
</CHANGES>
<FILE Run="/bin/bash" Method="install"><INLINE><![CDATA[{install}]]></INLINE></FILE>
<FILE Run="/bin/bash" Method="remove"><INLINE><![CDATA[{remove}]]></INLINE></FILE>
</PLUGIN>
'''.encode("utf8")
    ET.fromstring(xml)
    return xml


def check(root, current, branch):
    """Verify exact scripts, metadata and uncompressed archive across liblzma versions."""
    match = re.search(rb"<<'CRIMSON_CORE_PAYLOAD'\n([\w+/=\n]+)\nCRIMSON_CORE_PAYLOAD\n", current)
    if not match:
        raise ValueError("Missing embedded package")
    payload = base64.b64decode(match[1].replace(b"\n", b""), validate=True)
    if manifest(root, payload, branch) != current or lzma.decompress(payload) != source_tar(root, branch):
        raise ValueError("Installer is stale. Regenerate with python3 scripts/build.py")


def build(root, branch):
    payload = lzma.compress(source_tar(root, branch), format=lzma.FORMAT_XZ, preset=6)
    return manifest(root, payload, branch)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    channel = parser.add_mutually_exclusive_group()
    channel.add_argument("--branch", choices=CHANNELS, help="target channel for the root installer and CA template")
    channel.add_argument("--release", action="store_true", help="build a main installer and checksum in dist/")
    parser.add_argument("--check", action="store_true", help="verify an existing installer without writing")
    args = parser.parse_args()
    branch = "main" if args.release else args.branch or detect_branch(ROOT)
    target_dir = ROOT / "dist" if args.release else ROOT
    target = target_dir / NAME
    if args.check:
        content = target.read_bytes()
        check(ROOT, content, branch)
        if args.release:
            if (target_dir / "SHA256SUMS").read_bytes() != checksum(content):
                raise ValueError("Incorrect SHA256SUMS")
        else:
            sync_template(ROOT, branch, release_notes(ROOT)[0], True)
        print(f"Installer matches {branch} source:", target)
        return
    content = build(ROOT, branch)
    check(ROOT, content, branch)
    if not args.release:
        sync_template(ROOT, branch, release_notes(ROOT)[0], False)
    target_dir.mkdir(exist_ok=True)
    target.write_bytes(content)
    digest = checksum(content)
    if args.release:
        (target_dir / "SHA256SUMS").write_bytes(digest)
    print(f"Built {target} ({len(content):,} bytes)")
    print(digest.decode("ascii"), end="")


if __name__ == "__main__":
    main()

"""Assemble independently deployable runtimes from shared, audited sources."""
import hashlib
import json
from pathlib import Path
import re

CORE = "crimson-core"
LOGIN = "crimson-core-login"
PLUGINS = (CORE, LOGIN)
COMPANION = ("native.js", "lib/Companion.php", "panel.php", "save.php",
             "README.md", "migrate.php")
SHARED = {"lib/" + name + ".php" for name in (
    "Theme", "Recovery", "Conflicts", "Locale", "Profiles", "Integrations", "Calendar",
    "CalendarIndex", "AssetVersions", "Health", "Uploads", "Companions")}
SHARED.update(("gallery.js", "holiday-preview.js", "picture.php", "lib/runtime-files.json", "calendar-license.txt", "LICENSE.txt",
               "lang/es/panel.json", "lang/zh-CN/panel.json"))
LOGIN_ONLY = {"lib/LoginEditor.php", "login-preview.js", "lib/Login.php", "lib/LoginRecovery.php", "login-sync.php", "login.css",
              "login-palettes.json", "login-holidays.json"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def component(name):
    if name.startswith("assets/login-") or name in LOGIN_ONLY:
        return LOGIN
    if name.startswith("calendars/") or name in SHARED:
        return "shared"
    return CORE


def runtime_names(required, plugin):
    if plugin not in PLUGINS:
        raise ValueError("Unknown plugin")
    names = {n for n in required if component(n) in ("shared", plugin)}
    if plugin == LOGIN:
        names.update(COMPANION)
        names.update(("crimson-core-login.png", "login-motion.js"))
    return sorted(names)


def select_core(data):
    """The source tree also serves the combined, server-free offline demo."""
    start, end = b"/* CC_COMBINED_ONLY */", b"/* CC_END_COMBINED */"
    body, count = re.subn(re.escape(start) + b".*?" + re.escape(end), b"", data, flags=re.S)
    if count != data.count(start) or count != data.count(end):
        raise ValueError("Unbalanced combined-only markers")
    return body


def companion_source(name, data):
    # Both settings libraries can be loaded in one request. The editor is
    # the sole bridge and deliberately calls the host's shared form helpers.
    if name.endswith(".php") and name != "lib/LoginEditor.php":
        if data.count(b"namespace CrimsonCore;") != 1:
            raise ValueError(f"Expected a single shared namespace in {name}")
        data = data.replace(b"namespace CrimsonCore;", b"namespace CrimsonCoreLogin;")
    if name in ("lib/Recovery.php", "lib/LoginRecovery.php", "login-sync.php"):
        data = data.replace(b"/plugins/crimson-core", b"/plugins/crimson-core-login")
        data = data.replace(b"crimson-core:login:", b"crimson-core-login:login:")
    if name == "lib/Recovery.php":
        data = data.replace(b"const LOGIN_COMPANION = false;", b"const LOGIN_COMPANION = true;")
    if name == "lib/Login.php":
        data = data.replace(b"post-hooks/crimson-core-login'", b"post-hooks/crimson-core-login-sync'")
    return data


def validate_tree(src, names):
    if src.is_symlink() or not src.is_dir():
        raise ValueError(f"Expected a real {src.name} directory")
    paths = set(names)
    dirs = {parent.as_posix() for name in paths for parent in Path(name).parents}
    for path in src.rglob("*"):
        name = path.relative_to(src).as_posix()
        if path.is_symlink() or not re.fullmatch(r"[A-Za-z0-9_][-A-Za-z0-9_.]*", path.name):
            raise ValueError(f"Invalid source path: {path}")
        if path.is_dir() and name in dirs:
            continue
        if path.is_file() and name in paths and path.stat().st_size:
            paths.remove(name)
        else:
            raise ValueError(f"Unexpected path outside the runtime manifest: {path}")
    if paths:
        raise ValueError(f"Missing required file: {src.name}/{sorted(paths)[0]}")


def assemble(root, required, plugin):
    src = root / "src"
    if plugin == LOGIN:
        validate_tree(root / "companion", COMPANION)
    files = {}
    for name in runtime_names(required, plugin):
        if name in ("lib/AssetVersions.php", "lib/runtime-files.json"):
            continue
        if plugin == LOGIN and name in COMPANION:
            content = companion_source(name, (root / "companion" / name).read_bytes())
        elif name == "login-motion.js":
            content = (root / "scripts" / name).read_bytes()
        elif name == "crimson-core-login.png":
            content = (src / "crimson-core.png").read_bytes()
        else:
            content = (src / name).read_bytes()
            if name.endswith((".php", ".page", ".js", ".css")):
                content = select_core(content) if plugin == CORE else companion_source(name, content)
        files[name] = content
    # Inventory and cache keys must describe the installed bytes, including
    # edition-specific PHP, JS and CSS, never a union of both distributions.
    index = {name: digest(body) for name, body in files.items()}
    index.update({"README.md": None, "lib/runtime-files.json": None, "lib/AssetVersions.php": None})
    inventory = (json.dumps(index, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if len(inventory) > 65536:
        raise ValueError("Inventory exceeds the bounded runtime reader")
    files["lib/runtime-files.json"] = inventory
    lines = ["<?php", "namespace CrimsonCore;", f"const RUNTIME_FILES_HASH = '{digest(inventory)}';",
             "const ASSET_VERSIONS = ["]
    for name, body in files.items():
        if name.endswith((".css", ".js")):
            lines.append(f"    '{name}' => '{digest(body)[:16]}',")
    if plugin == LOGIN:
        lines[1] = "namespace CrimsonCoreLogin;"
    files["lib/AssetVersions.php"] = ("\n".join(lines + [
        "];", "const ASSETVERSIONS_READY = true;", ""])).encode()
    return files

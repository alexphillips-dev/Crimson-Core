#!/usr/bin/env python3
"""Explicit, independently guarded steps for a stable PR, release and Dev back-sync."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

sys.dont_write_bytecode = True
import build
import package
from package import git

REPO = "alexphillips-dev/Crimson-Core"
ORIGINS = {f"https://github.com/{REPO}.git", f"git@github.com:{REPO}.git"}
GENERATED = ("VERSION", "CHANGELOG.md", build.NAME, build.CA)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def run(*args):
    subprocess.run(args, check=True)


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True).strip()


def clean():
    require(not git("status", "--porcelain"), "Commit or set aside local changes first.")


def check_origin():
    """Require one configured destination in each direction, including pushurl overrides."""
    for flags in ([], ["--push"]):
        urls = subprocess.check_output(["git", "remote", "get-url", *flags, "--all", "origin"],
                                       cwd=build.ROOT, encoding="utf8").splitlines()
        require(len(urls) == 1 and urls[0] in ORIGINS,
                "Unexpected origin. Check the fetch and push URLs.")


def refresh():
    clean()
    check_origin()
    run("git", "fetch", "origin", "--tags", "main", "dev")
    for branch in ("main", "dev"):
        remote = git("ls-remote", "--exit-code", "origin", "refs/heads/" + branch).split()[0]
        require(git("rev-parse", "origin/" + branch) == remote, "Stale remote tracking branch")


def on_branch(name):
    require(git("branch", "--show-current") == name, "Switch to " + name)
    require(git("rev-parse", "HEAD") == git("rev-parse", "origin/" + name),
            "Synchronize " + name + " with origin first.")


def passed(branch, sha):
    require(branch == "main", "Hosted push checks are for Main only.")
    data = json.loads(gh("api", f"repos/{REPO}/actions/runs?event=push&head_sha={sha}"))
    matching = [r for r in data["workflow_runs"] if r["path"] == ".github/workflows/ci.yml"
                and r["head_branch"] == branch and r["head_sha"] == sha]
    require(matching and matching[0]["conclusion"] == "success", "Wait for successful CI on " + branch)


def validate(branch, base):
    package.guard(branch, git("rev-parse", base))
    run("git", "diff", "--check", base)
    for path in ("tests/packaging.py", "tests/channels.py", "tests/release_checks.py",
                 ".github/scripts/test_issues.py", "scripts/check.py"):
        run(sys.executable, "-B", path)


def prepare(branch, notes):
    base = "origin/" + branch
    package.prepare(branch, notes)
    validate(branch, base)
    run("git", "add", "--", *GENERATED)
    require(set(git("diff", "--cached", "--name-only").splitlines()) <= set(GENERATED),
            "Unexpected staged files")
    run("git", "diff", "--cached", "--check")
    run("git", "diff", "--quiet")
    version = build.release_notes(build.ROOT)[0]
    run("git", "commit", "-m", f"Prepare {build.CHANNELS[branch]} {version}")
    clean()


def candidate(name):
    require(git("branch", "--show-current") == name, "Expected the prepared release branch")
    require(git("rev-parse", "HEAD^") == git("rev-parse", "origin/dev"),
            "Dev advanced. Prepare a fresh candidate.")
    run("git", "merge-base", "--is-ancestor", "origin/main", "HEAD")
    require(set(git("diff", "--name-only", "HEAD^", "HEAD").splitlines()) <= set(GENERATED),
            "Only release metadata and packages may differ from reviewed Dev.")
    package.guard("main", git("rev-parse", "origin/main"))
    require(build.release_notes(build.ROOT)[0] > git("show", "origin/dev:VERSION"),
            "Stable version must exceed Dev.")


def check_tag(tag, sha):
    require(tag == "v" + build.release_notes(build.ROOT)[0], "Tag does not match VERSION")
    require(sha == git("rev-parse", "HEAD") ==
            git("ls-remote", "--exit-code", "origin", "refs/heads/main").split()[0],
            "Only the current Main commit can be released.")
    package.guard("main", None)


def verify_files(directory):
    data = (directory / build.NAME).read_bytes()
    require(data == (build.ROOT / build.NAME).read_bytes(), "Published installer differs from the commit.")
    expected = f"{build.sha256(data)}  {build.NAME}\n".encode()
    require((directory / "SHA256SUMS").read_bytes() == expected, "Incorrect SHA256SUMS")


def publication_notes(previous, sha):
    """Use the reviewed plugin changes for GitHub, with the exact published installer digest."""
    version, changes = build.release_notes(build.ROOT)
    require(re.fullmatch("v" + package.VERSION, previous) and previous < "v" + version,
            "Expected the previous stable version tag")
    require(re.fullmatch("[a-f0-9]{40}", sha), "Expected the full source commit")
    digest = build.sha256((build.ROOT / build.NAME).read_bytes())
    return f"""## Crimson Core {version}

**Install URL**  `{build.channel_url('main')}`

### Changes

{changes}

[Settings guide](https://github.com/{REPO}/wiki/Appearance) · [Screenshots and offline preview](https://github.com/{REPO}/wiki/Gallery) · [Updates and rollback](https://github.com/{REPO}/wiki/Updates-and-Removal)

### Release provenance

- **Source commit**  `{sha}`
- **Installer SHA-256**  `{digest}`
- **Previous stable reference**  `{previous}`
- [Full source comparison](https://github.com/{REPO}/compare/{previous}...{sha})"""


def verify(tag):
    sha = git("rev-parse", "HEAD")
    check_tag(tag, sha)
    require(gh("api", f"repos/{REPO}/commits/{tag}", "--jq", ".sha") == sha, "Remote tag mismatch")
    latest = json.loads(gh("api", f"repos/{REPO}/releases/latest"))
    require(latest["tag_name"] == tag, "Expected the latest stable release.")
    require(latest["name"] == tag.removeprefix("v"), "Release title must be the version alone.")
    with TemporaryDirectory() as temp:
        run("gh", "release", "download", tag, "-R", REPO, "-D", temp,
            "-p", build.NAME, "-p", "SHA256SUMS")
        verify_files(Path(temp))
        for name in (build.NAME, "SHA256SUMS"):
            run("gh", "attestation", "verify", str(Path(temp) / name), "-R", REPO,
                "--signer-workflow", f"{REPO}/.github/workflows/ci.yml",
                "--source-ref", f"refs/tags/{tag}", "--source-digest", sha)
    package.verify_remote("main")


def archive(version):
    package.guard("dev", None)
    folder = build.ROOT / "Archives"
    require(not folder.is_symlink(), "Archives must be a local directory.")
    folder.mkdir(exist_ok=True)
    name = f"Crimson-Core-dev-{version}.zip"
    path = folder / name
    sidecar = folder / (name + ".sha256")
    require(not path.exists() and not sidecar.exists(), "An export already exists for this version.")
    sha = git("rev-parse", "HEAD")
    files = set(git("ls-tree", "-r", "--name-only", sha).splitlines())
    forbidden = r"(^|/)(Archives|node_modules|\.git|\.venv|\.env[^/]*|__pycache__|dist|CODEX_HANDOFF.md)(/|$)|\.(key|pfx|pem|zip|pyc|log|tmp)$"
    require(not any(re.search(forbidden, f, re.I) for f in files), "Review unexpected tracked export files")
    prefix = "Crimson-Core/"
    with TemporaryDirectory(dir=folder) as tmp:
        staged = Path(tmp) / name
        run("git", "archive", "--format=zip", "--prefix=" + prefix, "--output=" + str(staged), sha)
        with zipfile.ZipFile(staged) as z:
            require(z.testzip() is None and {prefix + f for f in files} ==
                    {f.filename for f in z.infolist() if not f.is_dir()}, "Incomplete archive")
        digest = build.sha256(staged.read_bytes())
        checksum = Path(tmp) / sidecar.name
        expected = f"{digest}  {name}\n".encode("ascii")
        with checksum.open("xb") as output:
            output.write(expected)
        require(checksum.read_bytes() == expected, "Export checksum mismatch")
        # Both files are complete before either final name appears. Linking
        # within the same directory tree is atomic and cannot replace a
        # concurrent export. Publish the ZIP last as the completion signal.
        outputs = ((checksum, sidecar), (staged, path))
        try:
            for source, target in outputs:
                os.link(source, target)
            require(build.sha256(path.read_bytes()) == digest and sidecar.read_bytes() == expected,
                    "Export checksum mismatch")
        except BaseException:
            for source, target in reversed(outputs):
                if target.exists() and not target.is_symlink() and target.samefile(source):
                    target.unlink()
            raise
    print(path, digest)


def main():
    os.chdir(build.ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "propose", "promote", "tag", "verify",
                                          "sync", "archive", "check-tag", "check-assets", "check-origin", "notes"))
    parser.add_argument("--previous")
    parser.add_argument("--require-ci", action="store_true")
    parser.add_argument("--note", action="append")
    args = parser.parse_args()
    if args.action == "check-origin":
        check_origin()
        return
    if args.action in ("check-tag", "check-assets"):
        check_tag(os.environ["GITHUB_REF_NAME"], os.environ["GITHUB_SHA"])
        if args.require_ci:
            passed("main", os.environ["GITHUB_SHA"])
        if args.action == "check-assets":
            verify(os.environ["GITHUB_REF_NAME"])
        return
    if args.action == "notes":
        require(args.previous, "Supply --previous with the previous stable tag")
        print(publication_notes(args.previous, git("rev-parse", "HEAD")))
        return
    refresh()
    version = build.release_notes(build.ROOT)[0]
    tag = "v" + version
    branch = "release/" + tag
    sha = git("rev-parse", "HEAD")
    if args.action in ("prepare", "archive"):
        on_branch("dev")
        package.verify_remote("dev")
        if args.action == "archive":
            return archive(version)
        require(args.note, "Give at least one --note for the release")
        run("git", "merge-base", "--is-ancestor", "origin/main", "HEAD")
        run("git", "switch", "-c", "release/candidate-" + sha[:12])
        prepare("main", args.note)
        run("git", "branch", "-m", "release/v" + build.release_notes(build.ROOT)[0])
    elif args.action in ("propose", "promote"):
        candidate(branch)
        if args.action == "propose":
            run("git", "push", "-u", "origin", branch)
            run("gh", "pr", "create", "-R", REPO, "--base", "main", "--head", branch,
                "--title", "Release Crimson Core " + version, "--body", build.release_notes(build.ROOT)[1])
        else:
            pr = json.loads(gh("pr", "view", branch, "-R", REPO, "--json", "number,headRefOid,baseRefName,state,isCrossRepository"))
            require(pr["headRefOid"] == sha and pr["baseRefName"] == "main" and
                    not pr["isCrossRepository"] and pr["state"] == "OPEN", "Unexpected release PR")
            run("gh", "pr", "checks", str(pr["number"]), "-R", REPO, "--required")
            run("gh", "pr", "merge", str(pr["number"]), "-R", REPO, "--merge", "--match-head-commit", sha)
            run("git", "fetch", "origin", "main")
            run("git", "merge-base", "--is-ancestor", sha, "origin/main")
            run("git", "diff", "--exit-code", sha, "origin/main")
    else:
        on_branch("main")
        passed("main", sha)
        if args.action == "tag":
            check_tag(tag, sha)
            require(not git("tag", "--list", tag), "Release tag already exists")
            package.verify_remote("main")
            run("git", "tag", "-a", tag, "-m", "Crimson Core " + version, sha)
            run("git", "push", "origin", "refs/tags/" + tag)
            return
        verify(tag)
        if args.action == "sync":
            run("git", "merge-base", "--is-ancestor", "origin/dev", sha)
            require(git("rev-parse", "dev") == git("rev-parse", "origin/dev"), "Local Dev diverged")
            run("git", "switch", "-c", "sync/" + tag)
            prepare("dev", args.note or ["Resume development after " + version + "."])
            require(git("rev-parse", "origin/main") == git("ls-remote", "origin", "refs/heads/main").split()[0],
                    "Main advanced while validating")
            check_origin()
            run("git", "push", "--no-verify", "origin", "HEAD:refs/heads/dev")
            run("git", "switch", "dev")
            run("git", "merge", "--ff-only", "sync/" + tag)
            refresh()
            on_branch("dev")
            package.verify_remote("dev")


if __name__ == "__main__":
    main()

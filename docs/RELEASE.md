# Build and release Crimson Core

## Development on dev

Work from the root of [Crimson Core on dev](https://github.com/alexphillips-dev/Crimson-Core/tree/dev). Pushing a new installer makes it available to Plugin Manager immediately. Branch pushes run validation without creating a GitHub Release or submitting a Community Applications listing.

From the project root on Linux, use Python 3.10+ with the standard library, Bash, GNU coreutils, `flock`, GNU tar and xz. For full UI checks, use PHP CLI 8.1+, Node.js 22+ and Playwright with Chromium. CI uses Ubuntu 24.04, Node.js 22 and Python Playwright 1.62.0.

```sh
python3 -m venv /tmp/crimson-core-tests
. /tmp/crimson-core-tests/bin/activate
python3 -m pip install playwright==1.62.0 PyYAML==6.0.3
python3 -B .github/scripts/test_issues.py
PLAYWRIGHT_SKIP_BROWSER_GC=1 python3 -m playwright install --with-deps --only-shell chromium
node scripts/login-holidays.cjs
python3 scripts/scenes.py
python3 scripts/preview.py
python3 scripts/build.py
python3 scripts/build.py --check
python3 tests/packaging.py
python3 tests/channels.py
python3 scripts/check.py
```

The installer accepts only the runtime paths in `REQUIRED` in `scripts/build.py`. Declare new runtime files there and keep local dependencies and scratch files outside `src/`. The builder rejects unexpected paths even when Git ignores them or the source comes from a ZIP.

## Prepare and push dev

The workflow follows [FolderView Plus](https://github.com/alexphillips-dev/FolderView-Plus/blob/dev/scripts/dev_finalize.sh). The branch determines the raw GitHub `pluginURL` and CA template URLs. The filename, plugin identity and preferences stay the same across channels. Each update is a complete snapshot with an embedded SHA-256 check.

Start with a synchronized dev checkout. Stage only the intended source changes. To review the generated package before committing, fetch both branches and tags, then prepare the next revision. Use one `--note` per user-facing change.

```sh
git fetch origin --tags dev main
python3 scripts/package.py prepare --branch dev --note "Describe the change here."
git add VERSION CHANGELOG.md crimson-core.plg ca/crimson-core.xml
python3 scripts/package.py guard --branch dev --base "$(git rev-parse origin/dev)"
python3 tests/packaging.py
python3 tests/channels.py
python3 scripts/check.py
git diff --cached --check
bash scripts/dev_finalize.sh --message "Describe the change here." --push
```

The finalizer accepts a staged, tested package. It can also prepare the package itself when given `--note` with staged package inputs. Omit `--push` to create a local commit only. Documentation-only changes outside the installer keep the existing version. Use `PYTHON` to select the Python executable.

The version date rolls over at midnight in New York (EST in winter, EDT in summer), regardless of the build machine's time zone. The builder picks the next `YYYY.MM.DD.NN` across the working version, local and fetched dev/main manifests and matching tags. Revisions normally start at `.01` and stop at `.99` because Plugin Manager compares strings.

The dev installer published as `2026.12.25.01` before Eastern midnight was relabeled `2026.12.24.03`. The guard allows only that exact date correction against the original commit with an unchanged payload. December 25 starts at `.02` so installations that received the earlier label can update normally. All other package changes require a higher version.

Running `scripts/build.py` alone rebuilds the current version. For a detached checkout or source ZIP the builder reads the existing channel, or accepts an explicit `--branch dev` or `--branch main`.

After a push, the finalizer compares the fetched dev commit with HEAD and verifies the raw URL byte for byte. If GitHub still serves a cached build, wait for the branch URL to refresh and rerun `python3 scripts/package.py verify-remote --branch dev`.

After changing `src/assets/icon.svg`, run `python3 tests/browser.py --icon-only` before rebuilding the installer. Regenerate the portable HTML with `python3 scripts/preview.py` after editing the preview, styles, artwork or settings panel. To refresh the sample screenshots run `python3 tests/browser.py --screenshots`. Verify the images before committing them.

The installer contains a checksummed, base64-encoded tar.xz payload in an inline Bash script. Both channels work without a second package download. The packaging tests execute installer and removal scripts against temporary directories, including a simulated failure during directory replacement. After calendar or palette edits, regenerate the login scenes and catalogs with the first two build commands. Rebuild the offline preview after any login artwork or CSS edit.

## Export a development ZIP

After validation, commit and push `dev`. Check that the worktree is clean and that the local commit matches the remote. From the repository root, run the following in Bash. The ZIP and its checksum go in the project's Git-ignored `Archives/` folder. Exporting from `HEAD` keeps older archives and local reports out of each ZIP.

```sh
(
  set -eu
  cd "$(git rev-parse --show-toplevel)"
  test "$(git branch --show-current)" = dev
  test -z "$(git status --porcelain)"
  test "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/dev | cut -f1)"
  name="Crimson-Core-dev-$(cat VERSION).zip"
  mkdir -p Archives
  test ! -e "Archives/$name" && test ! -e "Archives/$name.sha256" || {
    echo "This version already has an export. Keeping the existing files." >&2
    exit 1
  }
  git archive --format=zip --prefix=Crimson-Core/ --output="Archives/$name" HEAD
  cd Archives
  sha256sum "$name" > "$name.sha256"
  sha256sum --check "$name.sha256"
)
```

## Before tagging

1. Review the changes and run the checks above. Complete a real Unraid smoke test, including activation, menus, warning states, bypass, disable, upgrade, reboot and removal. Record the Unraid build, base theme and browser you actually tested.
2. For an authorized main promotion, start from the reviewed source and fetch both branches and tags. Run `python3 scripts/package.py prepare --branch main --note "Summarize the stable release."`. This creates a higher version with a main update URL and main CA links. Review and commit the generated files with the promotion.
3. Check the candidate with `python3 scripts/package.py guard --branch main --base "$(git rev-parse origin/main)"` and run the full suite before pushing main. Once pushed, verify with `python3 scripts/package.py verify-remote --branch main`. When syncing back to dev, prepare a newer dev package before publishing.
4. To inspect the release locally, run these commands. Keep `dist/` out of Git.

   ```sh
   python3 scripts/build.py --release
   python3 scripts/build.py --release --check
   (cd dist && sha256sum --check SHA256SUMS)
   ```

## Publish only when ready

The stable channel targets the public repository `alexphillips-dev/Crimson-Core`. A fork must update the owner, repository and channel references before publishing its own builds. Restrict creation of `v*` tags to trusted maintainers, since a stable installer runs as root on users' servers.

After review and merge, check out the exact commit you intend to release. Ensure the working tree is clean and the correct remote is configured. These commands **publish** when the tag workflow succeeds.

```sh
tag="v$(cat VERSION)"
git tag -a "$tag" -m "Crimson Core ${tag#v}"
git push origin "refs/tags/$tag"
```

The [workflow](../.github/workflows/ci.yml) validates the tagged tree, checks that the tag matches `VERSION` and verifies the main channel. Only the release job gets write access to repository contents. It uses GitHub CLI to publish the exact checked-in main `crimson-core.plg` and `SHA256SUMS` together.

Download both assets from the published release into a clean directory and run `sha256sum --check SHA256SUMS`. Confirm the stable installer checks the raw main branch for future updates, then test Plugin Manager on a disposable Unraid system.

If a published build needs correction, issue a newer version with the fix or revert. Avoid moving an existing tag or replacing an installer in place. An individual server can use the [local rollback instructions](INSTALL.md#update-and-roll-back).

## Community Applications

Only submit the template from a validated **main** checkout. The dev template deliberately follows dev for testing.

The [prepared XML](../ca/crimson-core.xml) follows the same layout as the [existing ImpactGuard entry](https://github.com/alexphillips-dev/unraid-ca-templates/blob/main/impactguard.xml). It is a draft for a later public release. The dev push does not submit it.

1. Confirm the release URL returns the release installer and that the public main branch serves the icon. Verify that GitHub Issues is available or replace the support URL. Keep the beta flag until live validation warrants changing it.
2. Check the date, minimum version and description. Add the XML beside the other plugins in [unraid-ca-templates](https://github.com/alexphillips-dev/unraid-ca-templates) through a separate review. Preserve that repository's existing profile and unrelated templates.
3. Follow the current [builder guide](https://ca.unraid.net/submit/help/builders) and [XML reference](https://ca.unraid.net/submit/help/repository-xml). Validate and scan the templates repository, then request approval for the plugin from the submission dashboard.
4. After approval, confirm that its Apps entry installs the correct version and that support and icon links work.

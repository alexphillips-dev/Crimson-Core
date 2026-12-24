# Build and release Crimson Core

## Development on dev

Work from the root of [Crimson Core on dev](https://github.com/alexphillips-dev/Crimson-Core/tree/dev). Track the hidden `.github` directory, `.gitattributes`, the root installer, the portable preview and all three screenshots. A branch push runs validation only. No server, public release or Community Applications listing is created by a branch push.

From the project root on Linux, use Python 3.10+ with the standard library, Bash, GNU coreutils, `flock`, GNU tar and xz. For full UI checks, use PHP CLI 8.1+, Node.js 22+ and Playwright with Chromium. CI uses Ubuntu 24.04, Node.js 22 and Python Playwright 1.62.0.

```sh
python3 -m venv /tmp/crimson-core-tests
. /tmp/crimson-core-tests/bin/activate
python3 -m pip install playwright==1.62.0
PLAYWRIGHT_SKIP_BROWSER_GC=1 python3 -m playwright install --with-deps --only-shell chromium
python3 scripts/preview.py
python3 scripts/build.py
python3 scripts/build.py --check
python3 tests/packaging.py
python3 scripts/check.py
```

Regenerate and commit `crimson-core.plg` with any change to `src/`, installer templates, version or release notes. Avoid hand-editing the generated XML. The package builder normalizes file order, timestamps, permissions and ownership. The freshness check compares all instructions and the exact uncompressed tar stream so differences in local xz encoders do not cause false failures.

After changing `src/assets/icon.svg`, run `python3 tests/browser.py --icon-only` before rebuilding the installer. Regenerate the portable HTML with `python3 scripts/preview.py` after editing the preview, styles, artwork or settings panel. To refresh the sample screenshots run `python3 tests/browser.py --screenshots`. Verify the images before committing them.

The offline installer contains a checksummed, base64-encoded tar.xz payload in an inline Bash script. The release build uses the same source and adds the stable update URL. Both work without a second package download. The packaging tests execute installer and removal scripts against temporary directories, including a simulated failure during directory replacement.

## Export a development ZIP

After validation, commit and push `dev`. Check that the worktree is clean and that the local commit matches the remote. From the repository root, run the following in Bash. The ZIP and its checksum go in the parent directory.

```sh
(
  set -eu
  test "$(git branch --show-current)" = dev
  test -z "$(git status --porcelain)"
  test "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/dev | cut -f1)"
  name="Crimson-Core-dev-$(cat VERSION).zip"
  git archive --format=zip --prefix=Crimson-Core/ --output="../$name" HEAD
  cd ..
  sha256sum "$name" > "$name.sha256"
  sha256sum --check "$name.sha256"
)
```

## Before tagging

1. Review the changes and run the checks above. Complete a real Unraid smoke test, including activation, menus, warning states, bypass, disable, upgrade, reboot and removal. Record the Unraid build, base theme and browser you actually tested.
2. Set `VERSION` to a newer zero-padded date such as `2026.12.24`. For same-day follow-ups, add a two-digit revision such as `2026.12.24.01`. Set the date in `ca/crimson-core.xml` to the same day in YYYY-MM-DD format. Unraid compares plugin versions as strings.
3. Use `## 2026.12.24` with the matching version for the first heading at level two in `CHANGELOG.md`. Its body appears in Plugin Manager. Rebuild, rerun validation and commit the changes.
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

The [workflow](../.github/workflows/ci.yml) validates the tagged tree, checks that the tag matches `VERSION`, builds the release and verifies its checksum. Only the release job gets write access to repository contents. It uses GitHub CLI to publish `crimson-core.plg` and `SHA256SUMS` together. Branch builds, pull requests and manual validation runs never publish.

Download both assets from the published release into a clean directory and run `sha256sum --check SHA256SUMS`. Confirm the [stable asset URL](https://github.com/alexphillips-dev/Crimson-Core/releases/latest/download/crimson-core.plg) resolves to the same installer, then test Plugin Manager on a disposable Unraid system. The ZIP or source snapshot of a release still contains the offline installer. Use the attached release asset for online update checks.

If a published build needs correction, issue a newer version with the fix or revert. Avoid moving an existing tag or replacing an installer in place. An individual server can use the [local rollback instructions](INSTALL.md#update-and-roll-back).

The update path follows [GitHub's latest release asset convention](https://docs.github.com/en/repositories/releasing-projects-on-github/linking-to-releases). See also [GitHub CLI release creation](https://cli.github.com/manual/gh_release_create).

## Community Applications

The [prepared XML](../ca/crimson-core.xml) follows the same layout as the [existing ImpactGuard entry](https://github.com/alexphillips-dev/unraid-ca-templates/blob/main/impactguard.xml). It is a draft for a later public release. The dev push does not submit it.

1. Confirm the release URL returns the release installer and that the public main branch serves the icon. Verify that GitHub Issues is available or replace the support URL. Keep the beta flag until live validation warrants changing it.
2. Check the date, minimum version and description. Add the XML beside the other plugins in [unraid-ca-templates](https://github.com/alexphillips-dev/unraid-ca-templates) through a separate review. Preserve that repository's existing profile and unrelated templates.
3. Follow the current [builder guide](https://ca.unraid.net/submit/help/builders) and [XML reference](https://ca.unraid.net/submit/help/repository-xml). Validate and scan the templates repository, then request approval for the plugin from the submission dashboard.
4. After approval, confirm that its Apps entry installs the correct version and that support and icon links work.

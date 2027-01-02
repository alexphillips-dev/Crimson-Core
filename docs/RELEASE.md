# Build and release Crimson Core

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow)

## Development on dev

Work from the root of [Crimson Core on dev](https://github.com/alexphillips-dev/Crimson-Core/tree/dev). The repository builds two separately packaged plugins. Only Crimson Core has a Community Applications template. Crimson Core Login is an optional manual installation that requires Core. Install Core first, then Login through its own raw manifest in Unraid Plugin Manager.

| Component | Dev manifest | Main manifest |
| --- | --- | --- |
| WebGUI theme | [crimson-core.plg](https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/dev/crimson-core.plg) | [crimson-core.plg](https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/main/crimson-core.plg) |
| Login companion | [crimson-core-login.plg](https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/dev/crimson-core-login.plg) | `https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/main/crimson-core-login.plg` after promotion |

A branch push makes the matching installers visible to Plugin Manager. Publish their versioned runtime archives first. Dev finalization and protected Main promotion perform these steps in order. Main URLs serve the new package format only once the split reaches Main. Neither operation submits a CA listing.

From the project root on Linux, use Python 3.10+ with the standard library, Bash, GNU coreutils, `flock`, GNU tar and xz. Use PHP CLI 8.1+, Node.js 22+ and Playwright with Chromium, Firefox and WebKit. Use an authenticated GitHub CLI with release access for publication. CI uses Ubuntu 24.04, Node.js 22 and the Playwright version pinned in [requirements-dev.txt](../requirements-dev.txt).

```sh
python3 -m venv /tmp/crimson-core-tests
. /tmp/crimson-core-tests/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -B .github/scripts/test_issues.py
PLAYWRIGHT_SKIP_BROWSER_GC=1 python3 -m playwright install --with-deps --only-shell chromium firefox webkit
node scripts/login-holidays.cjs
python3 scripts/scenes.py
python3 scripts/preview.py
python3 scripts/build.py
python3 scripts/build.py --check
python3 tests/packaging.py
python3 tests/channels.py
python3 tests/release_checks.py
python3 scripts/check.py
```

Declare shared source files in `REQUIRED` in `scripts/build.py`. Assign them to the right package in `scripts/distribution.py`. Companion-specific files live in `companion/` and must appear in `COMPANION`. The builder rejects any unexpected paths in either runtime tree, including ignored files and symlinks. It computes a separate inventory and cache keys for each package.

The normal build writes both manifests in the project root. It also writes copies, two versioned `.tar.xz` files and `SHA256SUMS` under ignored `dist/`. Commit both manifests. Keep the compressed packages out of Git. Plugin Manager downloads only the selected plugin's runtime, checks its SHA-256 and caches it under `/boot/config/plugins/<plugin>/` for future boots. The installer checks that same archive again before extracting.

## Prepare and push dev

The workflow follows [FolderView Plus](https://github.com/alexphillips-dev/FolderView-Plus/blob/dev/scripts/dev_finalize.sh). The branch determines the raw GitHub `pluginURL` and CA template URLs. Each plugin retains its own identity and preferences across channels. Core and Login use the same version number for a given build but update independently.

Start with a synchronized dev checkout. Run `python3 scripts/release.py check-origin` to verify that `origin` has exactly one fetch URL and one push URL, each pointing to the Crimson Core repository. Dev finalization checks both before fetching and again before pushing. Stage only the intended source changes. To review the generated package before committing, fetch both branches and tags, then prepare the next revision. Use one `--note` per user-facing change.

```sh
git fetch origin --tags dev main
python3 scripts/package.py prepare --branch dev --note "Describe the change here."
git add VERSION CHANGELOG.md crimson-core.plg crimson-core-login.plg ca/crimson-core.xml
python3 scripts/package.py guard --branch dev --base "$(git rev-parse origin/dev)"
python3 tests/packaging.py
python3 tests/channels.py
python3 tests/release_checks.py
python3 scripts/check.py
git diff --cached --check
bash scripts/dev_finalize.sh --message "Describe the change here." --push
```

After changing the runtime inventory in `scripts/build.py`, run `python3 scripts/scenes.py` to update `src/lib/runtime-files.json` and its fingerprint. The builder rejects a stale inventory. To check a local Main release without overwriting the root manifests, run `python3 scripts/build.py --release` then `python3 scripts/build.py --release --check`. Both installers, both archives and the exact LF-terminated `SHA256SUMS` file are validated.

The finalizer accepts a staged, tested package. It can also prepare the package itself when given `--note` with staged package inputs. Omit `--push` to create a local commit only. Documentation-only changes outside the installer keep the existing version. Use `PYTHON` to select the Python executable.

The version date rolls over at midnight in New York (EST in winter, EDT in summer), regardless of the build machine's time zone. The builder picks the next `YYYY.MM.DD.NN` across the working version, local and fetched dev/main manifests and matching tags. Revisions normally start at `.01` and stop at `.99` because Plugin Manager compares strings.

The dev installer published as `2026.12.25.01` before Eastern midnight was relabeled `2026.12.24.03`. The guard allows only that exact date correction against the original commit with an unchanged payload. December 25 starts at `.02` so installations that received the earlier label can update normally. All other package changes require a higher version.

Running `scripts/build.py` alone rebuilds the current version. For a detached checkout or source ZIP the builder reads the existing channel, or accepts an explicit `--branch dev` or `--branch main`.

Dev pushes use `--no-verify` after local validation. Dev preparation and export never query hosted checks. Main and its release PR retain their separate validation requirements. For a new package, the finalizer pushes a `dev-VERSION` tag pointing at the validated commit, then creates a prerelease containing just the two runtime archives. It downloads both archives anonymously and verifies their hashes before pushing the Dev branch. The stable release remains marked latest. After pushing Dev, the finalizer compares its fetched commit with HEAD and verifies both raw installers and their packages. If GitHub still serves a cached build, wait for the branch URL to refresh and rerun `python3 scripts/package.py verify-remote --branch dev`.

After changing `src/assets/icon.svg`, run `python3 tests/browser.py --icon-only` before rebuilding the installer. Regenerate the portable HTML with `python3 scripts/preview.py` after editing the preview, styles, artwork or settings panel. To refresh the sample screenshots run `python3 tests/browser.py --screenshots`, `python3 tests/light_mode.py --screenshots` and `python3 tests/sidebar_preview.py --screenshots`. Verify the images before committing them.

If package publication fails after committing, inspect the error and leave the branch unpublished until both public archives verify. To resume with the exact same clean, reviewed Dev commit, run the following commands in order. Stop at the first failure. A reused tag must point to the same commit. Never move tags or replace public assets.

```sh
python3 scripts/release.py publish-dev
git push --no-verify -u origin HEAD:refs/heads/dev
git fetch origin dev
test "$(git rev-parse HEAD)" = "$(git rev-parse origin/dev)"
python3 scripts/package.py verify-remote --branch dev
```

The packaging tests execute installer and removal scripts against temporary directories, including a simulated failure during directory replacement. After calendar or palette edits, regenerate the login scenes and catalogs with the first two build commands. Rebuild the offline preview after any login artwork or CSS edit.

## Export a development ZIP

After verifying the Dev push, run `python3 scripts/release.py archive` from the synchronized Dev checkout. The script checks the origin, remote hash, both published installers and both runtime archives, exports only tracked files, verifies the ZIP contents against the commit and writes a SHA-256 sidecar. The ignored `Archives/` folder keeps previous exports. Existing files are never overwritten. The source ZIP includes both manifests and the sources to rebuild both archives. Generated files under `dist/` remain separate.

## Stable release workflow

After the first release, the publisher uses the reviewed Main changelog entry for the GitHub release. Start each change with a category such as **Feature**, **Fix**, **Reliability** or **Performance**. Preview the notes from the prepared Main checkout with `python3 -B scripts/release.py notes --previous v2026.12.25.05`, substituting the last stable tag. The publisher uses the merged Main commit, the SHA-256 of each installer and a link to the complete comparison. Only the version appears in the GitHub release title.

Run the [release tool](../scripts/release.py) from a clean Linux checkout with Git, the activated test environment, Node, PHP and authenticated GitHub CLI with attestation support. The tool checks the repository, local changes and remote branches. Run each command separately, after reviewing the previous step. Only run remote write steps with authorization.

| Command | Effect |
| --- | --- |
| `python3 scripts/release.py prepare --note "Describe the stable release."` | Starts on synchronized Dev and verifies the published installer. Creates a local release branch, prepares a higher Eastern revision, switches the installer and CA metadata to Main, validates the candidate and commits it locally. Repeat `--note` as needed. |
| `python3 scripts/release.py propose` | Pushes the prepared branch and opens a PR into Main. Review the exact package and [first release notes](https://github.com/alexphillips-dev/Crimson-Core/wiki/Releases#first-stable-release-highlights). |
| `python3 scripts/release.py promote` | Checks that Dev is still the parent and only release files changed. Requires a matching open PR and passing checks. Publishes the two archives under a prerelease tag named `packages-VERSION` at the reviewed PR head. Verifies their public hashes, merges the exact head and compares the Main tree with the reviewed tree. Plugin Manager can then use both Main installers. |
| `git switch main && git pull --ff-only origin main` | Synchronizes the local Main checkout. Wait for the Main push validation to pass. |
| `python3 scripts/release.py tag` | Checks both raw installers, both public packages and successful Main CI, creates the annotated version tag and pushes it. This triggers publication. |
| `python3 scripts/release.py verify` | On Main, verifies the public release, all five assets, provenance, tag commit, branch URLs and runtime downloads. |
| `python3 scripts/release.py sync` | After verification on Main, creates a local sync branch, prepares both Dev installers from Main, runs all tests, publishes the new Dev packages and pushes Dev by fast-forward. Returns to Dev and verifies all four public files. |

When rerunning the workflow for the latest published tag, the publication step skips release creation and the verification step checks the existing assets, checksums and provenance. Older tags still fail the version check.

Keep Dev unchanged between preparation and sync. If the release branch is stale, review changes and prepare a fresh candidate. If Dev advanced after promotion, reconcile the histories before retrying. The tool never forces a push. A failed local test can leave a working branch with changes to inspect. Avoid moving release tags or overwriting published versions. Fix forward with a newer version. See [local rollback](https://github.com/alexphillips-dev/Crimson-Core/wiki/Updates-and-Removal#switch-channels) for individual servers.

### Release safeguards

Both branches reject deletion and force pushes. Main requires the GitHub Actions `validate` check. Only the owner can create `v*` tags, and separate rules prohibit changing and deleting those tags. The [workflow](../.github/workflows/ci.yml) checks the tag, version, successful Main validation, current Main commit and channel before publishing. It rebuilds both archives using the exact merged source and compares the generated installers with the ones in Git. The stable release includes both installers, both archives and a single `SHA256SUMS`. The workflow signs provenance for all five files, then downloads and verifies the published copies. Keep the `packages-VERSION` prerelease available because it supplies the URLs embedded in the Main installers. A failed post-publication check requires investigation because the release may already be visible.

For an independent check, download all five files from the same stable [release](https://github.com/alexphillips-dev/Crimson-Core/releases) into an empty directory. Supply the actual tag and commit from the reviewed Main release.

```sh
sha256sum --check SHA256SUMS
for file in crimson-core.plg crimson-core-login.plg crimson-core-*.tar.xz SHA256SUMS; do
  gh attestation verify "$file" --repo alexphillips-dev/Crimson-Core \
    --signer-workflow alexphillips-dev/Crimson-Core/.github/workflows/ci.yml \
    --source-ref "refs/tags/${TAG:?set the release tag}" --source-digest "${COMMIT:?set the commit SHA}"
done
```

The [Dependabot configuration](../.github/dependabot.yml) takes effect when it reaches the default branch. Weekly Actions and Python updates target Dev for review. Test dependencies live in [requirements-dev.txt](../requirements-dev.txt). They are excluded from the runtime installer.

## Community Applications

The [CA template](../ca/crimson-core.xml) follows the installer channel. Dev carries the beta flag. Stable preparation switches the installer, icon and screenshots to Main, clears the beta flag and checks the version date, category, project, support URL and minimum Unraid version. The [CA XML guide](https://ca.unraid.net/submit/help/repository-xml) describes submission requirements.

After release verification, use the validated Main copy of the template. Confirm the Core raw installer, Core runtime package, icon, two WebGUI screenshots and support link resolve. Keep the Login companion out of the template repository. Review the XML separately in [unraid-ca-templates](https://github.com/alexphillips-dev/unraid-ca-templates), run the CA submission checks and request review separately. The release scripts never submit to CA.


## Updating documentation

The [wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki/Contributing#update-the-wiki) is the online guide. Keep offline reference material in this directory and update the corresponding wiki page when behavior changes. The wiki uses its own Git history. Check incoming links before moving or retiring a page.

```sh
git clone https://github.com/alexphillips-dev/Crimson-Core.wiki.git Archives/Wiki
python3 -B .github/scripts/wiki_links.py Archives/Wiki
```

If the checkout already exists, use `git -C Archives/Wiki pull --ff-only` instead of cloning. Check the sidebar and page anchors before publishing. CI also checks the published wiki against the repository links.

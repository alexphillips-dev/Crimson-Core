#!/usr/bin/env bash
# FolderView Plus's staged dev workflow, adapted for Crimson Core's embedded installer.
set -euo pipefail
cd "$(dirname "$0")/.."
python="${PYTHON:-python3}"
fail() { echo "$*" >&2; exit 1; }
message=
push=false
notes=()
while (($#)); do
    case "$1" in
        --message) message="${2:?Missing commit message}"; shift 2 ;;
        --note) notes+=(--note "${2:?Missing release note}"); shift 2 ;;
        --push) push=true; shift ;;
        *) fail "Usage: bash scripts/dev_finalize.sh --message TEXT [--note TEXT] [--push]" ;;
    esac
done
[[ -n "$message" && "$(git branch --show-current)" == dev ]] || fail "Use --message on dev."
git diff --cached --quiet && fail "Stage the intended changes first."
git diff --quiet || fail "Unstaged changes found."
[[ -z "$(git ls-files --others --exclude-standard)" ]] || fail "Untracked files found."
base=$(git rev-parse HEAD)
if $push; then
    case "$(git remote get-url --push origin)" in
        https://github.com/alexphillips-dev/Crimson-Core.git|git@github.com:alexphillips-dev/Crimson-Core.git) ;;
        *) fail "Unexpected push destination." ;;
    esac
    git fetch origin --tags dev main
    [[ "$base" == "$(git rev-parse origin/dev)" ]] || fail "Sync dev with origin/dev before packaging."
fi

# A prepared build can be reviewed and tested before the final commit.
if ! git diff --cached --quiet -- VERSION; then
    ((${#notes[@]} == 0)) || fail "VERSION already staged. Review the prepared change notes."
elif ! git diff --cached --quiet -- src scripts/build.py scripts/installer CHANGELOG.md crimson-core.plg; then
    ((${#notes[@]} > 0)) || fail "Give at least one --note for a package change."
    "$python" scripts/package.py prepare --branch dev "${notes[@]}"
    git add -- VERSION CHANGELOG.md crimson-core.plg ca/crimson-core.xml
elif ((${#notes[@]})); then
    fail "No package changes to publish."
fi
git diff --cached --check
git diff --quiet || fail "Generated files differ from the index."
"$python" scripts/package.py guard --branch dev --base "$base"
git commit -m "$message"
if $push; then
    git push --no-verify -u origin HEAD:refs/heads/dev
    git fetch origin dev
    [[ "$(git rev-parse HEAD)" == "$(git rev-parse origin/dev)" ]] || fail "Remote dev differs."
    "$python" scripts/package.py verify-remote --branch dev
fi

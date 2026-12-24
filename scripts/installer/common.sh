#!/bin/bash
# Executed by Unraid's plugin manager, only as part of the generated .plg.
set -euo pipefail
umask 022

fail() { echo "Crimson Core: $*" >&2; exit 1; }
plugins=/usr/local/emhttp/plugins
flash=/boot/config
runtime=/var/run
live="$plugins/crimson-core"
config="$flash/plugins/crimson-core"

exec 9>"$runtime/crimson-core.lock"
flock -n 9 || fail "Another install or removal is running."
[[ -d "$plugins" && -d "$flash/plugins" ]] || fail "Missing WebGUI or flash path."
[[ ! -L "$live" && ! -L "$config" ]] || fail "Unexpected symlink. Inspect the plugin paths."
if [[ -e "$live" ]]; then
    [[ -d "$live" && -f "$live/.crimson-core" && ! -L "$live/.crimson-core" ]] &&
        grep -qxF 'Crimson Core' "$live/.crimson-core" ||
        fail "Refusing to modify an unrecognized plugin directory."
fi

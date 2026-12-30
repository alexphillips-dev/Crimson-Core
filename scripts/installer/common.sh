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

lock="$runtime/crimson-core.lock"
[[ ! -L "$lock" && ( ! -e "$lock" || -f "$lock" ) ]] || fail "Unexpected installer lock path."
exec 9>>"$lock"
flock -n 9 || fail "Another install or removal is running."
[[ -d "$plugins" && -d "$flash/plugins" ]] || fail "Missing WebGUI or flash path."
# Login refreshes share this stable RAM lock across directory swaps. Keep the
# installer lock separate so two Plugin Manager actions still fail fast.
login_lock="$plugins/.crimson-core-login.lock"
[[ ! -L "$login_lock" && ( ! -e "$login_lock" || -f "$login_lock" ) ]] || fail "Unexpected login lock path."
exec 8>>"$login_lock"
flock -w 10 8 || fail "Login styling is busy. Retry the plugin action."
pending="$flash/plugins-nextboot/crimson-core.plg"
[[ ! -L "$flash/plugins-nextboot" && ! -L "$pending" ]] || fail "Unexpected next-boot symlink."
[[ ! -e "$pending" || -f "$pending" ]] || fail "Unexpected next-boot installer path."
[[ ! -L "$live" && ! -L "$config" ]] || fail "Unexpected symlink. Inspect the plugin paths."
if [[ -e "$live" ]]; then
    [[ -d "$live" && -f "$live/.crimson-core" && ! -L "$live/.crimson-core" ]] &&
        grep -qxF 'Crimson Core' "$live/.crimson-core" ||
        fail "Refusing to modify an unrecognized plugin directory."
fi

# update_cron only sees plugins already registered in /var/log/plugins.
# Plugin Manager creates that link after our installer returns. Install a
# one-shot hook for this transaction, never overwriting an unrelated hook.
hooks="$plugins/dynamix.plugin.manager/post-hooks"
hook="$hooks/crimson-core-login"
hook_marker='# Crimson Core login schedule'
stage_login_hook() {
    if [[ ! -L "$hooks" && -f "$hook" && ! -L "$hook" ]] && grep -qxF "$hook_marker" "$hook"; then
        mv -T -- "$hook" "$stage/previous-hook"
    fi
}
install_login_hook() {
    [[ -d "$plugins/dynamix.plugin.manager" ]] || return 0
    [[ ! -L "$hooks" ]] || fail "Unexpected plugin hook directory symlink."
    mkdir -p -- "$hooks"
    stage_login_hook
    [[ ! -e "$hook" && ! -L "$hook" ]] || fail "Unrecognized login schedule hook."
    cat > "$stage/login-hook" <<'CRIMSON_CORE_HOOK'
#!/bin/bash
# Crimson Core login schedule
[[ ${1:-} == plugin && ( ${2:-} == install || ${2:-} == update ) && ${3:-} == crimson-core.plg ]] || exit 0
rm -f -- "$0"
[[ -z ${4:-} ]] || exit 0
if ! /usr/local/sbin/update_cron; then
    echo "Crimson Core: schedule refresh failed. Retry in Theme health." >&2
    # A job file alone cannot tell the next save whether Unraid loaded it.
    # Record the failure in RAM under the same lock as the login worker.
    plugins=$(cd -- "$(dirname -- "$0")/../.." && pwd) || exit 0
    lock="$plugins/.crimson-core-login.lock"
    [[ -f "$lock" && ! -L "$lock" ]] || exit 0
    exec 8>>"$lock"
    flock -w 10 8 || exit 0
    helper="$plugins/crimson-core/lib/LoginRecovery.php"
    [[ -f "$helper" && ! -L "$helper" ]] || exit 0
    php -r 'require $argv[1]; \CrimsonCore\recordLoginStatus(["state" => "failed-schedule"]);' "$helper"
fi
CRIMSON_CORE_HOOK
    chmod 755 "$stage/login-hook"
    ln -T -- "$stage/login-hook" "$hook" || fail "Could not prepare the login schedule."
}

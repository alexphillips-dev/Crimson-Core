identity='Crimson Core Login'
hook="$hooks/crimson-core-login-sync"
hook_marker='# Crimson Core Login schedule'

prepare_configuration() {
    # At boot the companion may be discovered before Core. Check both RAM
    # and the old manifest on flash so two workers cannot race each other.
    local previous="$flash/plugins/crimson-core.plg"
    if [[ -e "$plugins/crimson-core/login-sync.php" || -L "$previous" ]] ||
        { [[ -f "$previous" ]] && grep -q '^CRIMSON_CORE_PAYLOAD$' "$previous"; }; then
        fail "Upgrade or remove the combined Crimson Core plugin before installing Crimson Core Login."
    fi
    [[ ! -L "$config/settings.json" ]] || fail "Unexpected settings symlink."
    if [[ ! -e "$config/settings.json" ]]; then
        php "$stage/new/migrate.php" "$flash/plugins/crimson-core" "$config" ||
            fail "Could not initialize login preferences. Check the flash device and retry."
    fi
}

# Plugin Manager registers us after the installer exits. Refresh cron with
# a one-shot post-hook once registration has succeeded.
prepare_hook() {
    [[ -d "$plugins/dynamix.plugin.manager" ]] || return 0
    [[ ! -L "$hooks" ]] || fail "Unexpected plugin hook directory symlink."
    mkdir -p -- "$hooks"
    stage_login_hook
    [[ ! -e "$hook" && ! -L "$hook" ]] || fail "Unrecognized login schedule hook."
    cat > "$stage/login-hook" <<'CRIMSON_CORE_HOOK'
#!/bin/bash
# Crimson Core Login schedule
[[ ${1:-} == plugin && ( ${2:-} == install || ${2:-} == update ) && ${3:-} == @ID@.plg ]] || exit 0
rm -f -- "$0"
[[ -z ${4:-} ]] || exit 0
if ! /usr/local/sbin/update_cron; then
    echo "Crimson Core Login: schedule refresh failed. Retry in Login settings." >&2
    # A job file alone cannot tell the next save whether Unraid loaded it.
    # Record the failure in RAM under the same lock as the login worker.
    plugins=$(cd -- "$(dirname -- "$0")/../.." && pwd) || exit 0
    lock="$plugins/.crimson-core-login.lock"
    [[ -f "$lock" && ! -L "$lock" ]] || exit 0
    exec 8>>"$lock"
    flock -w 10 8 || exit 0
    helper="$plugins/@ID@/lib/LoginRecovery.php"
    [[ -f "$helper" && ! -L "$helper" ]] || exit 0
    php -r 'require $argv[1]; \CrimsonCore\recordLoginStatus(["state" => "failed-schedule"]);' "$helper"
fi
CRIMSON_CORE_HOOK
    chmod 755 "$stage/login-hook"
    ln -T -- "$stage/login-hook" "$hook" || fail "Could not prepare the login schedule."
}

finish_upgrade() { :; }
installed() {
    php "$live/login-sync.php" "$config" install ||
        echo "Login styling is unavailable. Review your login screen settings."
    echo "Crimson Core Login installed. Open Settings > User Utilities > Crimson Core Login."
}

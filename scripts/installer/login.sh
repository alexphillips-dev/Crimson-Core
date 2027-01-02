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

# Plugin Manager registers us after the installer exits. Keep this listener
# for Core arriving later in the boot order, updates and removal.
prepare_hook() {
    [[ -d "$plugins/dynamix.plugin.manager" ]] || return 0
    [[ ! -L "$hooks" ]] || fail "Unexpected plugin hook directory symlink."
    mkdir -p -- "$hooks"
    stage_login_hook
    [[ ! -e "$hook" && ! -L "$hook" ]] || fail "Unrecognized login schedule hook."
    cat > "$stage/login-hook" <<'CRIMSON_CORE_HOOK'
#!/bin/bash
# Crimson Core Login schedule
[[ ${1:-} == plugin && -z ${4:-} ]] || exit 0
plugins=$(cd -- "$(dirname -- "$0")/../.." && pwd) || exit 0
live="$plugins/@ID@"
CRIMSON_CORE_HOOK
    # Reuse this installer's cleanup, even if Login's worker or modules are
    # later missing. The Core uninstall cannot depend on a second plugin.
    printf 'config=%q\n' "$config" >> "$stage/login-hook"
    declare -f fail retire_owned_login >> "$stage/login-hook"
    cat >> "$stage/login-hook" <<'CRIMSON_CORE_HOOK'
if [[ "$2:$3" == remove:crimson-core.plg ]]; then
    set -eu
    lock="$plugins/.crimson-core-login.lock"
    [[ -f "$lock" && ! -L "$lock" ]] || fail "Unexpected login lock path."
    exec 8>>"$lock"
    flock -w 10 8 || fail "Login styling is busy."
    # A delayed Plugin Manager event may follow a fresh Core installation.
    [[ ! -e "$plugins/crimson-core/.crimson-core" ]] || exit 0
    style="$plugins/dynamix/styles/default-cases.css"
    scheduler=/usr/local/sbin/update_cron
    stage=$(mktemp -d "$plugins/.@ID@.XXXXXXXX")
    trap 'rm -rf -- "$stage"' EXIT
    # Core removal is already committed. Restore the native stylesheet even
    # when a mixed/foreign schedule cannot be retired. Check each separately.
    job="$stage/no-job" retire_owned_login
    [[ ! -L "$config" && ! -L "$live" ]] || fail "Unexpected plugin symlink."
    if [[ -f "$live/.@ID@" && ! -L "$live/.@ID@" ]] && grep -qxF 'Crimson Core Login' "$live/.@ID@"; then
        printf '%s' '{"state":"paused"}' > "$stage/status"
        mv -T -- "$stage/status" "$live/.login-status"
    fi
    job="$config/login.cron" style="$stage/no-style" retire_owned_login
    exit 0
fi
[[ -d "$live" && ! -L "$live" && -f "$live/.@ID@" && ! -L "$live/.@ID@" ]] || exit 0
case "$2:$3" in
    install:crimson-core.plg|update:crimson-core.plg)
        [[ -f "$live/login-sync.php" && ! -L "$live/login-sync.php" ]] || exit 0
        php "$live/login-sync.php" "$config" || echo "Crimson Core Login: could not refresh login styling." >&2
        exit 0 ;;
    install:@ID@.plg|update:@ID@.plg)
        [[ -f "$plugins/crimson-core/.crimson-core" ]] || exit 0 ;;
    *) exit 0 ;;
esac
if ! /usr/local/sbin/update_cron; then
    echo "Crimson Core Login: schedule refresh failed. Retry in Login settings." >&2
    # A job file alone cannot tell the next save whether Unraid loaded it.
    # Record the failure in RAM under the same lock as the login worker.
    lock="$plugins/.crimson-core-login.lock"
    [[ -f "$lock" && ! -L "$lock" ]] || exit 0
    exec 8>>"$lock"
    flock -w 10 8 || exit 0
    helper="$plugins/@ID@/lib/LoginRecovery.php"
    [[ -f "$helper" && ! -L "$helper" ]] || exit 0
    php -r 'require $argv[1]; \CrimsonCoreLogin\recordLoginStatus(["state" => "failed-schedule"]);' "$helper"
fi
CRIMSON_CORE_HOOK
    chmod 755 "$stage/login-hook"
    ln -T -- "$stage/login-hook" "$hook" || fail "Could not prepare the login schedule."
}

finish_upgrade() { :; }
installed() {
    php "$live/login-sync.php" "$config" install ||
        echo "Login styling is unavailable. Review your login screen settings."
    if [[ -f "$plugins/crimson-core/.crimson-core" ]]; then
        echo "Open Settings > User Utilities > Crimson Core (Theme) > Login screen."
    else
        echo "Crimson Core Login is inactive until Crimson Core is installed."
    fi
}

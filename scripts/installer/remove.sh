# Reject unknown installers before changing login styling or the live runtime.
# The EXIT trap restores a claimed entry if cleanup or runtime removal fails.
inspect_queue
if [[ "$queue" != none ]]; then
    mkdir -p -- "$config"
    claim_queue
fi
finish_queue
stage_login_hook
stage_runtime

# Only two historical entry points predate LoginRecovery.php (ad817c2,
# 8d94230). A damaged current install must never run an arbitrary fallback.
legacy_login_sync() {
    local sync="$old/login-sync.php" digest
    [[ ! -e "$old/lib/LoginRecovery.php" && ! -L "$old/lib/LoginRecovery.php" &&
       -f "$sync" && ! -L "$sync" ]] || return 1
    digest=$(sha256sum < "$sync") || return 1
    case "$digest" in
        1c1dd149b58aa10dd4621421c40540e6e2c2f14068740cdae13e6ec2add02673*|\
        510e82172a181ceb15ab96fe21b91e276f4182086846d10ade647111a779cfa3*) return 0 ;;
        *) return 1 ;;
    esac
}

cleanup_error="Incomplete login cleanup. Repair the installation and retry."
[[ ! -L "$old/lib" ]] || fail "Unexpected plugin library symlink."
if [[ -f "$old/lib/LoginRecovery.php" && -s "$old/lib/LoginRecovery.php" && ! -L "$old/lib/LoginRecovery.php" ]]; then
    php -r 'require $argv[1]; \CrimsonCore\recoverLogin($argv[2], true, true);' \
        "$old/lib/LoginRecovery.php" "$config" || fail "Could not remove login styling. Repair the installation and retry."
elif legacy_login_sync; then
    php "$old/login-sync.php" "$config" remove || fail "Could not remove login styling. Repair the installation and retry."
else
    cleanup_error="Missing login cleanup helper. Reinstall Crimson Core and retry removal."
fi
# PHP can exit successfully even when a broken helper performed no cleanup.
# Check both effects under the installer lock before discarding the runtime.
login_rule_absent() {
    [[ ! -L "$1" ]] || return 1
    [[ -e "$1" ]] || return 0
    [[ -f "$1" ]] || return 1
    grep -Eq -- "$2" "$1" && return 1
    [[ $? == 1 ]]  # An unreadable file is not evidence of cleanup.
}
login_rule_absent "$plugins/dynamix/styles/default-cases.css" '/\* crimson-core:login:(start|end) \*/' || fail "$cleanup_error"
login_rule_absent "$config/login.cron" '^[[:space:]]*\* \* \* \* \* /usr/bin/php [^[:space:]]+/crimson-core/login-sync\.php[[:space:]]*$' ||
    fail "$cleanup_error"
commit_transaction
echo "Crimson Core removed. Refresh open tabs. Preferences retained on flash."

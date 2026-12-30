# Reject unknown installers before changing login styling or the live runtime.
# The EXIT trap restores a claimed entry if cleanup or runtime removal fails.
inspect_queue
if [[ "$queue" != none ]]; then
    mkdir -p -- "$config"
    claim_queue
fi
if [[ -s "$live/lib/LoginRecovery.php" && ! -L "$live/lib/LoginRecovery.php" ]]; then
    php -r 'require $argv[1]; \CrimsonCore\recoverLogin($argv[2], true, true);' \
        "$live/lib/LoginRecovery.php" "$config" || fail "Could not remove login styling. Repair the installation and retry."
elif [[ -s "$live/login-sync.php" && ! -L "$live/login-sync.php" && ! -L "$live/lib/LoginRecovery.php" ]]; then
    # Older installations used the renderer for removal.
    php "$live/login-sync.php" "$config" remove || fail "Could not remove login styling. Repair the installation and retry."
elif [[ -f "$config/login.cron" ]] || grep -qF '/* crimson-core:login:start */' "$plugins/dynamix/styles/default-cases.css" 2>/dev/null; then
    fail "Missing login cleanup helper. Reinstall Crimson Core and retry removal."
fi
remove_login_hook
rm -rf -- "$live"
finish_queue
echo "Crimson Core removed. Refresh open tabs. Preferences retained on flash."

if [[ -f "$live/login-sync.php" ]]; then
    php "$live/login-sync.php" "$config" remove || fail "Could not remove login styling. Repair the installation and retry."
elif [[ -f "$config/login.cron" ]] || grep -qF '/* crimson-core:login:start */' "$plugins/dynamix/styles/default-cases.css" 2>/dev/null; then
    fail "Missing login cleanup helper. Reinstall Crimson Core and retry removal."
fi
remove_login_hook
rm -rf -- "$live"
# Preserve a pending update when login cleanup or runtime removal fails.
rm -f -- "$pending"
echo "Crimson Core removed. Refresh open tabs. Preferences retained on flash."

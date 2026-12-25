# Cancel a pending next-boot update, if present. User settings remain on flash.
pending="$flash/plugins-nextboot"
[[ ! -L "$pending" ]] || fail "Unexpected next-boot symlink."
if [[ -d "$pending" ]]; then
    rm -f -- "$pending/crimson-core.plg"
fi
if [[ -f "$live/login-sync.php" ]]; then
    php "$live/login-sync.php" "$config" remove || fail "Could not remove login styling. Repair the installation and retry."
elif [[ -f "$config/login.cron" ]] || grep -qF '/* crimson-core:login:start */' "$plugins/dynamix/styles/default-cases.css" 2>/dev/null; then
    fail "Missing login cleanup helper. Reinstall Crimson Core and retry removal."
fi
rm -rf -- "$live"
echo "Crimson Core removed. Refresh open tabs. Preferences retained on flash."

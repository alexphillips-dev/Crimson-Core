base64 --decode > "$stage/payload.tar.xz" <<'CRIMSON_CORE_PAYLOAD'
@PAYLOAD@
CRIMSON_CORE_PAYLOAD
printf '%s  %s\n' '@SHA256@' "$stage/payload.tar.xz" | sha256sum --check --status - ||
    fail "Damaged payload. Check the installer checksum and copy it again."
mkdir "$stage/new"
tar --touch -xJf "$stage/payload.tar.xz" -C "$stage/new" --no-same-owner
for file in "${runtime_files[@]}"; do
    [[ -f "$stage/new/$file" && ! -L "$stage/new/$file" && -s "$stage/new/$file" ]] ||
        fail "Missing WebGUI assets: $file"
done
# Check the extracted browser code before changing the live install or queue.
php -r '
    require $argv[1];
    exit(\CrimsonCore\loadHealth() && !\CrimsonCore\inventoryIssues() ? 0 : 1);
' "$stage/new/lib/Theme.php" || fail "Damaged runtime files. Copy the installer again."
# Plugin Manager reads the installed README for the Plugins row.
printf '#### @TITLE@\n\n' > "$stage/description"
cat "$stage/new/README.md" >> "$stage/description"
mv -T -- "$stage/description" "$stage/new/README.md"
printf '%s\n' 'Crimson Core' > "$stage/new/.crimson-core"
inspect_queue
# Older versions created this directory even when the user never enabled the theme.
if [[ ! -e "$config" && ! -e "$live" ]]; then
    # Publish only complete preferences. A failed write must not leave a
    # directory that a retry mistakes for an older installation.
    prefs_stage=$(mktemp -d "$flash/plugins/.crimson-core.XXXXXXXX")
    php -r '
        require $argv[1];
        exit(\CrimsonCore\storeConfig(\CrimsonCore\DEFAULTS, $argv[2]) ? 0 : 1);
    ' "$stage/new/lib/Theme.php" "$prefs_stage/new" || fail "Could not save first-install preferences."
    # mv -n can report success after skipping an existing destination.
    [[ -s "$prefs_stage/new/settings.json" ]] &&
        mv -nT -- "$prefs_stage/new" "$config" && [[ ! -e "$prefs_stage/new" ]] ||
        fail "Could not publish first-install preferences. Check the flash device and retry."
else
    mkdir -p -- "$config"
fi
if [[ "$queue" == cancel || "$queue" == quarantine ]]; then
    claim_queue
fi
install_login_hook
ln -T -- "$stage/new/.crimson-core" "$stage/promoted"
stage_runtime
mv -T -- "$stage/new" "$live"
finish_queue
commit_transaction
php "$live/login-sync.php" "$config" install || echo "Login styling is unavailable. Review your login screen settings."
echo "Crimson Core installed. Open Settings > User Utilities > Crimson Core (Theme)."

# Stage on the same filesystem. Dot directories stay out of WebGUI page discovery.
stage=$(mktemp -d "$plugins/.crimson-core.XXXXXXXX")
prefs_stage=
cleanup() {
    if [[ -n "$prefs_stage" ]]; then
        rm -rf -- "$prefs_stage"
    fi
    if [[ -d "$stage/old" && ! -e "$live" ]]; then
        mv -T -- "$stage/old" "$live" || fail "Restore the previous plugin from $stage/old."
    fi
    rm -rf -- "$stage"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

base64 --decode > "$stage/payload.tar.xz" <<'CRIMSON_CORE_PAYLOAD'
@PAYLOAD@
CRIMSON_CORE_PAYLOAD
printf '%s  %s\n' '@SHA256@' "$stage/payload.tar.xz" | sha256sum --check --status - ||
    fail "Damaged payload. Check the installer checksum and copy it again."
mkdir "$stage/new"
tar --touch -xJf "$stage/payload.tar.xz" -C "$stage/new" --no-same-owner
[[ -s "$stage/new/CrimsonCore.page" && -s "$stage/new/CrimsonCoreHook.page" &&
   -s "$stage/new/appearance.js" && -s "$stage/new/scenes.js" &&
   -s "$stage/new/crimson-core.png" && -s "$stage/new/README.md" ]] ||
    fail "Missing WebGUI assets."
# Plugin Manager reads the installed README for the Plugins row.
printf '#### @TITLE@\n\n' > "$stage/description"
cat "$stage/new/README.md" >> "$stage/description"
mv -T -- "$stage/description" "$stage/new/README.md"
printf '%s\n' 'Crimson Core' > "$stage/new/.crimson-core"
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
if [[ -d "$live" ]]; then
    mv -T -- "$live" "$stage/old"
fi
mv -T -- "$stage/new" "$live"
php "$live/login-sync.php" "$config" || echo "Login styling is unavailable. Review your login screen settings."
echo "Crimson Core installed. Open Settings > User Utilities > Crimson Core (Theme)."

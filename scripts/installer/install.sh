# Stage on the same filesystem. Dot directories stay out of WebGUI page discovery.
stage=$(mktemp -d "$plugins/.crimson-core.XXXXXXXX")
prefs_stage=
cleanup() {
    if [[ $? != 0 && "$stage/login-hook" -ef "$hook" ]]; then
        remove_login_hook
    fi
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
   -s "$stage/new/appearance-base.js" && -s "$stage/new/lib/AssetVersions.php" &&
   -s "$stage/new/lib/Companions.php" && -s "$stage/new/lib/Integrations.php" &&
   -s "$stage/new/lib/CalendarIndex.php" && -s "$stage/new/calendars/us.json" &&
   -s "$stage/new/integration-storage.css" && -s "$stage/new/integration-monitor.css" &&
   -s "$stage/new/integration-companions.css" &&
   -s "$stage/new/panels.css" && -s "$stage/new/panels.js" && -s "$stage/new/disclosures.js" &&
   -s "$stage/new/release.json" &&
   -s "$stage/new/dashboard.js" && -s "$stage/new/apps.js" && -s "$stage/new/integration.js" &&
   -s "$stage/new/crimson-core.png" && -s "$stage/new/README.md" ]] ||
    fail "Missing WebGUI assets."
# Plugin Manager reads the installed README for the Plugins row.
printf '#### @TITLE@\n\n' > "$stage/description"
cat "$stage/new/README.md" >> "$stage/description"
mv -T -- "$stage/description" "$stage/new/README.md"
printf '%s\n' 'Crimson Core' > "$stage/new/.crimson-core"
# Unraid replays plugins-nextboot on boot. Only a newer update for this
# channel should survive a manual install. Compare versions as Plugin Manager does.
queue=none
if [[ -f "$pending" ]]; then
    cp -- "$pending" "$stage/queued.plg"
    queue=$(php -r '
        $xml = @simplexml_load_file($argv[1], SimpleXMLElement::class, LIBXML_NONET);
        if ($xml === false || $xml->getName() !== "PLUGIN" || (string)$xml["name"] !== "crimson-core") exit(1);
        $version = (string)$xml["version"];
        if (!preg_match("/^\d{4}\.\d{2}\.\d{2}(?:\.\d{2})?$/D", $version)) exit(1);
        echo (string)$xml["pluginURL"] === $argv[2] && strcmp($version, $argv[3]) > 0 ? "keep" : "cancel";
    ' "$stage/queued.plg" '@PLUGIN_URL@' '@VERSION@') || fail "Check the unrecognized queued installer at $pending."
fi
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
install_login_hook
if [[ -d "$live" ]]; then
    mv -T -- "$live" "$stage/old"
fi
mv -T -- "$stage/new" "$live"
if [[ "$queue" == cancel ]]; then
    # A separate download can replace the queued package during installation.
    # Leave any replacement intact and let the cleanup trap restore the old runtime.
    if ! cmp -s -- "$stage/queued.plg" "$pending" || ! rm -f -- "$pending"; then
        mv -T -- "$live" "$stage/new"
        fail "Could not reconcile the queued update. Check $pending and retry."
    fi
fi
php "$live/login-sync.php" "$config" install || echo "Login styling is unavailable. Review your login screen settings."
echo "Crimson Core installed. Open Settings > User Utilities > Crimson Core (Theme)."

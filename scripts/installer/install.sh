# Stage on the same filesystem. Dot directories stay out of WebGUI page discovery.
stage=$(mktemp -d "$plugins/.crimson-core.XXXXXXXX")
prefs_stage=
queue_stage=
cleanup() {
    if [[ $? != 0 && "$stage/login-hook" -ef "$hook" ]]; then
        remove_login_hook
    fi
    if [[ -n "$prefs_stage" ]]; then
        rm -rf -- "$prefs_stage"
    fi
    if [[ -n "$queue_stage" ]]; then
        # A download may have arrived after the rename. Restore a displaced
        # candidate only if the public name is still free.
        if [[ -e "$queue_stage/installer.bak" || -L "$queue_stage/installer.bak" ]]; then
            mv -nT -- "$queue_stage/installer.bak" "$pending" || :
        fi
        rmdir -- "$queue_stage" 2>/dev/null ||
            echo "Crimson Core: check the preserved queue entry at $queue_stage/installer.bak." >&2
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
   -s "$stage/new/lib/LoginRecovery.php" &&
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
        function damaged(): never { echo "quarantine"; exit(0); }
        $raw = file_get_contents($argv[1]);
        if (!$raw || str_contains($raw, "<!" . "DOCTYPE")) exit(1);
        $xml = @simplexml_load_string($raw, SimpleXMLElement::class, LIBXML_NONET);
        $truncated = $xml === false;
        // A partial download can still have a complete, parseable root tag.
        if ($truncated && preg_match("/<PLUGIN\s[^>]*>/", $raw, $match, PREG_OFFSET_CAPTURE)) {
            $prefix = substr($raw, 0, $match[0][1] + strlen($match[0][0]));
            $xml = @simplexml_load_string($prefix . "</PLUGIN>", SimpleXMLElement::class, LIBXML_NONET);
        }
        if ($xml === false || $xml->getName() !== "PLUGIN" || (string)$xml["name"] !== "crimson-core"
            || $xml->xpath("//URL")) exit(1);
        $url = (string)$xml["pluginURL"];
        $base = dirname($argv[2], 2);
        if (!in_array($url, ["$base/dev/crimson-core.plg", "$base/main/crimson-core.plg"], true)) exit(1);
        $version = (string)$xml["version"];
        if ($truncated || !preg_match("/^(\d{4})\.(\d{2})\.(\d{2})(?:\.(?!00)\d{2})?$/D", $version, $date)
            || !checkdate((int)$date[2], (int)$date[3], (int)$date[1])) damaged();
        // Check the embedded installer as data. Never run queued shell code.
        $blocks = $xml->xpath("./FILE[@Method=\"install\" and @Run=\"/bin/bash\"]/INLINE");
        if (!$blocks || count($blocks) !== 1) damaged();
        $script = (string)$blocks[0];
        $start = "\nbase64 --decode > \"\$stage/payload.tar.xz\" <<\x27CRIMSON_CORE_PAYLOAD\x27\n";
        $end = "\nCRIMSON_CORE_PAYLOAD\nprintf \x27%s  %s\\n\x27 \x27";
        $offset = strpos($script, $start);
        if ($offset === false) damaged();
        $offset += strlen($start);
        $limit = strpos($script, $end, $offset);
        if ($limit === false) damaged();
        $payload = base64_decode(substr($script, $offset, $limit - $offset), true);
        if (!$payload || !str_starts_with($payload, "\xfd7zXZ\x00")
            || !str_starts_with(substr($script, $limit + strlen($end)),
                hash("sha256", $payload) . "\x27 \"\$stage/payload.tar.xz\" | sha256sum --check")) damaged();
        if (file_put_contents($argv[4], $payload) !== strlen($payload)) exit(1);
        echo $url === $argv[2] && strcmp($version, $argv[3]) > 0 ? "keep" : "cancel";
    ' "$stage/queued.plg" '@PLUGIN_URL@' '@VERSION@' "$stage/queued.tar.xz") ||
        fail "Check the unrecognized queued installer at $pending."
    if [[ "$queue" != quarantine ]] &&
        ! tar -tJf "$stage/queued.tar.xz" -- CrimsonCore.page CrimsonCoreHook.page >/dev/null 2>&1; then
        queue=quarantine
    fi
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
if [[ "$queue" == cancel || "$queue" == quarantine ]]; then
    # Rename on the same filesystem before comparing. Only ever unlink this
    # private copy, never a subsequent download at the public queue path.
    if ! queue_stage=$(mktemp -d "$config/.queued.XXXXXXXX") ||
       [[ -L "$flash/plugins-nextboot" || -L "$pending" ]] ||
       [[ $(stat -c %d -- "$pending") != "$(stat -c %d -- "$queue_stage")" ]] ||
       ! mv -T -- "$pending" "$queue_stage/installer.bak" ||
       [[ -L "$queue_stage/installer.bak" || ! -f "$queue_stage/installer.bak" ]] ||
       ! cmp -s -- "$stage/queued.plg" "$queue_stage/installer.bak" ||
       { [[ "$queue" == cancel ]] && ! rm -- "$queue_stage/installer.bak"; }; then
        mv -T -- "$live" "$stage/new"
        fail "Could not reconcile the queued update. Check $pending and retry."
    fi
    if [[ "$queue" == quarantine ]]; then
        echo "Crimson Core: damaged next-boot installer preserved at $queue_stage/installer.bak." >&2
        queue_stage=
    fi
fi
php "$live/login-sync.php" "$config" install || echo "Login styling is unavailable. Review your login screen settings."
echo "Crimson Core installed. Open Settings > User Utilities > Crimson Core (Theme)."

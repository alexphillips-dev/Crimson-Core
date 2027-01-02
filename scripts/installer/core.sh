identity='Crimson Core'
# These names belong exclusively to pre-split Core. The separate login plugin
# owns another hook, job, configuration directory and pair of CSS markers.
hook="$hooks/crimson-core-login"
hook_marker='# Crimson Core login schedule'

prepare_configuration() {
    local file="$config/settings.json" backup="$config/settings.combined.json"
    if [[ -f "$file" && ! -L "$file" && ! -e "$backup" && ! -L "$backup" ]]; then
        # Keep the exact pre-split document for a later, explicit migration.
        # Never overwrite a saved copy when Core preferences change.
        if php -r '
            $s = file_get_contents($argv[1], false, null, 0, 32769);
            $data = strlen($s) <= 32768 ? json_decode($s, true, 8) : null;
            exit(is_array($data) && array_key_exists("login", $data) ? 0 : 1);
        ' "$file"; then
            prefs_stage=$(mktemp -d "$flash/plugins/.@ID@.XXXXXXXX")
            cp -- "$file" "$prefs_stage/combined" &&
                cmp -s -- "$file" "$prefs_stage/combined" &&
                mv -nT -- "$prefs_stage/combined" "$backup" && [[ ! -e "$prefs_stage/combined" ]] ||
                fail "Could not preserve previous settings. Check the flash device and retry."
        fi
    fi
    # Plugin Manager has already created the directory to cache this package.
    # Leave existing/disabled installs untouched even if their settings vanished.
    [[ ! -e "$live" && ! -e "$file" && ! -L "$file" && ! -e "$flash/plugins/@ID@.plg" ]] || return 0
    local entry
    for entry in "$config"/* "$config"/.[!.]* "$config"/..?*; do
        [[ -e "$entry" || -L "$entry" ]] || continue
        [[ ${entry##*/} =~ ^@ID@-[0-9]{4}\.[0-9]{2}\.[0-9]{2}(\.[0-9]{2})?\.tar\.xz$ ]] || return 0
    done
    prefs_stage=$(mktemp -d "$flash/plugins/.@ID@.XXXXXXXX")
    php -r '
        require $argv[1];
        exit(\CrimsonCore\storeConfig(\CrimsonCore\DEFAULTS, $argv[2]) ? 0 : 1);
    ' "$stage/new/lib/Theme.php" "$prefs_stage/new" || fail "Could not save first-install preferences."
    [[ -s "$prefs_stage/new/settings.json" ]] &&
        mv -nT -- "$prefs_stage/new/settings.json" "$file" && [[ ! -e "$prefs_stage/new/settings.json" ]] ||
        fail "Could not publish first-install preferences. Check the flash device and retry."
}

prepare_hook() { stage_login_hook; }
finish_upgrade() { retire_owned_login; }
installed() { echo "Crimson Core installed. Open Settings > User Utilities > Crimson Core (Theme)."; }

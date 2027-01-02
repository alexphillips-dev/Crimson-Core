# Stage on the same filesystem. Dot directories stay out of WebGUI page discovery.
stage=$(mktemp -d "$plugins/.@ID@.XXXXXXXX")
# Keep the retired directory next to the new tree for atomic rollback.
old="$stage.old"
[[ ! -e "$old" && ! -L "$old" ]] || fail "Unexpected staging path."
prefs_stage=
queue_stage=
queued_asset=
asset_claimed=false
committed=false
queue_verified=false

stage_runtime() {
    if [[ -d "$live" ]]; then
        mv -T -- "$live" "$old"
    fi
}

rollback() {
    local result=0
    restore_owned_login || result=1
    # The shell can receive TERM after mv succeeds but before the next
    # assignment. The marker identifies the promoted tree in that window.
    if [[ "$stage/promoted" -ef "$live/.@ID@" ]]; then
        mv -T -- "$live" "$stage/new" || return 1
    fi
    if [[ -d "$old" ]]; then
        [[ ! -e "$live" && ! -L "$live" ]] && mv -T -- "$old" "$live" || return 1
    fi
    if [[ "$stage/login-hook" -ef "$hook" ]]; then
        rm -f -- "$hook" || return 1
    fi
    if [[ -f "$stage/previous-hook" ]]; then
        [[ ! -e "$hook" && ! -L "$hook" ]] && mv -T -- "$stage/previous-hook" "$hook" || return 1
    fi
    return "$result"
}

restore_queue() {
    # Removal checks that the private queue entry can be deleted before
    # touching login or the runtime. Rebuild it from the verified snapshot
    # only if a subsequent step failed after that deletion.
    local backup="$queue_stage/installer.bak"
    if $asset_claimed && [[ -f "$queue_stage/package.bak" ]]; then
        mv -nT -- "$queue_stage/package.bak" "$queued_asset" || return 1
    fi
    if $queue_verified && [[ ! -e "$backup" && ! -L "$backup" ]]; then
        cp -- "$stage/queued.plg" "$queue_stage/retry" &&
            cmp -s -- "$stage/queued.plg" "$queue_stage/retry" &&
            mv -T -- "$queue_stage/retry" "$backup" || return 1
    fi
    if [[ -e "$backup" || -L "$backup" ]]; then
        # Some coreutils versions report a skipped -n rename as failure.
        # The private backup remains authoritative in that case.
        mv -nT -- "$backup" "$pending" || [[ -e "$backup" || -L "$backup" ]] || return 1
    fi
}

cleanup() {
    trap '' HUP INT TERM
    local preserve=false
    if ! $committed; then
        rollback || preserve=true
        if [[ -n "$queue_stage" ]]; then
            restore_queue || preserve=true
        fi
    elif [[ -d "$old" ]]; then
        rm -rf -- "$old" || echo "$identity: check the retired runtime at $old." >&2
    fi
    if $committed && $asset_claimed && [[ "$queue" != quarantine ]]; then
        rm -f -- "$queue_stage/package.bak" || echo "$identity: check the retired package at $queue_stage." >&2
    fi
    if [[ -n "$prefs_stage" ]]; then
        rm -rf -- "$prefs_stage"
    fi
    if [[ -n "$queue_stage" ]]; then
        rmdir -- "$queue_stage" 2>/dev/null ||
            echo "$identity: check the preserved queue entry at $queue_stage/installer.bak." >&2
    fi
    if $preserve; then
        echo "$identity: incomplete rollback. Inspect $stage and $old." >&2
    else
        rm -rf -- "$stage"
    fi
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

queued_files_valid() {
    # Never unpack or execute a queued script. Require regular, nonempty,
    # uniquely named files and every file declared in its own inventory.
    LC_ALL=C tar --numeric-owner --quoting-style=escape -tvJf "$stage/queued.tar.xz" |
        LC_ALL=C awk '
        /^d/ { next }
        !/^-/ || NF != 6 || $3 <= 0 || seen[$6]++ || $6 !~ /^[A-Za-z0-9_][A-Za-z0-9_.\/-]*$/ || $6 ~ /\/\./ { exit 1 }
        { print $6 }' > "$stage/list" || return 1
    tar -xOJf "$stage/queued.tar.xz" lib/runtime-files.json |
        php -r '
            $inventory = json_decode(stream_get_contents(STDIN, 262144), true, 4);
            $files = array_flip(file($argv[1], FILE_IGNORE_NEW_LINES));
            if (!is_array($inventory) || !$inventory || !isset($files["release.json"], $files["lib/Theme.php"], $files["README.md"])) exit(1);
            // The two packages share the theme modules and inventory format.
            // Require the entry point of the plugin being queued.
            $entry = "@ID@" === "crimson-core" ? "CrimsonCore.page" : "login-sync.php";
            if (!isset($files[$entry], $inventory[$entry])) exit(1);
            foreach ($inventory as $file => $hash) if (!isset($files[$file])) exit(1);
        ' "$stage/list"
}

# Plugin Manager stages a manifest plus its cache under plugins-nextboot.
# Only newer updates for the current channel should survive a manual install.
queue=none
inspect_queue() {
    local result version digest source
    if [[ ! -f "$pending" ]]; then
        # A download can stop after writing the cache but before publishing
        # its .plg. Only the exact current filename can overwrite this build.
        [[ -f "$stage/payload.tar.xz" ]] || return 0
        source="$flash/plugins-nextboot/@ID@/@PACKAGE@"
        [[ ! -L "$flash/plugins-nextboot/@ID@" && ! -L "$source" ]] ||
            fail "Unexpected queued package path."
        [[ -e "$source" ]] || return 0
        [[ -f "$source" ]] || fail "Unexpected queued package path."
        cp -- "$source" "$stage/queued.tar.xz"
        if ! cmp -s -- "$stage/payload.tar.xz" "$stage/queued.tar.xz"; then
            queued_asset="$source"
            queue=quarantine
        fi
        return 0
    fi
    cp -- "$pending" "$stage/queued.plg"
    result=$(php -r '
        function damaged(string $version = ""): never { echo "quarantine ", $version; exit(0); }
        $raw = file_get_contents($argv[1]);
        if (!$raw || str_contains($raw, "<!" . "DOCTYPE")) exit(1);
        $xml = @simplexml_load_string($raw, SimpleXMLElement::class, LIBXML_NONET);
        $truncated = $xml === false;
        // A partial download can still have a complete, parseable root tag.
        if ($truncated && preg_match("/<PLUGIN\s[^>]*>/", $raw, $match, PREG_OFFSET_CAPTURE)) {
            $prefix = substr($raw, 0, $match[0][1] + strlen($match[0][0]));
            $xml = @simplexml_load_string($prefix . "</PLUGIN>", SimpleXMLElement::class, LIBXML_NONET);
        }
        if ($xml === false || $xml->getName() !== "PLUGIN" || (string)$xml["name"] !== "@ID@") exit(1);
        $url = (string)$xml["pluginURL"];
        $base = dirname($argv[2], 2);
        if (!in_array($url, ["$base/dev/@ID@.plg", "$base/main/@ID@.plg"], true)) exit(1);
        $version = (string)$xml["version"];
        if (!preg_match("/^(\d{4})\.(\d{2})\.(\d{2})(?:\.(?!00)\d{2})?$/D", $version, $date)
            || !checkdate((int)$date[2], (int)$date[3], (int)$date[1])) damaged();
        // rc.local merges the queued directory even without its manifest.
        // Retire that exact package too, or it can overwrite a good cache.
        if ($truncated) damaged($version);
        $blocks = $xml->xpath("./FILE[@Method=\"install\" and @Run=\"/bin/bash\"]/INLINE");
        if (!$blocks || count($blocks) !== 1) damaged($version);
        $script = (string)$blocks[0];
        $urls = $xml->xpath("//URL");
        if (!$urls) {
            // Recognize only older combined manifests. They are superseded,
            // so the embedded data never needs to be decoded or executed.
            if ("@ID@" === "crimson-core" && strcmp($version, "2027.01.01") < 0 &&
                str_contains($script, "\nCRIMSON_CORE_PAYLOAD\n") && count($xml->FILE) === 2) {
                echo "cancel"; exit;
            }
            damaged($version);
        }
        $asset = $xml->FILE[0];
        $package = "@ID@-$version.tar.xz";
        $tag = ($url === "$base/dev/@ID@.plg" ? "dev-" : "packages-") . $version;
        $expected = dirname($argv[4], 2) . "/$tag/$package";
        if (count($urls) !== 1 || (string)$asset->URL !== $expected ||
            (string)$asset["Name"] !== "/boot/" . "config/plugins/@ID@/$package" ||
            count($xml->FILE) !== 3 || isset($asset["Run"]) || isset($asset->LOCAL) || isset($asset->INLINE)) exit(1);
        $digest = (string)$asset->SHA256;
        if ((isset($asset["Method"]) && (string)$asset["Method"] !== "install") || count($asset->SHA256) !== 1 ||
            !preg_match("/^[a-f0-9]{64}$/D", $digest) || !str_contains($script, $digest)) damaged($version);
        echo ($url === $argv[2] && strcmp($version, $argv[3]) > 0 ? "keep" : "cancel"), " ", $version, " ", $digest;
    ' "$stage/queued.plg" '@PLUGIN_URL@' '@VERSION@' '@PACKAGE_URL@') ||
        fail "Check the unrecognized queued installer at $pending."
    read -r queue version digest <<<"$result"
    [[ -n "$version" ]] || return 0
    source="$flash/plugins-nextboot/@ID@/@ID@-$version.tar.xz"
    [[ ! -L "$flash/plugins-nextboot/@ID@" && ! -L "$source" && ( ! -e "$source" || -f "$source" ) ]] ||
        fail "Unexpected queued package path."
    # On a manually staged .plg without cached bytes Plugin Manager performs
    # its usual verified download at boot.
    if [[ -f "$source" ]]; then
        queued_asset="$source"
        cp -- "$source" "$stage/queued.tar.xz"
        if [[ "$queue" == quarantine ]] ||
            ! printf '%s  %s\n' "$digest" "$stage/queued.tar.xz" | sha256sum --check --status - ||
            ! queued_files_valid; then
            queue=quarantine
        fi
    fi
}

# Move the snapshotted entry to a private name on the same filesystem.
# A subsequent download at the public path belongs to a new transaction.
claim_queue() {
    queue_stage=$(mktemp -d "$config/.queued.XXXXXXXX") &&
        [[ ! -L "$flash/plugins-nextboot" && ! -L "$pending" ]] ||
        fail "Could not reconcile the queued update. Check $pending and retry."
    if [[ -f "$stage/queued.plg" ]]; then
        [[ $(stat -c %d -- "$pending") == "$(stat -c %d -- "$queue_stage")" ]] &&
            mv -T -- "$pending" "$queue_stage/installer.bak" &&
            [[ ! -L "$queue_stage/installer.bak" && -f "$queue_stage/installer.bak" ]] &&
            cmp -s -- "$stage/queued.plg" "$queue_stage/installer.bak" ||
            fail "Could not reconcile the queued update. Check $pending and retry."
        queue_verified=true
    else
        [[ ! -e "$pending" ]] || fail "Queued update changed. Retry the plugin action."
    fi
    if [[ -n "$queued_asset" ]]; then
        asset_claimed=true
        [[ ! -L "$flash/plugins-nextboot/@ID@" && ! -L "$queued_asset" ]] &&
            [[ $(stat -c %d -- "$queued_asset") == "$(stat -c %d -- "$queue_stage")" ]] &&
            mv -T -- "$queued_asset" "$queue_stage/package.bak" &&
            [[ -f "$queue_stage/package.bak" && ! -L "$queue_stage/package.bak" ]] &&
            cmp -s -- "$stage/queued.tar.xz" "$queue_stage/package.bak" ||
            fail "Could not reconcile the queued package. Check $pending and retry."
    fi
}

finish_queue() {
    [[ -n "$queue_stage" ]] || return 0
    if [[ "$queue" != quarantine ]]; then
        rm -- "$queue_stage/installer.bak" || fail "Could not clear the queued update. Check $pending and retry."
    fi
}

commit_transaction() {
    committed=true
    if [[ "$queue" == quarantine ]]; then
        if $queue_verified; then
            echo "$identity: damaged next-boot installer preserved at $queue_stage/installer.bak." >&2
        else
            echo "$identity: damaged next-boot cache preserved at $queue_stage/package.bak." >&2
        fi
        queue_stage=
    fi
}

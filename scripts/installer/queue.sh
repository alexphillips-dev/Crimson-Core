# Stage on the same filesystem. Dot directories stay out of WebGUI page discovery.
stage=$(mktemp -d "$plugins/.crimson-core.XXXXXXXX")
# Keep the retired directory at the original depth. Login cleanup resolves
# the host's dynamix directory relative to its own installed path.
old="$stage.old"
[[ ! -e "$old" && ! -L "$old" ]] || fail "Unexpected staging path."
prefs_stage=
queue_stage=
committed=false
queue_verified=false

stage_runtime() {
    if [[ -d "$live" ]]; then
        mv -T -- "$live" "$old"
    fi
}

rollback() {
    # The shell can receive TERM after mv succeeds but before the next
    # assignment. The marker identifies the promoted tree in that window.
    if [[ "$stage/promoted" -ef "$live/.crimson-core" ]]; then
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
}

restore_queue() {
    # Removal checks that the private queue entry can be deleted before
    # touching login or the runtime. Rebuild it from the verified snapshot
    # only if a subsequent step failed after that deletion.
    local backup="$queue_stage/installer.bak"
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
        rm -rf -- "$old" || echo "Crimson Core: check the retired runtime at $old." >&2
    fi
    if [[ -n "$prefs_stage" ]]; then
        rm -rf -- "$prefs_stage"
    fi
    if [[ -n "$queue_stage" ]]; then
        rmdir -- "$queue_stage" 2>/dev/null ||
            echo "Crimson Core: check the preserved queue entry at $queue_stage/installer.bak." >&2
    fi
    if $preserve; then
        echo "Crimson Core: incomplete rollback. Inspect $stage and $old." >&2
    else
        rm -rf -- "$stage"
    fi
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

# Generated from the same manifest used for building and checking the payload.
runtime_files=(
@RUNTIME_FILES@
)
queued_files_valid() {
    # Inspect the tar listing without unpacking or executing a queued installer.
    # Earlier releases predate the runtime inventory and include fewer files.
    local legacy="CrimsonCore.page CrimsonCoreHook.page README.md crimson-core.png lib/Theme.php lib/Conflicts.php lib/Panel.php lib/Login.php save.php login-sync.php login.css settings.js settings.css theme.css tokens.css appearance.js scenes.js"
    LC_ALL=C tar --numeric-owner --quoting-style=escape -tvJf "$stage/queued.tar.xz" |
        LC_ALL=C awk -v full="${runtime_files[*]}" -v legacy="$legacy" -v version="$1" '
        /^d/ { next }
        !/^-/ || NF != 6 || $3 <= 0 || seen[$6]++ { invalid = 1 }
        END {
            if (invalid) exit 1
            current = version > "2026.12.30.01" || seen["lib/runtime-files.json"]
            count = split(current ? full : legacy, required, " ")
            # An earlier package cannot contain assets introduced later.
            # Restrict these exceptions to the known inventory generations.
            for (i = 1; i <= count; i++) {
                file = required[i]
                if (version >= "2026.12.30.02" && version < "2026.12.30.09" && file == "apps-preview.css") continue
                if (version >= "2026.12.30.02" && version < "2026.12.30.12" && file == "list.js") continue
                if (version >= "2026.12.30.02" && version < "2026.12.30.18" &&
                    (file == "lib/Temperatures.php" || file == "temperatures.js" || file == "temperatures.css")) continue
                if (version >= "2026.12.30.02" && version < "2026.12.30.20" && file == "gallery.js") continue
                if (version >= "2026.12.30.02" && version < "2026.12.30.24" && file == "review.js") continue
                if (version >= "2026.12.30.02" && version < "2026.12.31.03" && file == "lib/Recovery.php") continue
                if (version >= "2026.12.30.02" && version < "2026.12.31.08" &&
                    file ~ /^assets\/login-holidays\/(earthday|arborday|holi|mardigras|dragonboat|tanabata|chuseok|oktoberfest|onam|boxing|epiphany|peaceday|seollal|goldenweek|saints|family)\.svg$/) continue
                if (!seen[file]) exit 1
            }
        }'
}

# Unraid replays plugins-nextboot on boot. Only a newer update for this
# channel should survive a manual install. Compare versions as Plugin Manager does.
queue=none
inspect_queue() {
    local result version
    [[ -f "$pending" ]] || return 0
    cp -- "$pending" "$stage/queued.plg"
    result=$(php -r '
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
        echo ($url === $argv[2] && strcmp($version, $argv[3]) > 0 ? "keep" : "cancel"), " ", $version;
    ' "$stage/queued.plg" '@PLUGIN_URL@' '@VERSION@' "$stage/queued.tar.xz") ||
        fail "Check the unrecognized queued installer at $pending."
    read -r queue version <<<"$result"
    if [[ "$queue" != quarantine ]] && ! queued_files_valid "$version"; then
        queue=quarantine
    fi
}

# Move the snapshotted entry to a private name on the same filesystem.
# A subsequent download at the public path belongs to a new transaction.
claim_queue() {
    queue_stage=$(mktemp -d "$config/.queued.XXXXXXXX") &&
        [[ ! -L "$flash/plugins-nextboot" && ! -L "$pending" ]] &&
        [[ $(stat -c %d -- "$pending") == "$(stat -c %d -- "$queue_stage")" ]] &&
        mv -T -- "$pending" "$queue_stage/installer.bak" &&
        [[ ! -L "$queue_stage/installer.bak" && -f "$queue_stage/installer.bak" ]] &&
        cmp -s -- "$stage/queued.plg" "$queue_stage/installer.bak" ||
        fail "Could not reconcile the queued update. Check $pending and retry."
    queue_verified=true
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
        echo "Crimson Core: damaged next-boot installer preserved at $queue_stage/installer.bak." >&2
        queue_stage=
    fi
}

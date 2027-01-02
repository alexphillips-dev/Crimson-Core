#!/bin/bash
# Executed by Unraid's plugin manager, only as part of the generated .plg.
set -euo pipefail
umask 022

fail() { echo "@TITLE@: $*" >&2; exit 1; }
plugins=/usr/local/emhttp/plugins
flash=/boot/config
runtime=/var/run
live="$plugins/@ID@"
config="$flash/plugins/@ID@"

lock="$runtime/@ID@.lock"
[[ ! -L "$lock" && ( ! -e "$lock" || -f "$lock" ) ]] || fail "Unexpected installer lock path."
exec 9>>"$lock"
flock -n 9 || fail "Another install or removal is running."
[[ -d "$plugins" && -d "$flash/plugins" ]] || fail "Missing WebGUI or flash path."
# Login refreshes share this stable RAM lock across directory swaps. Keep the
# installer lock separate so two Plugin Manager actions still fail fast.
login_lock="$plugins/.crimson-core-login.lock"
[[ ! -L "$login_lock" && ( ! -e "$login_lock" || -f "$login_lock" ) ]] || fail "Unexpected login lock path."
exec 8>>"$login_lock"
flock -w 10 8 || fail "Login styling is busy. Retry the plugin action."
pending="$flash/plugins-nextboot/@ID@.plg"
[[ ! -L "$flash/plugins-nextboot" && ! -L "$pending" ]] || fail "Unexpected next-boot symlink."
[[ ! -e "$pending" || -f "$pending" ]] || fail "Unexpected next-boot installer path."
[[ ! -L "$live" && ! -L "$config" ]] || fail "Unexpected symlink. Inspect the plugin paths."
[[ ! -e "$config" || -d "$config" ]] || fail "Unexpected preferences path."
hooks="$plugins/dynamix.plugin.manager/post-hooks"
@LIFECYCLE@
if [[ -e "$live" ]]; then
    [[ -d "$live" && -f "$live/.@ID@" && ! -L "$live/.@ID@" ]] &&
        grep -qxF "$identity" "$live/.@ID@" ||
        fail "Refusing to modify an unrecognized plugin directory."
fi

stage_login_hook() {
    if [[ ! -L "$hooks" && -f "$hook" && ! -L "$hook" ]] && grep -qxF "$hook_marker" "$hook"; then
        mv -T -- "$hook" "$stage/previous-hook"
    fi
}

# Cleanup is self-contained so it also works at boot with no previous RAM
# runtime, or if the previous runtime is damaged. Never run old plugin code.
style="$plugins/dynamix/styles/default-cases.css"
job="$config/login.cron"
scheduler=/usr/local/sbin/update_cron
[[ "$flash" == /boot/config ]] || scheduler=

retire_owned_login() {
    [[ ! -L "$job" && ! -L "$style" && ! -L "$plugins/dynamix/styles" ]] ||
        fail "Unexpected login cleanup symlink."
    [[ -e "$style" || -e "$job" ]] || return 0
    php -r '
        [, $path, $job, $stage, $scheduler] = $argv;
        if ((file_exists($path) && !is_file($path)) || (file_exists($job) && !is_file($job))) exit(1);
        $command = "/usr/local/" . "emhttp/plugins/@ID@/login-sync.php";
        if (is_file($job)) {
            $raw = file_get_contents($job);
            if ($raw === false) exit(1);
            if (trim($raw, " \t\r\n") === "* * * * * /usr/bin/php $command") {
                if ($scheduler !== "" && !is_executable($scheduler)) exit(1);
                if (file_put_contents("$stage/original.cron", $raw) !== strlen($raw)) exit(1);
            } elseif (str_contains($raw, $command)) {
                // Do not delete mixed schedules, or report successful removal.
                exit(1);
            }
        }
        if (!is_file($path)) exit;
        $css = file_get_contents($path);
        if ($css === false) exit(1);
        $start = "/* @ID@:login:start */";
        $end = "/* @ID@:login:end */";
        if (!str_contains($css, $start) && !str_contains($css, $end)) exit;
        if (substr_count($css, $start) !== 1 || substr_count($css, $end) !== 1 ||
            !preg_match("~\r?\n" . preg_quote($start, "~") . "\r?\n~", $css, $first, PREG_OFFSET_CAPTURE) ||
            !preg_match("~\r?\n" . preg_quote($end, "~") . "\r?\n~", $css, $last, PREG_OFFSET_CAPTURE) ||
            $last[0][1] <= $first[0][1]) exit(1);
        $clean = substr($css, 0, $first[0][1]) . substr($css, $last[0][1] + strlen($last[0][0]));
        $new = "$stage/clean.css";
        if (!link($path, "$stage/original.css") ||
            file_put_contents($new, $clean) !== strlen($clean) ||
            !chmod($new, fileperms($path) & 0777) || !touch($new, max(time(), filemtime($path) + 1)) ||
            !link($new, "$stage/replacement.css") || file_put_contents("$stage/clean.sha256", hash("sha256", $clean)) !== 64 ||
            is_link($path) ||
            file_get_contents($path) !== $css || !rename($new, $path)) exit(1);
    ' "$style" "$job" "$stage" "$scheduler" || fail "Could not remove login styling. Inspect the login rules and schedule and retry."
    if [[ -f "$stage/original.cron" ]]; then
        cmp -s -- "$stage/original.cron" "$job" && rm -- "$job" &&
            { [[ -z "$scheduler" ]] || "$scheduler"; } ||
            fail "Could not remove the login schedule. Check the flash device and retry."
    fi
}

restore_owned_login() {
    local reason='' result=0
    if [[ -f "$stage/original.css" && ! "$stage/original.css" -ef "$style" ]]; then
        # The scheduler may have rewritten the replacement in place. Never
        # overwrite another editor's changes, even if the inode still matches.
        if [[ ! -L "$style" && "$stage/replacement.css" -ef "$style" ]] &&
            printf '%s  %s\n' "$(<"$stage/clean.sha256")" "$style" | sha256sum --check --status -; then
            mv -T -- "$stage/original.css" "$style" || result=1
        else
            reason=failed-style
        fi
    fi
    if [[ -f "$stage/original.cron" && ! -e "$job" && ! -L "$job" ]]; then
        cp -n -- "$stage/original.cron" "$job" || result=1
        [[ -n "$reason" ]] || reason=failed-schedule
    fi
    if [[ -n "$reason" && -f "$old/.login-status" && ! -L "$old/.login-status" ]]; then
        printf '{"state":"%s"}' "$reason" > "$stage/status" && mv -T -- "$stage/status" "$old/.login-status" || result=1
    fi
    return "$result"
}

# Only prune our own versioned archives, after a successful transaction.
prune_archives() {
    local file
    for file in "$config"/@ID@-*.tar.xz; do
        [[ -f "$file" && ! -L "$file" && "$file" != "$1" ]] || continue
        [[ ${file##*/} =~ ^@ID@-[0-9]{4}\.[0-9]{2}\.[0-9]{2}(\.[0-9]{2})?\.tar\.xz$ ]] || continue
        rm -- "$file" || echo "$identity: retained cached package $file." >&2
    done
}

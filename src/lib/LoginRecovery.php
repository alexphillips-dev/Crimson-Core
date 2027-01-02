<?php
declare(strict_types=1);

namespace CrimsonCore;

// Dependency-free cleanup shared by the renderer, cron and Plugin Manager.
// A damaged theme or calendar must never prevent removal of our own rules.
define(__NAMESPACE__ . '\\LOGIN_RECOVERY_INODE', @fileinode(__FILE__));

// Keep the dependency check available to cleanup even if the renderer,
// settings loader or companion editor has been damaged.
function loginCoreInstalled(): bool
{
    $runtime = dirname(__DIR__, 2) . '/crimson-core';
    $marker = $runtime . '/.crimson-core';
    $page = $runtime . '/CrimsonCore.page';
    return !is_link($runtime) && !is_link($marker) && is_file($marker)
        && trim((string)@file_get_contents($marker, false, null, 0, 64)) === 'Crimson Core'
        && !is_link($page) && is_file($page) && is_readable($page) && @filesize($page) > 0
        && !is_file($runtime . '/login-sync.php');
}

// Unraid serves this RAM stylesheet on the login page, versioned by filemtime.
// Keep the original bytes (including other plugins' rules) outside our own block.
const LOGIN_START = "\n/* crimson-core:login:start */\n";
const LOGIN_END = "\n/* crimson-core:login:end */\n";

// A changed file yields the exact before/after bytes for removal rollback.
function writeLoginStyle(string $path, string $css): ?array
{
    if (is_link($path)) throw new \RuntimeException('Unexpected case stylesheet symlink');
    if (!$css && !file_exists($path)) return null;
    $old = @file_get_contents($path);
    if (!$old) throw new \RuntimeException('Missing case stylesheet');
    $base = $old;
    // A host editor can convert only part of the shared stylesheet to CRLF.
    // Match marker lines without normalizing any other plugin's bytes.
    $start = trim(LOGIN_START);
    $end = trim(LOGIN_END);
    if (str_contains($old, $start) || str_contains($old, $end)) {
        if (substr_count($old, $start) !== 1 || substr_count($old, $end) !== 1 ||
            !preg_match('~\r?\n' . preg_quote($start, '~') . '\r?\n~', $old, $first, PREG_OFFSET_CAPTURE) ||
            !preg_match('~\r?\n' . preg_quote($end, '~') . '\r?\n~', $old, $last, PREG_OFFSET_CAPTURE) ||
            $last[0][1] <= $first[0][1]) {
            throw new \RuntimeException('Damaged login style markers');
        }
        $base = substr($old, 0, $first[0][1]) . substr($old, $last[0][1] + strlen($last[0][0]));
    }
    $new = $base . ($css ? LOGIN_START . $css . LOGIN_END : '');
    if ($old === $new) return null;
    replaceLoginStyle($path, $old, $new);
    return [$old, $new];
}

function replaceLoginStyle(string $path, string $old, string $new): void
{
    clearstatcache(true, $path);
    if (is_link($path) || !is_file($path)) throw new \RuntimeException('Unexpected case stylesheet path');
    $tmp = $path . '.cc-' . bin2hex(random_bytes(8));
    try {
        $version = max(time(), filemtime($path) + 1);
        if (file_put_contents($tmp, $new) !== strlen($new) || !chmod($tmp, fileperms($path) & 0777)
            || !touch($tmp, $version) || file_get_contents($path) !== $old || !rename($tmp, $path)) {
            throw new \RuntimeException('Could not refresh login style');
        }
    } finally {
        if (is_file($tmp)) @unlink($tmp);
    }
}

const LOGIN_JOB = "* * * * * /usr/bin/php /usr/local/emhttp/plugins/crimson-core/login-sync.php\n";

// The runtime lives in RAM. Store no secrets, paths, user media or raw
// exceptions. A cache write failure can never block native sign-in.
function recordLoginStatus(array $status): void
{
    $path = dirname(__DIR__) . '/.login-status';
    if (is_link($path) || (file_exists($path) && !is_file($path))) return;
    $data = json_encode($status, JSON_THROW_ON_ERROR);
    if (@file_get_contents($path, false, null, 0, 1024) === $data) return;
    $temp = $path . '.' . bin2hex(random_bytes(8));
    $stream = @fopen($temp, 'xb');
    if (!$stream) return;
    $ok = @fwrite($stream, $data) === strlen($data);
    if (!@fclose($stream) || !$ok || !@rename($temp, $path)) @unlink($temp);
}

// Recognize only our single command. A second command beyond the read limit
// must never be hidden by trimming whitespace or truncating a foreign file.
function loginScheduleContents(string $dir): string|false|null
{
    $job = $dir . '/login.cron';
    if (is_link($dir) || is_link($job)) return false;
    if (!file_exists($job)) return null;
    if (!is_file($job)) return false;
    $raw = @file_get_contents($job, false, null, 0, 513);
    return $raw !== false && strlen($raw) <= 512 && trim($raw, " \t\r\n") === rtrim(LOGIN_JOB)
        ? $raw : false;
}

function loginSchedulePresent(string $dir): bool
{
    return is_string(loginScheduleContents($dir));
}

function loginSchedule(string $dir, bool $on, bool $refresh, bool $defer, bool $preflight = false): void
{
    $job = $dir . '/login.cron';
    if (is_link($job) || is_link($dir)) throw new \RuntimeException('Unexpected schedule symlink');
    $existing = loginScheduleContents($dir);
    $changed = $existing !== ($on ? LOGIN_JOB : null);
    if (!$changed && !$refresh) return;
    if ($existing === false) {
        if (!$on) return;
        throw new \RuntimeException('Unrecognized login schedule');
    }
    // A job file on flash is not proof that Unraid registered the job.
    // Fail before changing it so a running schedule can still retry cleanup.
    $register = !$defer && $dir === '/boot/config/plugins/crimson-core';
    if ($register && !is_executable('/usr/local/sbin/update_cron')) {
        throw new \RuntimeException('Unraid scheduler unavailable');
    }
    if ($preflight) return;
    if ($changed && $on) {
        // A CRLF job or missing final LF may not run. Publish the canonical
        // command atomically when repairing an existing schedule.
        $target = $existing === null ? $job : $job . '.' . bin2hex(random_bytes(8));
        $handle = @fopen($target, 'xb');
        if (!$handle) throw new \RuntimeException('Cannot create login schedule');
        $written = fwrite($handle, LOGIN_JOB);
        $closed = fclose($handle);
        if (!$closed || $written !== strlen(LOGIN_JOB) ||
            ($existing !== null && (loginScheduleContents($dir) !== $existing || !@rename($target, $job)))) {
            @unlink($target);
            throw new \RuntimeException('Cannot write login schedule');
        }
    } elseif ($changed && !unlink($job)) {
        throw new \RuntimeException('Cannot remove login schedule');
    }
    if ($register) {
        exec('/usr/local/sbin/update_cron', $output, $status);
        if ($status !== 0) {
            if ($changed && $existing === null) @unlink($job);
            elseif ($changed) file_put_contents($job, $existing, LOCK_EX);
            throw new \RuntimeException('Cannot refresh Unraid schedules');
        }
    }
}

function loginLock(bool $installer)
{
    $plugins = dirname(__DIR__, 2);
    // The installer holds descriptor 8 until the runtime swap/removal finishes.
    // Never open the same lock a second time inside that transaction.
    $file = $plugins . '/.crimson-core-login.lock';
    if (is_link($file)) throw new \RuntimeException('Unexpected login lock symlink');
    $lock = $installer ? fopen('php://fd/8', 'w') : fopen($file, 'c');
    if (!$lock || !flock($lock, LOCK_EX)) throw new \RuntimeException('Cannot lock login styling');
    return $lock;
}

// One entry point for installation, scheduled checks, saves, uploads and
// explicit repair. Cleanup must still work if a renderer cannot be loaded.
function refreshLogin(string $dir, array $state, bool $installer = false, bool $repair = false): void
{
    $settingsLoaded = function_exists(__NAMESPACE__ . '\\readConfig');
    try {
        // Scheduled workers start with only this dependency-free cleanup
        // helper. Bootstrap the same guarded loader used by settings saves.
        if (!defined(__NAMESPACE__ . '\\RECOVERY_READY')) {
            $bootstrap = __DIR__ . '/Recovery.php';
            if (!is_file($bootstrap) || is_link($bootstrap)) throw new \RuntimeException('Missing module loader');
            ob_start();
            try {
                @require_once $bootstrap;
            } finally {
                ob_end_clean();
            }
        }
        if (!defined(__NAMESPACE__ . '\\RECOVERY_READY') || !loadModule('Theme') || !loadModule('Login') ||
            !function_exists(__NAMESPACE__ . '\\syncLogin')) {
            throw new \RuntimeException('Incomplete login renderer');
        }
    } catch (\Throwable $failure) {
        // A failed require can leave only part of the settings module loaded.
        recoverLogin($dir, $installer, checkSettings: $settingsLoaded);
        throw $failure;
    }
    syncLogin($dir, $state, refreshSchedule: $repair, installer: $installer);
    if ($repair && !in_array(loginStatus()['state'] ?? '', ['active', 'native', 'paused'], true)) {
        throw new \RuntimeException('Login repair incomplete');
    }
}

// Keep retries after a failed bootstrap. Only a confirmed opt-out or removal
// owns the decision to retire the job. A repaired runtime may already be live
// by the time this worker acquires the lock.
function recoverLogin(string $dir, bool $installer, bool $remove = false, bool $checkSettings = false): void
{
    $lock = loginLock($installer);
    try {
        clearstatcache(true);
        if (LOGIN_RECOVERY_INODE === false || @fileinode(__FILE__) !== LOGIN_RECOVERY_INODE) {
            if ($remove) throw new \RuntimeException('Login cleanup helper changed');
            return;
        }
        $style = dirname(__DIR__, 2) . '/dynamix/styles/default-cases.css';
        if ($remove && $installer) loginSchedule($dir, false, false, false, preflight: true);
        $change = writeLoginStyle($style, '');
        if ($remove) {
            try {
                loginSchedule($dir, false, false, false);
            } catch (\Throwable $failure) {
                // Plugin Manager rolls back a failed uninstall. A recovery
                // POST already saved an opt-out and must leave native CSS.
                recordLoginStatus(['state' => 'failed-schedule']);
                if ($installer && $change) {
                    try {
                        replaceLoginStyle($style, $change[1], $change[0]);
                    } catch (\Throwable $rollback) {
                        recordLoginStatus(['state' => 'failed-style']);
                        throw $rollback;
                    }
                }
                throw $failure;
            }
            return;
        }
        $companion = defined(__NAMESPACE__ . '\\LOGIN_COMPANION') ? LOGIN_COMPANION
            : basename(dirname(__DIR__)) === 'crimson-core-login';
        if ($companion && !loginCoreInstalled()) {
            loginSchedule($dir, false, false, false);
            recordLoginStatus(['state' => 'paused']);
            return;
        }
        if ($checkSettings && is_file($dir . '/settings.json')) {
            [$cfg, $invalid] = readConfig($dir);
            if (!$invalid && (!$cfg['enabled'] || !$cfg['login'])) {
                loginSchedule($dir, false, false, false);
                recordLoginStatus(['state' => 'native']);
                return;
            }
        }
        recordLoginStatus(['state' => file_exists($dir . '/DISABLE') ? 'paused' : 'failed-render']);
    } finally {
        fclose($lock);
    }
}

const LOGINRECOVERY_READY = true;

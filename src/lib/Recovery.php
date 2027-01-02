<?php
declare(strict_types=1);

namespace CrimsonCore;

// The package builder enables this only for the standalone login runtime.
const LOGIN_COMPANION = false;
const DIRECTORY = '/boot/config/plugins/crimson-core';
const URL = '/plugins/crimson-core/';
const MAX_SETTINGS = 32768;

// Modules publish a completion marker after their last declaration. A broken
// optional file must neither leak partial output nor break a recovery POST.
function loadModule(string $name): bool
{
    static $loaded = [];
    if (isset($loaded[$name])) return $loaded[$name];
    $loaded[$name] = false;
    $path = __DIR__ . '/' . $name . '.php';
    if (!is_file($path) || is_link($path)) return false;
    ob_start();
    try {
        @require_once $path;
        return $loaded[$name] = defined(__NAMESPACE__ . '\\' . ($name === 'Theme' ? 'SETTINGS' : strtoupper($name)) . '_READY');
    } catch (\Throwable) {
        return false;
    } finally {
        ob_end_clean();
    }
}

function recoveryText(string $message): string
{
    return defined(__NAMESPACE__ . '\\LOCALE_READY') ? tr($message) : $message;
}

// No JS, editor or optional modules are needed to opt out.
function nativeRecoveryForm(string $token): void
{
    $token = htmlspecialchars($token, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    $label = htmlspecialchars(recoveryText('Restore native theme'), ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    echo '<form action="', URL, 'save.php" method="post">',
        '<input type="hidden" name="csrf_token" value="', $token, '">',
        '<input type="hidden" name="crimson_core_csrf" value="', $token, '">',
        '<input type="hidden" name="recovery" value="1">',
        '<button type="submit" name="action" value="restore">', $label, '</button></form>';
}

// Retain the exact original on flash before replacing unsupported settings.
// A failed read, copy or verification must leave the only good copy intact.
function backupInvalidConfig(string $file): bool
{
    if (is_link($file) || !is_file($file)) return false;
    $backup = $file . '.' . bin2hex(random_bytes(10)) . '.bak';
    $source = @fopen($file, 'rb');
    if (!$source) return false;
    $target = @fopen($backup, 'xb');
    if (!$target) {
        fclose($source);
        return false;
    }
    $size = @filesize($file);
    $ok = $size !== false && @stream_copy_to_stream($source, $target) === $size && @fflush($target);
    fclose($source);
    $closed = @fclose($target);
    $digest = $ok && $closed ? @hash_file('sha256', $backup) : false;
    if ($digest !== false && @hash_file('sha256', $file) === $digest) return true;
    @unlink($backup);
    return false;
}

// Stage and verify in the target directory before publishing by rename.
function stageDocument(string $dir, string $data, string $prefix = '.new-'): ?string
{
    $tmp = $dir . '/' . $prefix . bin2hex(random_bytes(10));
    $stream = @fopen($tmp, 'xb');
    if (!$stream) return null;
    $ok = @fwrite($stream, $data) === strlen($data) && @fflush($stream);
    if (@fclose($stream) && $ok && @file_get_contents($tmp) === $data) return $tmp;
    @unlink($tmp);
    return null;
}

function withSettingsLock(string $dir, callable $commit): bool
{
    if (is_link($dir) || (!is_dir($dir) && !@mkdir($dir, 0755, true) && !is_dir($dir))) {
        return false;
    }
    $file = $dir . '/settings.json';
    $lock = $dir . '/.settings.lock';
    if (is_link($file) || is_link($lock)) {
        return false;
    }
    $handle = @fopen($lock, 'c');
    if (!$handle) {
        return false;
    }
    try {
        if (!flock($handle, LOCK_EX)) {
            return false;
        }
        // A competing settings or upload write may have finished while we waited.
        clearstatcache(true);
        if (is_link($dir) || is_link($file)) return false;
        return $commit();
    } finally {
        fclose($handle);
    }
}

// The full validator is unavailable. Change only the activation bit in the
// latest document, keeping the exact bytes in a verified backup for repair.
function emergencyRestore(string $dir, bool &$loginWarning): bool
{
    return withSettingsLock($dir, static function () use ($dir, &$loginWarning): bool {
        $file = $dir . '/settings.json';
        if (file_exists($file)) {
            if (!is_file($file)) return false;
            $raw = @file_get_contents($file, false, null, 0, MAX_SETTINGS + 1);
            if ($raw === false) return false;
            $doc = strlen($raw) <= MAX_SETTINGS ? json_decode($raw, false, 8) : null;
            if (!is_object($doc) || ($doc->enabled ?? null) !== false) {
                if (!backupInvalidConfig($file)) return false;
                if (is_object($doc)) {
                    $doc->enabled = false;
                    $data = json_encode($doc, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
                }
                // Absent preferences use the native defaults. Never fabricate
                // an incomplete settings object when the document is unreadable.
                if (!isset($data) || strlen($data) > MAX_SETTINGS) {
                    if (!@unlink($file)) return false;
                } else {
                    $tmp = stageDocument($dir, $data);
                    if ($tmp === null) return false;
                    if (!@rename($tmp, $file)) {
                        @unlink($tmp);
                        return false;
                    }
                }
            }
        }
/* CC_COMBINED_ONLY */        try {
            if (!loadModule('LoginRecovery')) throw new \RuntimeException('Login cleanup unavailable');
            recoverLogin($dir, false, remove: true);
            recordLoginStatus(['state'=>'native']);
        } catch (\Throwable) {
            $loginWarning = true;
        }
/* CC_END_COMBINED */        return true;
    });
}

const RECOVERY_READY = true;

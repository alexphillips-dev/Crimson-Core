<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/lib/Theme.php';
header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');

function reply(int $code, string $message, array $conflicts = [], bool $loginWarning = false): never
{
    http_response_code($code);
    echo json_encode(['ok' => $code === 200, 'message' => $message, 'conflicts' => $conflicts,
                      'loginWarning' => $loginWarning]);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    reply(405, 'Use POST.');
}
if (session_status() !== PHP_SESSION_ACTIVE) {
    session_start(['read_and_close' => true]);
}
if (empty($_SESSION['unraid_user'])) {
    reply(403, 'Sign in to Unraid again.');
}
$state = @parse_ini_file('/var/local/emhttp/var.ini', false, INI_SCANNER_RAW) ?: [];
$token = $state['csrf_token'] ?? '';
// local_prepend.php consumes the native field. Verify the plugin copy independently.
$posted = $_POST['crimson_core_csrf'] ?? null;
if (!is_string($token) || $token === '' || !is_string($posted) || !hash_equals($token, $posted)) {
    reply(403, 'Your session changed. Refresh this page and try again.');
}
$action = $_POST['action'] ?? null;
if ($action === 'upload') {
    if (!function_exists(__NAMESPACE__ . '\\handleUpload')) reply(503, 'Reinstall Crimson Core to restore image uploads.');
    handleUpload();
}
if ($action === 'save') {
    $json = $_POST['settings'] ?? null;
    $config = is_string($json) && strlen($json) <= MAX_SETTINGS ? validate(json_decode($json, true, 8)) : null;
    if ($config === null) {
        reply(422, 'Invalid preferences. Reload before saving.');
    }
    if ($config['schedule'] === 'time' && $config['clockDay'] === $config['clockNight']) {
        reply(422, 'Choose different day and night start times.');
    }
    if ($config['enabled']) {
        $selected = [$config];
        if ($config['schedule'] !== 'off') {
            foreach (json_decode($config['profiles'], true) as $profile) {
                if (in_array($profile['id'], [$config['dayProfile'], $config['nightProfile']], true)) {
                    $selected[] = $profile['values'] + DEFAULTS;
                }
            }
        }
        foreach (['header'=>'art','login'=>'loginArt'] as $slot=>$field) {
            if ($slot === 'login' && !$config['login']) continue;
            if (in_array('upload', array_column($selected, $field), true)
                && (!function_exists(__NAMESPACE__ . '\\readImage') || !readImage($slot, DIRECTORY))) {
                reply(422, "Upload a valid $slot image first or select a built-in scene.");
            }
        }
    }
    $conflicts = themeConflicts();
    if ($config['enabled'] && $conflicts) {
        reply(409, 'Uninstall conflicting themes before enabling Crimson Core.', $conflicts);
    }
    $reason = bypass($state, []);
    if ($config['enabled'] && $reason !== '') {
        reply(409, $reason);
    }
    $revision = $_POST['revision'] ?? null;
    if (!is_string($revision) || !preg_match('/^[0-9a-f]{64}$/D', $revision)) {
        reply(409, 'Reload the settings page before saving.');
    }
    // Preserve the old preference only when the submitting form was locked.
    // A conflict that arrived mid-edit must never cancel an explicit opt-out.
    $keepEnabled = !$config['enabled'] && ($_POST['paused'] ?? '') === '1';
} elseif ($action !== 'restore') {
    reply(400, 'Unknown action.');
}
try {
    $ok = $action === 'restore' ? restoreNative() : storeConfig($config, keepEnabled: $keepEnabled, revision: $revision);
} catch (StaleConfig $e) {
    reply(409, 'Preferences changed in another tab. Reload before saving.');
} catch (\Throwable $e) {
    $ok = false;
}
if (!$ok) {
    reply(500, 'Could not write settings. Check the boot device and free space.');
}
$loginWarning = false;
try {
    if (missingAssets(['lib/Login.php'])) throw new \RuntimeException('Missing login helper');
    require_once __DIR__ . '/lib/Login.php';
    // The scheduler handles a changed, missing or failed job itself. A normal
    // appearance save must not reload the machine's unrelated cron entries.
    syncLogin(DIRECTORY, $state);
} catch (\Throwable $e) {
    // The preferences were committed. Reload the saved state and its revision
    // even when the optional login refresh could not complete.
    $loginWarning = true;
}
if ($action === 'restore' && ($_POST['recovery'] ?? '') === '1') {
    // The native recovery form still works if settings.js is missing.
    header('Location: /Settings/CrimsonCore' . ($loginWarning ? '?crimson-core-login=warning' : ''), true, 303);
    exit;
}
if ($loginWarning) {
    reply(200, 'Preferences saved, but login styling could not be refreshed.', loginWarning: true);
}
reply(200, 'Preferences saved.');

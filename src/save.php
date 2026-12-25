<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/lib/Theme.php';
header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');

function reply(int $code, string $message, array $conflicts = []): never
{
    http_response_code($code);
    echo json_encode(['ok' => $code === 200, 'message' => $message, 'conflicts' => $conflicts]);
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
if ($action === 'save') {
    $json = $_POST['settings'] ?? null;
    $config = is_string($json) && strlen($json) <= 4096 ? validate(json_decode($json, true, 8)) : null;
    if ($config === null) {
        reply(422, 'Invalid preferences. Reload before saving.');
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
    // A disabled switch does not express a new activation preference.
    $keepEnabled = !$config['enabled'] && ($conflicts || $reason !== '' || ($_POST['paused'] ?? '') === '1');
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
try {
    require_once __DIR__ . '/lib/Login.php';
    syncLogin(DIRECTORY, $state);
} catch (\Throwable $e) {
    reply(500, 'Preferences saved, but login styling could not be refreshed. Check the Unraid login layout and reinstall Crimson Core if needed.');
}
if ($action === 'restore' && ($_POST['recovery'] ?? '') === '1') {
    // The native recovery form still works if settings.js is missing.
    header('Location: /Settings/CrimsonCore', true, 303);
    exit;
}
reply(200, 'Preferences saved.');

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
$keepEnabled = false;
if ($action === 'restore') {
    [$config] = readConfig();
    $config['enabled'] = false;
} elseif ($action === 'save') {
    $json = $_POST['settings'] ?? null;
    $config = is_string($json) && strlen($json) <= 4096 ? validate(json_decode($json, true, 8)) : null;
    if ($config === null) {
        reply(422, 'Invalid preferences. Reload before saving.');
    }
    $conflicts = themeConflicts();
    if ($config['enabled'] && $conflicts) {
        reply(409, 'Uninstall conflicting themes before enabling Crimson Core.', $conflicts);
    }
    if ($config['enabled'] && ($reason = bypass($state, [])) !== '') {
        reply(409, $reason);
    }
    // A disabled switch does not express a new activation preference.
    $keepEnabled = !$config['enabled'] && ($_POST['paused'] ?? '') === '1';
} else {
    reply(400, 'Unknown action.');
}
try {
    if (!storeConfig($config, keepEnabled: $keepEnabled)) {
        reply(500, 'Could not write settings. Check the boot device and free space.');
    }
} catch (\Throwable $e) {
    reply(500, 'Could not write settings. Check the boot device and free space.');
}
reply(200, 'Preferences saved.');

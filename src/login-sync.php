<?php
declare(strict_types=1);

namespace CrimsonCore;

// Only Plugin Manager and the local scheduler invoke this file.
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
$zone = @readlink('/etc/localtime');
if ($zone && str_starts_with($zone, '/usr/share/zoneinfo/')) {
    date_default_timezone_set(substr($zone, 20));
}
$state = @parse_ini_file('/var/local/emhttp/var.ini', false, INI_SCANNER_RAW) ?: [];
$action = $argv[2] ?? '';
$installer = in_array($action, ['install', 'remove'], true);
try {
    require_once __DIR__ . '/lib/LoginRecovery.php';
    if ($action === 'remove') {
        recoverLogin($argv[1], true, true);
        exit;
    }
    // DIRECTORY may be unavailable if a dependency fails during bootstrap.
    loadLoginRenderer($argv[1] ?? '/boot/config/plugins/crimson-core', $installer);
    syncLogin($argv[1] ?? DIRECTORY, $state, installer: $installer);
} catch (\Throwable $e) {
    fwrite(STDERR, "Crimson Core could not refresh the login theme. Check the installation and login stylesheet.\n");
    exit(1);
}

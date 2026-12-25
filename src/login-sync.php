<?php
declare(strict_types=1);

namespace CrimsonCore;

// Only Plugin Manager and the local scheduler invoke this file.
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
require_once __DIR__ . '/lib/Login.php';
$zone = @readlink('/etc/localtime');
if ($zone && str_starts_with($zone, '/usr/share/zoneinfo/')) {
    date_default_timezone_set(substr($zone, 20));
}
$state = @parse_ini_file('/var/local/emhttp/var.ini', false, INI_SCANNER_RAW) ?: [];
try {
    $action = $argv[2] ?? '';
    syncLogin($argv[1] ?? DIRECTORY, $state, $action === 'remove',
        installer: in_array($action, ['install', 'remove'], true));
} catch (\Throwable $e) {
    fwrite(STDERR, "Crimson Core could not refresh the login theme. Check the installation and login stylesheet.\n");
    exit(1);
}

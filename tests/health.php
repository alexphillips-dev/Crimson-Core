<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\DEFAULTS;
use function CrimsonCore\{healthReport, installedBuild, readSnapshot, restoreNative, saveSnapshot, storeConfig};

require_once __DIR__ . '/../src/lib/Theme.php';
require_once __DIR__ . '/../src/lib/Health.php';

function check(bool $ok, string $message): void
{
    if (!$ok) throw new \RuntimeException($message);
}

$dir = sys_get_temp_dir() . '/cc-health-' . bin2hex(random_bytes(10));
try {
    $before = DEFAULTS;
    $after = array_replace(DEFAULTS, ['palette' => 'frost', 'compact' => true]);
    check(storeConfig($before, $dir), 'Save first appearance');
    check(readSnapshot($dir, 'previous') === null, 'No fabricated previous appearance');
    check(saveSnapshot($dir, 'applied', $before), 'Remember applied appearance');
    check(storeConfig($after, $dir), 'Edit appearance');
    check(readSnapshot($dir, 'previous') === $before && readSnapshot($dir, 'applied') === $before,
        'Saving does not claim a successful login sync');
    check(storeConfig($after, $dir) && readSnapshot($dir, 'previous') === $before,
        'No-op save preserves earlier snapshot');
    check(saveSnapshot($dir, 'applied', $after) && readSnapshot($dir, 'applied') === $after,
        'Remember last applied appearance independently');
    check(!saveSnapshot($dir, '../not-a-slot', $before), 'Only two snapshot slots');
    $backup = "$dir/settings.previous.json";
    file_put_contents($backup, '{"palette":"bad"}');
    check(readSnapshot($dir, 'previous') === null, 'Reject damaged snapshot');
    unlink($backup);
    symlink("$dir/settings.json", $backup);
    check(!storeConfig($before, $dir) && readSnapshot($dir, 'previous') === null,
        'Do not follow a redirected snapshot');
    check(restoreNative($dir), 'Emergency disable remains possible');

    $manifest = "$dir/test.plg";
    $raw = file_get_contents(__DIR__ . '/../crimson-core.plg', false, null, 0, 1024);
    file_put_contents($manifest, $raw);
    $metadata = installedBuild($manifest);
    check(in_array($metadata['channel'], ['main', 'dev'], true) && $metadata['version'] !== 'unknown',
        'Extract version and channel from plugin manifest');
    $report = healthReport(['csrf_token' => 'hidden-token', 'name' => 'hidden-server',
        'version' => 'hidden-version', 'address' => '192.168.1.33'], $dir);
    $json = json_encode($report, JSON_THROW_ON_ERROR);
    foreach (['hidden-', $dir, '192.168', 'profiles', 'csrf_token', 'image/png', 'settings.json'] as $private) {
        check(!str_contains($json, $private), 'Private data present in diagnostic report');
    }
    check($report['preferences'] === 'valid' && $report['settings']['enabled'] === false, 'Report saved state');
    echo "Health checks passed for recovery history, redirects, diagnostics and privacy.\n";
} finally {
    if (is_dir($dir)) {
        foreach (new \FilesystemIterator($dir) as $file) unlink($file->getPathname());
        rmdir($dir);
    }
}

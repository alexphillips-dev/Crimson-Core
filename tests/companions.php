<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\{COMPANION_LOCATIONS, COMPANION_LABELS, DEFAULTS, EXTENDED_SHEETS, NEW_INTEGRATIONS};
use function CrimsonCore\{decodeSettings, integrationCatalog, runtimeAssets};

require_once __DIR__ . '/../src/lib/Theme.php';
require_once __DIR__ . '/../src/lib/Companions.php';

function ensure(bool $ok, string $message): void
{
    if (!$ok) throw new \RuntimeException($message);
}

$old = array_diff_key(DEFAULTS, NEW_INTEGRATIONS);
$old['linkcompose'] = $old['integration'] = false;
ensure(decodeSettings(json_encode($old)) == $old + NEW_INTEGRATIONS, 'Lossless upgrade');
ensure(decodeSettings(json_encode($old + ['linkab'=>true])) === null, 'Reject a partial save');
ensure(count(COMPANION_LABELS) === 50 && array_keys(COMPANION_LABELS) === array_keys(COMPANION_LOCATIONS),
    'One registration per editor switch');
ensure(count(NEW_INTEGRATIONS) === 28 && !array_diff_key(NEW_INTEGRATIONS, array_merge(...array_values(EXTENDED_SHEETS))),
    'Every new preference must have a stylesheet');
$root = sys_get_temp_dir() . '/cc-plugins-' . bin2hex(random_bytes(8));
mkdir($root, 0700);
try {
    foreach (EXTENDED_SHEETS as $sheet => $features) {
        foreach ($features as $key => $pages) {
            foreach (COMPANION_LOCATIONS[$key] as $slug => $route) {
                $dir = "$root/$slug";
                mkdir($dir);
                $assets = static fn(array $patch, array $tasks) => runtimeAssets($patch + DEFAULTS, false, false, $tasks, $root);
                ensure(!in_array($sheet, $assets([], $pages)[0]), "Stale folder $slug");
                $marker = ['disk.activity'=>'DiskActivityColumn', 'ca.mover.tuning'=>'Mover.tuning',
                           'parity.check.tuning'=>'Parity.check.tuning', 'compose.manager'=>'Compose'][$slug] ?? basename($route);
                touch("$dir/$marker.page");
                try {
                    $entry = integrationCatalog($root, $root)[$key];
                    ensure($entry['installed'] && $entry['attention'] && $entry['url'] === $route, "Local detection $slug");
                    foreach ($pages as $page) {
                        [$css, , , , $active] = $assets([], [$page]);
                        ensure(isset($active[$key]) && count(array_keys($css, $sheet, true)) === 1, "$key on $page");
                    }
                    ensure(!in_array($sheet, $assets([], ['Users'])[0]), "Wrong task $key");
                    ensure(!in_array($sheet, $assets(['integration'=>false], $pages)[0]), "Master disabled $key");
                    ensure(!in_array($sheet, $assets([$key=>false], $pages)[0]), "Disabled $key");
                    ensure(in_array($sheet, $assets([$key=>false,'schedule'=>'time'], $pages)[0]), "Scheduled $key");
                } finally {
                    unlink("$dir/$marker.page");
                    rmdir($dir);
                }
            }
        }
    }
} finally {
    rmdir($root);
}
echo "PASS catalog schema, page ownership, opt-outs and scheduled appearances\n";

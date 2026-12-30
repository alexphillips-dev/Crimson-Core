<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\{COMPANION_LOCATIONS, COMPANION_LABELS, DEFAULTS, EXTENDED_SHEETS, NEW_INTEGRATIONS};
use function CrimsonCore\{decodeSettings, extraHead, integrationCatalog, runtimeAssets};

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
                $id = $slug === 'dynamix.cache.dirs' ? 'dlandon.cache.dirs' : $slug;
                $manifest = "$root/$id.plg";
                file_put_contents($manifest, '<PLUGIN version="2026.12.28"/>');
                try {
                    foreach (['missing','empty'] as $failure) {
                        if ($failure === 'empty') touch("$dir/$marker.page");
                        $entry = integrationCatalog($root, $root)[$key];
                        ensure(!$entry['installed'] && $entry['attention'] && $entry['status'] === 'Unverified'
                            && !$entry['url'], "$failure page for $slug");
                        ensure(!in_array($sheet, $assets([], $pages)[0]), "$failure runtime $slug");
                    }
                    file_put_contents("$dir/$marker.page", "Menu=Settings\n");
                    clearstatcache();
                    if ($slug === 'folderview.pro') {
                        ensure(!integrationCatalog($root, $root)[$key]['installed'], 'Missing Pro hook');
                        touch("$dir/$slug.Docker.page");
                        ensure(!in_array($sheet, $assets([], $pages)[0]), 'Empty Pro hook');
                        file_put_contents("$dir/$slug.Docker.page", "Menu=Docker\n");
                        clearstatcache();
                    }
                    if ($slug === 'compose.manager') {
                        $entry = integrationCatalog($root, $root)[$key];
                        ensure($entry['installed'] && $entry['attention'] && !$entry['url'], 'Missing Compose settings');
                        file_put_contents("$dir/compose.manager.settings.page", "Menu=Settings\n");
                    }
                    $entry = integrationCatalog($root, $root)[$key];
                    ensure($entry['installed'] && !$entry['attention'] && $entry['url'] === $route, "Registered $slug");
                    unlink($manifest);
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
                    if (is_file($manifest)) unlink($manifest);
                    foreach (glob("$dir/*.page") as $file) unlink($file);
                    rmdir($dir);
                }
            }
        }
    }
    // A stale preferred provider must not shadow a usable alternative.
    file_put_contents("$root/appdata.backup.plg", '<PLUGIN version="2026.01.01"/>');
    mkdir("$root/appdata.backup.beta");
    file_put_contents("$root/appdata.backup.beta/AB.Beta.Main.page", 'Menu=Settings');
    try {
        $entry = integrationCatalog($root, $root)['linkab'];
        ensure($entry['installed'] && $entry['url'] === '/Settings/AB.Beta.Main', 'Fallback to mounted edition');
    } finally {
        unlink("$root/appdata.backup.plg");
        unlink("$root/appdata.backup.beta/AB.Beta.Main.page");
        rmdir("$root/appdata.backup.beta");
    }

    // Scheduled profiles must share the same allowlist as the head attributes,
    // including the fallback profile when only one side has a saved look.
    $look = ['id'=>'1234567890abcdef','name'=>'Day','values'=>['linksv'=>false,'linkab'=>false]];
    foreach ([[], ['linksv'=>true]] as $mounted) {
        $cfg = ['schedule'=>'system','integration'=>(bool)$mounted,'dayProfile'=>$look['id'],
            'profiles'=>json_encode([$look])] + DEFAULTS;
        ob_start();
        extraHead($cfg, $root, $cfg, false, $mounted);
        $head = ob_get_clean();
        preg_match('~id="cc-schedule">(.*?)</script>~', $head, $match);
        $options = json_decode($match[1], true, 8, JSON_THROW_ON_ERROR);
        foreach (['dayProfile','nightProfile'] as $key) {
            $flags = array_intersect_key($options[$key], NEW_INTEGRATIONS);
            ensure($flags === ($mounted ? ['linksv'=>$key==='nightProfile'] : []), "Scoped flags for $key");
            ensure(!isset($options[$key]['loginArt']) && !isset($options[$key]['paletteName']), "Private settings for $key");
        }
    }
} finally {
    rmdir($root);
}
echo "PASS catalog schema, page ownership, opt-outs and scheduled appearances\n";

<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\DEFAULTS;
use function CrimsonCore\{artworkIssues, healthReport, installedBuild, readSnapshot, recoveryPoint, rememberApplied,
    restoreNative, saveSnapshot, storeConfig};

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
    touch($backup, 1700000000);
    [$preview, $label] = recoveryPoint($dir, 'previous');
    check(str_contains($label, date('Y-m-d H:i:s T', 1700000000)) && str_contains($label, 'Signal tower')
        && str_contains($label, 'Crimson') && !array_intersect(['enabled', 'profiles', 'dayProfile', 'schedule'], array_keys($preview)),
        'Recovery shows actual file time, palette and artwork and keeps current profile references');
    check(!rememberApplied($dir, $before) && readSnapshot($dir, 'applied') === $after,
        'A renderer using an old revision cannot overwrite the latest recovery point');
    $large = ['colors' => str_repeat(' ', \CrimsonCore\MAX_SETTINGS) . '{}'] + DEFAULTS;
    check(!storeConfig($large, $dir) && readSnapshot($dir, 'previous') === $before,
        'A rejected oversized save must not displace recovery history');
    $legacy = array_diff_key(DEFAULTS, \CrimsonCore\EXTRA_DEFAULTS + \CrimsonCore\INTEGRATION_DEFAULTS);
    file_put_contents($backup, json_encode($legacy));
    check(readSnapshot($dir, 'previous') === DEFAULTS && file_get_contents($backup) === json_encode($legacy),
        'Migrate previous stable copies without rewriting flash');
    foreach (['{', '{"enabled":true}', str_repeat(' ', \CrimsonCore\MAX_SETTINGS) . '{}',
              json_encode(['profiles' => '[{"name":"Broken"}]'] + DEFAULTS)] as $bad) {
        file_put_contents($backup, $bad);
        [$preview, $label] = recoveryPoint($dir, 'previous');
        check($preview === null && str_contains($label, 'Unreadable'), 'Explain malformed recovery copies');
    }
    $upload = ['art' => 'upload', 'loginArt' => 'upload'] + DEFAULTS;
    check(saveSnapshot($dir, 'previous', $upload), 'Store image references');
    check(recoveryPoint($dir, 'previous')[0] === null, 'Block recovery without referenced uploads');
    foreach (['header', 'login'] as $slot) {
        file_put_contents("$dir/$slot.image", 'damaged');
        check(recoveryPoint($dir, 'previous')[0] === null, 'Reject damaged image');
        copy(__DIR__ . '/../src/crimson-core.png', "$dir/$slot.image");
    }
    check(recoveryPoint($dir, 'previous')[0]['art'] === 'upload', 'Repaired uploads unlock preview');
    unlink("$dir/header.image");
    $id = 'ab12ab12ab12ab12';
    $night = ['schedule' => 'time', 'nightProfile' => $id,
        'profiles' => json_encode([['id' => $id, 'name' => 'Night', 'values' => ['art' => 'upload']]])] + DEFAULTS;
    check(artworkIssues($night, $dir) === ['uploaded header image'], 'Inspect scheduled artwork too');
    $look = ['id'=>$id,'name'=>'Night','values'=>['art'=>'upload','loginArt'=>'upload']];
    $device = ['schedule'=>'system', 'profiles'=>json_encode([$look])] + $night;
    file_put_contents("$dir/login.image",'damaged');
    check(artworkIssues($device, $dir) === ['uploaded header image'],
        'Ignore device-only profile login media when checking health');
    check(artworkIssues(['schedule'=>'time'] + $device, $dir) === ['uploaded header image','uploaded login image'],
        'Check both scheduled media slots when using the server clock');
    $paused = ['enabled'=>false, 'ambient'=>'upload', 'font'=>'font1'] + $device;
    check(!\CrimsonCore\usedUploads($paused) &&
        artworkIssues($paused, $dir) === ['uploaded header image','uploaded background image','Uploaded font'],
        'Report missing dormant media without protecting it against deletion');
    copy(__DIR__ . '/../src/crimson-core.png', "$dir/login.image");
    try {
        storeConfig($night, $dir);
        throw new \RuntimeException('Missing scheduled upload saved');
    } catch (\CrimsonCore\MissingUpload $error) {
        check($error->getMessage() === 'header', 'Identify the missing slot');
    }
    check(artworkIssues(['rotation' => 'daily', 'rotateLogin' => true] + DEFAULTS, $dir) === [],
        'Every built-in rotation scene can be restored');
    file_put_contents($backup, '{"palette":"bad"}');
    check(readSnapshot($dir, 'previous') === null, 'Reject damaged snapshot');
    unlink($backup);
    symlink("$dir/settings.json", $backup);
    check(!storeConfig($before, $dir) && readSnapshot($dir, 'previous') === null,
        'Do not follow a redirected snapshot');
    check(restoreNative($dir), 'Emergency disable remains possible');

    $safe = healthReport(['safeMode'=>'yes'], $dir);
    check($safe['bypassed'] && $safe['serverBypassed'] && !$safe['pageRecovery'] && !$safe['sessionPaused'],
        'Separate server-wide safe mode from the browser and page bypass');
    $manifest = "$dir/test.plg";
    $raw = file_get_contents(__DIR__ . '/../crimson-core.plg', false, null, 0, 1024);
    file_put_contents($manifest, $raw);
    $metadata = installedBuild($manifest);
    check(in_array($metadata['channel'], ['main', 'dev'], true) && $metadata['version'] !== 'unknown',
        'Extract version and channel from plugin manifest');
    $report = healthReport(['csrf_token' => 'hidden-token', 'name' => 'hidden-server',
        'version' => 'hidden-version', 'address' => '192.168.1.33'], $dir);
    foreach (['7.4.1', '7.4.2-rc.1.1', '7.4.2-rc1', '7.4.2-beta.2'] as $version) {
        check(healthReport(['version'=>$version], $dir)['unraid'] === $version, 'Keep recognized prerelease numbers');
    }
    foreach (['7.4.2-rc.1.secret', '7.4.2-beta.', '7.4.2-rc123456789', '7.4.2-rc.1.1.1', []] as $invalid) {
        check(healthReport(['version'=>$invalid], $dir)['unraid'] === 'unknown', 'Reject unexpected version metadata');
    }
    $job = "$dir/login.cron";
    file_put_contents($job, \CrimsonCore\LOGIN_JOB . "\r\n");
    check(healthReport([], $dir)['scheduleFile'], 'Recognize extra line endings consistently with the scheduler');
    file_put_contents($job, \CrimsonCore\LOGIN_JOB . str_repeat(' ', 512) . 'extra');
    check(!healthReport([], $dir)['scheduleFile'], 'Never classify a truncated prefix as a complete schedule');
    unlink($job);
    $providers = [];
    foreach (['folder.view'=>'1','folder.view2'=>'2','folder.view3'=>'3','folderview.pro'=>'Pro','folderview.plus'=>'Plus'] as $slug=>$edition) {
        mkdir("$dir/$slug");
        check(\CrimsonCore\folderProviders($dir) === $providers, 'Ignore empty plugin directories');
        file_put_contents("$dir/$slug/$slug.Docker.page", "Menu=Docker\n");
        check(\CrimsonCore\folderProviders($dir) === $providers, 'Ignore hook without launch page');
        $page = "$dir/$slug/FolderView" . ($edition === '1' ? '' : $edition) . '.page';
        touch($page);
        check(\CrimsonCore\folderProviders($dir) === $providers, 'Ignore empty launch page');
        file_put_contents($page, "Menu=Settings\n");
        clearstatcache();
        array_unshift($providers, $edition);
        check(\CrimsonCore\folderProviders($dir) === $providers, 'Prefer Plus then newest loaded legacy provider');
    }
    foreach (glob("$dir/folder*") as $folder) {
        foreach (glob("$folder/*.page") as $file) unlink($file);
        rmdir($folder);
    }
    $json = json_encode($report, JSON_THROW_ON_ERROR);
    foreach (['hidden-', $dir, '192.168', 'profiles', 'csrf_token', 'image/png', 'settings.json'] as $private) {
        check(!str_contains($json, $private), 'Private data present in diagnostic report');
    }
    check($report['preferences'] === 'valid' && $report['settings']['enabled'] === false, 'Report saved state');
    check($report['settings']['scheme'] === 'dark' && !isset($report['settings']['lightStart']) && !isset($report['settings']['darkStart']),
        'Diagnostics include only the appearance mode, never the schedule hours');
    check($report['settings']['performance']==='balanced' && $report['settings']['motionRate']==='auto',
        'Report the saved effects preset and artwork frame rate');
    check(array_intersect_key($report['settings'], \CrimsonCore\LOGIN_MOTION_DEFAULTS) === \CrimsonCore\LOGIN_MOTION_DEFAULTS,
        'Report the independent login controls without exporting any uploaded content');
    echo "Health checks passed for recovery history, redirects, diagnostics and privacy.\n";
} finally {
    if (is_dir($dir)) {
        foreach (new \FilesystemIterator($dir) as $file) unlink($file->getPathname());
        rmdir($dir);
    }
}

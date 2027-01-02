<?php
declare(strict_types=1);

namespace CrimsonCore;

if (PHP_SAPI !== 'cli' || $argc !== 3) {
    http_response_code(404);
    exit(1);
}
require_once __DIR__ . '/lib/Theme.php';
require_once __DIR__ . '/lib/Companion.php';

// The installer holds its runtime lock. Never edit the old preferences,
// schedule or upload. Retrying an interrupted copy cannot overwrite changes.
function combinedSettings(string $core): ?array
{
    if (is_link($core)) throw new \RuntimeException();
    foreach (['settings.json', 'settings.combined.json'] as $file) {
        $path = "$core/$file";
        if (is_link($path)) throw new \RuntimeException();
        if (!file_exists($path)) continue;
        $raw = is_file($path) ? @file_get_contents($path, false, null, 0, MAX_SETTINGS + 1) : false;
        $saved = decodeSettings($raw);
        if (!$saved) {
            echo "Crimson Core Login could not import the previous preferences. Login styling is off.\n";
            return NATIVE_DEFAULTS;
        }
        if (array_key_exists('login', json_decode($raw, true, 8))) return $saved;
    }
    return null;
}

function importLogin(array $saved): array
{
    $keys = LOGIN_DEFAULTS + array_flip([...SHARED_APPEARANCE, ...LOGIN_IMAGE,
        'rotateLogin','clockDay','clockNight','dayProfile','nightProfile']);
    $result = array_intersect_key($saved, $keys) + DEFAULTS;
    $result['enabled'] = $result['login'] = $saved['login'] && $saved['enabled'];
    if ($result['rotation'] === 'session') $result['rotation'] = 'off';
    if ($saved['schedule'] === 'time') {
        $profiles = [];
        foreach (json_decode($saved['profiles'], true) as $row) {
            if (!in_array($row['id'], [$saved['dayProfile'], $saved['nightProfile']], true)) continue;
            $row['values'] = (object)array_intersect_key($row['values'], $keys);
            $profiles[] = $row;
        }
        $result['schedule'] = 'time';
        $result['profiles'] = json_encode($profiles, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
    }
    return $result;
}

try {
    [, $core, $dir] = $argv;
    if (is_link($dir) || is_link("$dir/settings.json") || is_link("$dir/login.image")) throw new \RuntimeException();
    if (is_file("$dir/settings.json")) exit;
    if (!is_dir($dir) && !@mkdir($dir, 0755)) throw new \RuntimeException();
    $prior = combinedSettings($core);
    $cfg = $prior ? importLogin($prior) : DEFAULTS;
    if (is_file("$core/login.image") && !is_link("$core/login.image") && !file_exists("$dir/login.image")) {
        $image = readImage('login', $core);
        if ($image) changeImage('login', $image[1], $dir, '');
    }
    if (missingUpload($cfg, $dir)) {
        echo "The previous login image is unavailable. Select an image before enabling Login.\n";
        $cfg['login'] = $cfg['enabled'] = false;
    }
    if (!updateConfig($dir, static function (array $previous, bool $invalid) use ($cfg, $dir): array {
        if ($invalid || file_exists("$dir/settings.json")) throw new \RuntimeException();
        return $cfg;
    }, restoring: true)) throw new \RuntimeException();
} catch (\Throwable) {
    fwrite(STDERR, "Could not safely import login preferences. Check the boot device and retry.\n");
    exit(1);
}

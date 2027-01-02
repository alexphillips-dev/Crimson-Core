<?php
declare(strict_types=1);

namespace CrimsonCore;

// Sign-in owns activation, artwork, uploads and motion. Read only validated
// design inputs from an installed Core. No include from another plugin, no
// WebGUI assets on the login page and no dependency on installation order.
const SHARED_APPEARANCE = [
    'palette','custom','paletteAccent','colors','surface','tint','chroma',
    'holidays','region','holidaySkip','holidayMotion','reduce','motionRate','idleMotion',
    'scheme','lightStart','darkStart','rotation','rotationList',
];
const LOGIN_IMAGE = ['zoom','imageX','imageY','mobileX','mobileY','imageTint','imageMove'];
const LOGIN_EDITOR = [
    'rotateLogin','rotation','holidays','region','palette','custom','paletteAccent',
    'scheme','lightStart','darkStart','reduce','schedule', ...LOGIN_IMAGE,
];

function coreAppearance(string $dir): ?array
{
    $runtime = dirname(__DIR__, 2) . '/crimson-core';
    $core = dirname($dir) . '/crimson-core';
    if (is_link($runtime) || !is_file($runtime . '/.crimson-core') ||
        is_file($runtime . '/login-sync.php') || !is_file($core . '/settings.json')) return null;
    [$cfg, $invalid] = readConfig($core);
    return $invalid ? null : $cfg;
}

function companionTheme(array $config, string $dir, \DateTimeImmutable $date): array
{
    $core = coreAppearance($dir);
    // Imported timed login looks retain their original windows. Never let a
    // subsequent profile in the WebGUI silently change sign-in activation.
    $rotation = $config['rotation'];
    $config = effectiveTheme(['rotation'=>'off'] + $config, $dir, $date);
    $config['rotation'] = $rotation;
    if ($core !== null) {
        $core = effectiveTheme($core, dirname($dir) . '/crimson-core', $date);
        $config = array_intersect_key($core, array_flip(SHARED_APPEARANCE)) + $config;
        $config['ambient'] = $core['ambient'] === 'oled' ? 'oled' : 'off';
    }
    // Run timed rotation once, after the effective appearance is selected.
    return effectiveTheme(['schedule'=>'off'] + $config, $dir, $date);
}

function companionConflict(array $state): string
{
    if ($reason = bypass($state, [])) return $reason;
    if (is_file(dirname(__DIR__, 2) . '/crimson-core/login-sync.php')) {
        return 'Update the combined Crimson Core plugin before enabling the Login companion.';
    }
    return themeConflicts() ? 'A conflicting theme is installed. Remove it before enabling login styling.' : '';
}

function loginDraft(array $previous, mixed $json): ?array
{
    if (!is_string($json) || strlen($json) > MAX_SETTINGS) return null;
    $values = json_decode($json, true, 3);
    if (!is_array($values) || !is_bool($values['login'] ?? null) ||
        array_diff_key($values, LOGIN_DEFAULTS, array_flip(LOGIN_EDITOR))) return null;
    if (isset($values['rotation']) && $values['rotation'] === 'session') return null;
    if (isset($values['schedule']) && $values['schedule'] === 'system') return null;
    return validate(['enabled'=>$values['login']] + $values + $previous);
}

const COMPANION_READY = true;

<?php
declare(strict_types=1);

namespace CrimsonCore;

// Core owns the calendar, palette, framing and accessibility preferences.
// Read its saved preferences as data. The sign-in worker does not run Core.
const LOGIN_IMAGE = ['zoom','imageX','imageY','mobileX','mobileY','imageTint','imageMove'];
const SHARED_APPEARANCE = [
    'palette','custom','paletteAccent','colors','surface','tint','chroma',
    'holidays','region','holidaySkip','holidayMotion','reduce','motionRate','idleMotion',
    'scheme','lightStart','darkStart','rotation','rotationList', ...LOGIN_IMAGE,
];

function companionCoreInstalled(): bool
{
    return loadModule('LoginRecovery') && loginCoreInstalled();
}

function coreAppearance(string $dir): ?array
{
    $core = dirname($dir) . '/crimson-core';
    if (!companionCoreInstalled() || !is_file($core . '/settings.json')) return null;
    [$cfg, $invalid] = readConfig($core);
    return $invalid ? null : $cfg;
}

function companionTheme(array $config, string $dir, \DateTimeImmutable $date): array
{
    $core = coreAppearance($dir);
    if ($core === null) throw new \RuntimeException('Crimson Core preferences unavailable');
    // Imported timed login looks retain their original windows. Never let a
    // subsequent profile in the WebGUI silently change sign-in activation.
    $config = effectiveTheme(['rotation'=>'off'] + $config, $dir, $date);
    $rotation = $core['rotation'];
    $core = effectiveTheme(['rotation'=>'off'] + $core, dirname($dir) . '/crimson-core', $date);
    $core['rotation'] = $rotation;
    $config = array_intersect_key($core, array_flip(SHARED_APPEARANCE)) + $config;
    $config['ambient'] = $core['ambient'] === 'oled' ? 'oled' : 'off';
    // Run timed rotation once, after the effective appearance is selected.
    return effectiveTheme(['schedule'=>'off'] + $config, $dir, $date);
}

function companionConflict(array $state): string
{
    if ($reason = bypass($state, [])) return $reason;
    if (coreAppearance(DIRECTORY) === null) return 'Check the Crimson Core installation and settings first.';
    return themeConflicts() ? 'A conflicting theme is installed. Remove it before enabling login styling.' : '';
}

function loginDraft(array $previous, mixed $json): ?array
{
    if (!is_string($json) || strlen($json) > MAX_SETTINGS) return null;
    $values = json_decode($json, true, 3);
    // Only the imported-look switch may change the legacy schedule. Never
    // accept raw WebGUI schedule fields from an outdated or mixed editor.
    if (!is_array($values) || !is_bool($values['login'] ?? null) ||
        array_diff_key($values, LOGIN_DEFAULTS, ['rotateLogin'=>true, 'loginSchedule'=>true])) return null;
    if (array_key_exists('loginSchedule', $values)) {
        if (!is_bool($values['loginSchedule']) || $previous['profiles'] === '[]' ||
            (!$previous['dayProfile'] && !$previous['nightProfile'])) return null;
        $values['schedule'] = $values['loginSchedule'] ? 'time' : 'off';
        unset($values['loginSchedule']);
    }
    return validate(['enabled'=>$values['login']] + $values + $previous);
}

const COMPANION_READY = true;

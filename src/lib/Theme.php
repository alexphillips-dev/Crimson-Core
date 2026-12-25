<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/Conflicts.php';

const DIRECTORY = '/boot/config/plugins/crimson-core';
const URL = '/plugins/crimson-core/';
const ANIMATION_DEFAULTS = [
    'animated' => true, 'intensity' => 'subtle', 'speed' => 'normal', 'particles' => true,
];
const DESIGN_DEFAULTS = [
    'custom' => '#29b3fa', 'surface' => 'classic', 'apps' => 'enhanced',
    'heading' => 'inherit', 'numbers' => 'inherit', 'code' => 'mono',
    'size' => 'regular', 'weight' => 'regular', 'ambient' => 'off',
    'brightness' => 100, 'saturation' => 100, 'opacity' => 100, 'strength' => 100,
    'vignette' => false, 'halo' => false, 'effects' => true, 'reduce' => false,
];
const RANGES = ['brightness' => [50, 150], 'saturation' => [0, 200], 'opacity' => [0, 100], 'strength' => [0, 200]];
const DEFAULTS = [
    'enabled' => true,
    'palette' => 'crimson',
    'art' => 'tower',
    'wordmark' => false,
    'font' => 'mono',
    'compact' => false,
    'glow' => true,
    'scan' => true,
    'motion' => true,
    'integration' => true,
    'holidays' => false,
    ...ANIMATION_DEFAULTS,
    ...DESIGN_DEFAULTS,
];
// Only the installer opts a new server in. Older installs can have no saved file.
const NATIVE_DEFAULTS = [
    ...DEFAULTS,
    'enabled' => false, 'wordmark' => true, 'scan' => false, 'motion' => false, 'animated' => false,
];
const FONTS = [
    'mono' => 'Monospace', 'native' => 'Unraid default', 'oxanium' => 'Oxanium',
    'space-grotesk' => 'Space Grotesk', 'jetbrains-mono' => 'JetBrains Mono',
    'system' => 'System UI', 'serif' => 'Serif',
];
const ROLE_FONTS = ['inherit' => 'Match body'] + FONTS;
const CHOICES = [
    'surface' => ['classic' => 'Classic', 'modern' => 'Modern', 'glass' => 'Glass', 'terminal' => 'Terminal'],
    'apps' => ['classic' => 'Classic', 'enhanced' => 'Enhanced', 'glass' => 'Glass'],
    'size' => ['small' => '90%', 'regular' => '100%', 'large' => '110%', 'larger' => '120%'],
    'weight' => ['regular' => 'Regular', 'medium' => 'Medium', 'bold' => 'Bold'],
    'ambient' => ['off' => 'Plain', 'aurora' => 'Radial light', 'grid' => 'Technical grid',
        'grain' => 'Film grain', 'dust' => 'Floating particles', 'lines' => 'Scanlines',
        'shade' => 'Vignette', 'oled' => 'OLED black'],
    'intensity' => ['subtle' => 'Subtle', 'cinematic' => 'Cinematic', 'dynamic' => 'Dynamic'],
    'speed' => ['slow' => 'Slow', 'normal' => 'Normal', 'fast' => 'Fast'],
    'palette' => [
        'crimson' => 'Crimson', 'obsidian' => 'Obsidian', 'amber' => 'Amber',
        'emerald' => 'Emerald', 'teal' => 'Teal', 'cobalt' => 'Cobalt',
        'violet' => 'Violet', 'rose' => 'Rose', 'frost' => 'Frost', 'custom' => 'Custom',
    ],
    'art' => [
        'tower' => 'Signal tower', 'dial' => 'Socket 318', 'relay' => 'Relay array',
        'reactor' => 'Core reactor', 'orbit' => 'Deep orbit', 'horizon' => 'Red horizon',
        'none' => 'Use Custom banner',
    ],
    'font' => FONTS,
    'heading' => ROLE_FONTS, 'numbers' => ROLE_FONTS, 'code' => ROLE_FONTS,
];

/** Only accept complete typed documents. Fail closed on unknown keys or future schemas. */
function validate(mixed $candidate): ?array
{
    if (!is_array($candidate) || count($candidate) !== count(DEFAULTS)) {
        return null;
    }
    $out = [];
    foreach (DEFAULTS as $key => $default) {
        $value = $candidate[$key] ?? null;
        $valid = match (true) {
            $key === 'custom' => is_string($value) && preg_match('/^#[0-9a-fA-F]{6}$/D', $value),
            isset(RANGES[$key]) => is_int($value) && $value >= RANGES[$key][0] && $value <= RANGES[$key][1],
            isset(CHOICES[$key]) => is_string($value) && isset(CHOICES[$key][$value]),
            default => is_bool($value),
        };
        if (!$valid) {
            return null;
        }
        $out[$key] = $value;
    }
    return $out;
}

function readConfig(string $dir = DIRECTORY): array
{
    $file = $dir . '/settings.json';
    if (!file_exists($file)) {
        return [NATIVE_DEFAULTS, false];
    }
    $raw = is_file($file) && !is_link($file) ? @file_get_contents($file, false, null, 0, 4097) : false;
    $saved = is_string($raw) && strlen($raw) <= 4096 ? json_decode($raw, true, 8) : null;
    // Only migrate complete pre-animation schemas, in memory. Respect an old motion opt-out.
    if (is_array($saved) && !array_key_exists('holidays', $saved)) {
        if (!array_intersect_key($saved, ANIMATION_DEFAULTS)) {
            $saved += ['wordmark' => true, 'animated' => $saved['motion'] ?? false] + ANIMATION_DEFAULTS;
        }
        $saved['holidays'] = false;
    }
    // Only a complete prior schema can inherit the new design controls.
    if (is_array($saved) && !array_intersect_key($saved, DESIGN_DEFAULTS) && ($saved['palette'] ?? '') !== 'custom') {
        $saved += DESIGN_DEFAULTS;
    }
    $data = validate($saved);
    return [$data ?? NATIVE_DEFAULTS, $data === null];
}

function storeConfig(array $config, string $dir = DIRECTORY, bool $keepEnabled = false): bool
{
    $config = validate($config);
    if ($config === null || is_link($dir) || (!is_dir($dir) && !@mkdir($dir, 0755, true) && !is_dir($dir))) {
        return false;
    }
    $file = $dir . '/settings.json';
    $lock = $dir . '/.settings.lock';
    if (is_link($file) || is_link($lock)) {
        return false;
    }
    $handle = @fopen($lock, 'c');
    if (!$handle) {
        return false;
    }
    $tmp = null;
    try {
        if (!flock($handle, LOCK_EX)) {
            return false;
        }
        [$previous, $invalid] = readConfig($dir);
        if ($keepEnabled) {
            // A paused appearance edit cannot undo a concurrent Restore.
            $config['enabled'] = $previous['enabled'];
        }
        if (!$invalid && $previous === $config) {
            return true; // Avoid an unnecessary flash write.
        }
        $data = json_encode($config, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR) . "\n";
        $tmp = $dir . '/.new-' . bin2hex(random_bytes(10));
        $stream = @fopen($tmp, 'xb');
        if (!$stream) {
            $tmp = null;
            return false;
        }
        $ok = @fwrite($stream, $data) === strlen($data) && @fflush($stream);
        $closed = @fclose($stream);
        if (!$ok || !$closed || !@rename($tmp, $file)) {
            return false;
        }
        $tmp = null;
        return true;
    } finally {
        if ($tmp !== null) {
            @unlink($tmp);
        }
        fclose($handle);
    }
}

function bypass(array $state, array $query, string $dir = DIRECTORY): string
{
    if (in_array(strtolower((string)($state['safeMode'] ?? '')), ['yes', '1', 'true', 'on'], true)) {
        return 'Unraid Safe Mode is active.';
    }
    if (file_exists($dir . '/DISABLE')) {
        return 'The DISABLE file is present. Remove it to allow activation.';
    }
    if (($query['crimson-core'] ?? '') === 'off') {
        return 'This page is using the native theme for recovery.';
    }
    return '';
}

function asset(string $file): string
{
    $path = dirname(__DIR__) . '/' . $file;
    return URL . $file . '?v=' . (@filemtime($path) ?: 0) . '-' . (@filesize($path) ?: 0);
}

function calendarClock(): string
{
    // Unraid sets the PHP timezone from /etc/localtime in local_prepend.php.
    $zone = htmlspecialchars(date_default_timezone_get(), ENT_QUOTES, 'UTF-8');
    return ' data-zone="' . $zone . '" data-clock="' . (int)(microtime(true) * 1000) . '"';
}

function appearanceScript(?array $attributes = null): void
{
    $config = '';
    if ($attributes !== null) {
        $json = json_encode($attributes, JSON_HEX_TAG | JSON_HEX_AMP | JSON_THROW_ON_ERROR);
        $config = ' data-config="' . htmlspecialchars($json, ENT_QUOTES, 'UTF-8') . '"';
    }
    // Resolve the effective design in the head, before any page content.
    echo '<script id="crimson-core-start"', calendarClock(), $config,
        ' src="', asset('appearance.js'), '"></script>', "\n";
}

function sceneScript(): void
{
    echo '<script defer src="', asset('scenes.js'), '"></script>', "\n";
}

function head(array $state, array $query, string $dir = DIRECTORY, bool $appsPage = false, bool $settingsPage = false): void
{
    if (bypass($state, $query, $dir) !== '') {
        return;
    }
    [$config] = readConfig($dir);
    if (!$config['enabled'] || themeConflicts() || !is_readable(dirname(__DIR__) . '/appearance.js')) {
        return;
    }
    $css = ['tokens.css', 'theme.css', 'views.css'];
    if ($config['integration']) {
        $css[] = 'integration.css';
        if ($appsPage) {
            $css[] = 'apps.css';
        }
    }
    foreach ($css as $file) {
        if (!is_readable(dirname(__DIR__) . '/' . $file)) {
            return;
        }
    }
    $attributes = ['crimsonCore' => $config['palette'], 'crimsonCoreArt' => $config['art'], 'crimsonCoreFont' => $config['font']];
    $attributes['crimsonCoreIntensity'] = $config['intensity'];
    $attributes['crimsonCoreSpeed'] = $config['speed'];
    foreach (DESIGN_DEFAULTS as $name => $_) {
        $attributes['crimsonCore' . ucfirst($name)] = $config[$name];
    }
    foreach (['wordmark', 'compact', 'glow', 'scan', 'motion', 'animated', 'particles', 'holidays'] as $flag) {
        if ($config[$flag]) {
            $attributes['crimsonCore' . ucfirst($flag)] = 'on';
        }
    }
    foreach ($css as $file) {
        echo '<link rel="stylesheet" href="', asset($file), '">', "\n";
    }
    appearanceScript($attributes);
    if ($config['integration']) {
        echo '<script defer src="', asset('integration.js'), '"></script>', "\n";
    }
    // The settings preview can turn animation on without a navigation.
    if ($settingsPage || ($config['animated'] && !$config['reduce'] && ($config['art'] !== 'none' || $config['holidays']))) {
        sceneScript();
    }
}

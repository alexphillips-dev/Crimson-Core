<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/Recovery.php';

foreach (['Conflicts', 'Locale', 'Profiles', 'Integrations'] as $ccDependency) {
    if (!loadModule($ccDependency)) throw new \RuntimeException('Incomplete Crimson Core runtime');
}
unset($ccDependency);
loadModule('Calendar');
loadModule('AssetVersions');
loadModule('Uploads');

const ANIMATION_DEFAULTS = [
    'animated' => true, 'intensity' => 'subtle', 'speed' => 'normal', 'particles' => true,
];
const LOGIN_MOTION_DEFAULTS = [
/* CC_COMBINED_ONLY */    'loginRate' => 'auto', 'loginIntensity' => 'cinematic', 'loginIdle' => '300', 'loginHoliday' => 'follow',
    'loginEnvironment' => true, 'loginParticles' => true, 'loginLighting' => true,
    'loginReflections' => true, 'loginEvents' => true,
/* CC_END_COMBINED */];
const LOGIN_INTENSITIES = [
    'still'=>'Still', 'subtle'=>'Subtle', 'cinematic'=>'Cinematic', 'dynamic'=>'Dynamic', 'maximum'=>'Maximum',
];
const LOGIN_DEFAULTS = [
/* CC_COMBINED_ONLY */    'login' => true, 'loginArt' => 'tower', 'loginLayout' => 'left',
    'loginStyle' => 'glass', 'loginMotion' => true, 'loginDim' => 10,
    ...LOGIN_MOTION_DEFAULTS,
/* CC_END_COMBINED */];
const FINISH_DEFAULTS = [
    'edge' => 100, 'tint' => 100, 'chroma' => 100, 'shadow' => 'auto', 'density' => 'standard',
];
const WIDGET_DEFAULTS = [
    'graph' => 'gradient', 'widgetLine' => 'left', 'widgetAlerts' => true,
    'cpuWarm' => 70, 'cpuHot' => 90, 'ramWarm' => 75, 'ramHot' => 90,
];
const WORKLOAD_DEFAULTS = ['workloadIcons' => true, 'networkLabels' => true];
const DESIGN_DEFAULTS = [
    ...FINISH_DEFAULTS, ...WIDGET_DEFAULTS, ...WORKLOAD_DEFAULTS,
    'custom' => '#29b3fa', 'surface' => 'classic', 'apps' => 'enhanced',
    'heading' => 'inherit', 'numbers' => 'inherit', 'code' => 'mono',
    'size' => 'regular', 'weight' => 'regular', 'ambient' => 'off',
    'brightness' => 100, 'saturation' => 100, 'opacity' => 100, 'strength' => 100,
    'vignette' => false, 'halo' => false, 'effects' => true, 'reduce' => false,
];
const RANGES = [...EXTRA_RANGES, ...CAPACITY_RANGES, ...WIDGET_RANGES,
    'edge' => [0, 150], 'tint' => [0, 150], 'chroma' => [0, 150],
    'brightness' => [50, 150], 'saturation' => [0, 200],
    'opacity' => [0, 100], 'strength' => [0, 200],/* CC_COMBINED_ONLY */ 'loginDim' => [0, 75]/* CC_END_COMBINED */];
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
    ...LOGIN_DEFAULTS,
    ...INTEGRATION_DEFAULTS,
    ...EXTRA_DEFAULTS,
    ...TEMP_DEFAULTS,
    ...CAPACITY_DEFAULTS,
];
// Only the installer opts a new server in. Older installs can have no saved file.
const NATIVE_DEFAULTS = [
    ...DEFAULTS,
    'enabled' => false,/* CC_COMBINED_ONLY */ 'login' => false,/* CC_END_COMBINED */ 'wordmark' => true, 'scan' => false, 'motion' => false, 'animated' => false,
];
const FONT_ROLES = ['font','heading','numbers','code'];

// The first three upload slots predate the library. Keep their IDs valid in
// saved settings, profiles and snapshots even if an upload is temporarily missing.
function validFontId(string $id): bool
{
    return (bool)preg_match('/^font(?:[123]|-[0-9a-f]{32})$/D', $id);
}

const FONTS = [
    'inter' => 'Inter',
    'ibm-plex-sans' => 'IBM Plex Sans',
    'ibm-plex-mono' => 'IBM Plex Mono',
    'fira-code' => 'Fira Code',
    'rajdhani' => 'Rajdhani',
    'orbitron' => 'Orbitron',
    'source-sans-3' => 'Source Sans 3',
    'exo-2' => 'Exo 2',
    'mono' => 'Monospace', 'native' => 'Unraid default', 'oxanium' => 'Oxanium',
    'space-grotesk' => 'Space Grotesk', 'jetbrains-mono' => 'JetBrains Mono',
    'system' => 'System UI', 'serif' => 'Serif', 'device' => 'Device font',
];
const ROLE_FONTS = ['inherit' => 'Match body'] + FONTS;
const CHOICES = [
    ...EXTRA_CHOICES, ...INTEGRATION_CHOICES,
    'tempStyle'=>['spectrum'=>'Thermal spectrum','status'=>'Status only','accent'=>'Theme accent','native'=>'Native'],
    'tempLimits'=>['auto'=>'Unraid settings','custom'=>'Custom'],
    'capStyle'=>['slim'=>'Slim meters','numbers'=>'Numbers only','gradient'=>'Gradient meters',
        'minimal'=>'Minimal','native'=>'Native'],
    'capColor'=>['spectrum'=>'Capacity spectrum','status'=>'Status only','accent'=>'Theme accent'],
    'capLimits'=>['auto'=>'Unraid settings','custom'=>'Custom'],
/* CC_COMBINED_ONLY */    'loginArt' => ['tower' => 'Signal lake', 'relay' => 'Lunar relay', 'orbit' => 'Deep orbit',
        'reactor' => 'Core reactor', 'horizon' => 'Neon horizon', 'dial' => 'Socket 318', ...NEW_ART, 'upload'=>'Uploaded login background'],
    'loginStyle' => ['glass' => 'Smoked glass', 'solid' => 'Solid', 'terminal' => 'Terminal'],
    'loginLayout' => ['left' => 'Left', 'center' => 'Center', 'right' => 'Right'],
    'loginRate' => EXTRA_CHOICES['motionRate'] + ['follow'=>'Follow WebGUI'],
    'loginIntensity' => LOGIN_INTENSITIES,
    'loginIdle' => EXTRA_CHOICES['idleMotion'] + ['follow'=>'Follow WebGUI'],
    'loginHoliday' => ['follow'=>'Follow login intensity'] + LOGIN_INTENSITIES,
/* CC_END_COMBINED */    'surface' => ['classic' => 'Classic', 'modern' => 'Modern', 'glass' => 'Glass', 'terminal' => 'Terminal',
        'carbon' => 'Carbon', 'midnight' => 'Midnight', 'minimal' => 'Minimal',
        'industrial' => 'Industrial', 'oled' => 'OLED', 'frosted' => 'Frosted'],
    'graph' => ['classic' => 'Classic', 'minimal' => 'Minimal', 'gradient' => 'Gradient', 'mono' => 'Monochrome'],
    'widgetLine' => ['left' => 'Left', 'top' => 'Top', 'bottom' => 'Bottom', 'none' => 'None'],
    'shadow' => ['auto' => 'Match surface', 'none' => 'None', 'subtle' => 'Subtle', 'standard' => 'Standard', 'strong' => 'Strong'],
    'density' => ['standard' => 'Standard', 'comfortable' => 'Comfortable', 'dense' => 'Dense'],
    'apps' => ['enhanced'=>'Enhanced', 'compact'=>'Compact', 'glass'=>'Glass',
        'minimal'=>'Minimal', 'terminal'=>'Terminal', 'native'=>'Native'],
    'size' => ['small' => '90%', 'regular' => '100%', 'large' => '110%', 'larger' => '120%'],
    'weight' => ['regular' => 'Regular', 'medium' => 'Medium', 'bold' => 'Bold'],
    'ambient' => ['off' => 'Plain', 'match' => 'Match selected artwork', 'aurora' => 'Radial light', 'grid' => 'Technical grid',
        'grain' => 'Film grain', 'dust' => 'Floating particles', 'lines' => 'Scanlines',
        'shade' => 'Vignette', 'oled' => 'OLED black', 'blueprint'=>'Blueprint', 'circuit'=>'Circuit board',
        'terrain'=>'Topography', 'hex'=>'Hexagons', 'carbon'=>'Carbon fiber', 'stars'=>'Starfield',
        'mesh'=>'Gradient mesh', 'rain'=>'Data rain','upload'=>'Uploaded background'],
    'intensity' => ['subtle' => 'Subtle', 'cinematic' => 'Cinematic', 'dynamic' => 'Dynamic'],
    'speed' => ['slow' => 'Slow', 'normal' => 'Normal', 'fast' => 'Fast'],
    'palette' => [
        'crimson' => 'Crimson', 'obsidian' => 'Obsidian', 'amber' => 'Amber',
        'emerald' => 'Emerald', 'teal' => 'Teal', 'cobalt' => 'Cobalt',
        'violet' => 'Violet', 'rose' => 'Rose', 'frost' => 'Frost', 'custom' => 'Custom', 'named'=>'My palette',
    ],
    'art' => [
        'tower' => 'Signal tower', 'dial' => 'Socket 318', 'relay' => 'Relay array',
        'reactor' => 'Core reactor', 'orbit' => 'Deep orbit', 'horizon' => 'Red horizon',
        ...NEW_ART, 'none' => 'Use Custom banner', 'upload'=>'Uploaded header',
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
    // Classic retained CA's original layout. Keep that choice on upgrade.
    if (($candidate['apps'] ?? null) === 'classic') $candidate['apps'] = 'native';
    $out = [];
    foreach (DEFAULTS as $key => $default) {
        $value = $candidate[$key] ?? null;
        $valid = match (true) {
            $key === 'custom' => is_string($value) && preg_match('/^#[0-9a-fA-F]{6}$/D', $value),
            isset(TEMP_DEFAULTS[$key]) && is_int($default) => is_int($value) && $value >= 1 && $value <= 150,
            isset(RANGES[$key]) => is_int($value) && $value >= RANGES[$key][0] && $value <= RANGES[$key][1],
            isset(CHOICES[$key]) => is_string($value) && (isset(CHOICES[$key][$value])
                || (in_array($key, FONT_ROLES, true) && validFontId($value))),
            isset(EXTRA_DEFAULTS[$key]) && is_string($default) => validExtra($key, $value),
            default => is_bool($value),
        };
        if (!$valid) {
            return null;
        }
        $out[$key] = $value;
    }
    if ($out['capWarn'] >= $out['capCrit']) return null;
    if ($out['cpuWarm'] >= $out['cpuHot'] || $out['ramWarm'] >= $out['ramHot']) return null;
    foreach (TEMP_SENSORS as $sensor => $_) {
        if ($out[$sensor.'Warn'] >= $out[$sensor.'Crit']) return null;
    }
    if ($out['scheme'] === 'time' && $out['lightStart'] === $out['darkStart']) return null;
    if ($out['schedule'] !== 'off') {
        $ids = array_column(json_decode($out['profiles'], true), 'id');
        foreach (['dayProfile', 'nightProfile'] as $key) {
            if ($out[$key] !== '' && !in_array($out[$key], $ids, true)) return null;
        }
    }
    return $out;
}

// Share one validated snapshot between the head, editor and health panel.
// Saves, recovery and CLI tools always call readConfig afresh.
function pageConfig(string $dir): array
{
    static $snapshots = [];
    if (PHP_SAPI === 'cli') return readConfig($dir);
    return $snapshots[$dir] ??= readConfig($dir);
}

function readConfig(string $dir = DIRECTORY): array
{
    $file = $dir . '/settings.json';
    if (is_link($dir) || is_link($file)) {
        return [NATIVE_DEFAULTS, true];
    }
    if (!file_exists($file)) {
        return [NATIVE_DEFAULTS, false];
    }
    $raw = is_file($file) ? @file_get_contents($file, false, null, 0, MAX_SETTINGS + 1) : false;
    $data = decodeSettings($raw);
    return [$data ?? NATIVE_DEFAULTS, $data === null];
}

// Stored settings and recovery copies share the same bounded, read-only migrations.
function decodeSettings(string|false $raw, bool $recover = false): ?array
{
    $saved = is_string($raw) && strlen($raw) <= MAX_SETTINGS ? json_decode($raw, true, 8) : null;
    if (is_array($saved) && !LOGIN_DEFAULTS) {
        // The installer saved the original document for later opt-in.
        // Drop only fields owned by the retired combined package. Never
        // expose old login designs in WebGUI exports or saved profiles.
        $legacy = array_flip(['login','loginArt','loginLayout','loginStyle','loginMotion','loginDim',
            'loginRate','loginIntensity','loginIdle','loginHoliday','loginEnvironment','loginParticles',
            'loginLighting','loginReflections','loginEvents','rotateLogin']);
        $saved = array_diff_key($saved, $legacy);
        if (is_string($saved['profiles'] ?? null) && strlen($saved['profiles']) <= 18000) {
            $rows = json_decode($saved['profiles'], false, 5);
            $changed = false;
            if (is_array($rows)) foreach ($rows as $row) {
                if (!is_object($row->values ?? null)) continue;
                foreach ($legacy as $key=>$_) if (property_exists($row->values, $key)) {
                    unset($row->values->$key);
                    $changed = true;
                }
            }
            if ($changed) $saved['profiles'] = settingsDocument($rows);
        }
    }
    if ($recover && is_array($saved)) {
        // Explicit native recovery can salvage a previous schema or a
        // malformed schedule. Never apply these repairs during normal reads.
        $saved = array_intersect_key($saved, DEFAULTS);
        $saved['enabled'] = false;
        if (($saved['schedule'] ?? '') === 'time' && ($saved['clockDay'] ?? '') === ($saved['clockNight'] ?? '')) {
            $saved['schedule'] = 'off';
        }
        if (($saved['scheme'] ?? '') === 'time' && ($saved['lightStart'] ?? '') === ($saved['darkStart'] ?? '')) {
            $saved['scheme'] = 'dark';
        }
    }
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
    // The companion can read a WebGUI-only document without making a
    // partial or future settings schema valid.
    if (is_array($saved) && !array_intersect_key($saved, LOGIN_DEFAULTS)
        && array_key_exists('rotation', $saved) && isset(EXTRA_DEFAULTS['rotateLogin'])) {
        $saved += ['rotateLogin'=>false];
    }
    // Upgrades from before login theming keep the native sign-in page.
    if (is_array($saved) && !array_intersect_key($saved, LOGIN_DEFAULTS)) {
        $saved += array_intersect_key(NATIVE_DEFAULTS, LOGIN_DEFAULTS);
    } elseif (is_array($saved) && !array_intersect_key($saved, LOGIN_MOTION_DEFAULTS)) {
        // Older login designs shared the WebGUI rate and pause. Preserve both
        // dependencies without rewriting settings, snapshots or scheduled looks.
        $saved += ['loginRate'=>'follow','loginIdle'=>'follow'] + LOGIN_MOTION_DEFAULTS;
    }
    if (is_array($saved) && !array_intersect_key($saved, EXTRA_DEFAULTS + INTEGRATION_DEFAULTS)) {
        $saved += EXTRA_DEFAULTS + INTEGRATION_DEFAULTS;
    }
    if (is_array($saved) && !array_intersect_key($saved, NEW_INTEGRATIONS)) $saved += NEW_INTEGRATIONS;
    if (is_array($saved) && !array_intersect_key($saved, TEMP_DEFAULTS)) $saved += TEMP_DEFAULTS;
    if (is_array($saved) && !array_intersect_key($saved, CAPACITY_DEFAULTS)) $saved += CAPACITY_DEFAULTS;
    if (is_array($saved) && !array_intersect_key($saved, FINISH_DEFAULTS)) $saved += FINISH_DEFAULTS;
    if (is_array($saved) && !array_intersect_key($saved, WIDGET_DEFAULTS)) $saved += WIDGET_DEFAULTS;
    if (is_array($saved) && !array_intersect_key($saved, WORKLOAD_DEFAULTS)) $saved += WORKLOAD_DEFAULTS;
    if (is_array($saved) && !array_intersect_key($saved, SCHEME_DEFAULTS)) $saved += SCHEME_DEFAULTS;
    if (is_array($saved) && ($saved['palette'] ?? '') !== 'named' && !array_intersect_key($saved, NAMED_PALETTE)) {
        $saved += NAMED_PALETTE;
    }
    // Fill only preferences added since the last schema. Preserve explicit values for strict validation.
    if (is_array($saved)) $saved += ['deviceFont' => DEFAULTS['deviceFont'], 'idleMotion' => DEFAULTS['idleMotion'], 'motionRate'=>legacyMotionRate($saved),
        'linkdisklocation' => DEFAULTS['linkdisklocation'], 'panelSearch' => DEFAULTS['panelSearch']];
    if (is_array($saved) && ($saved['schedule'] ?? '') === 'time'
        && ($saved['clockDay'] ?? '') === ($saved['clockNight'] ?? '')) return null;
    return validate($saved);
}

// Hash the canonical snapshot before the panel masks a blocked enable switch.
// This avoids relying on timestamp precision or writing a revision to flash.
function configRevision(array $config, bool $invalid, string $dir = DIRECTORY): string
{
    // Different malformed or newer documents all fall back to NATIVE_DEFAULTS.
    // Include the original bytes to reject a stale repair after a restore.
    if ($invalid) {
        $file = $dir . '/settings.json';
        if (!is_link($dir) && !is_link($file) && is_file($file)) {
            $config['invalidDocument'] = @hash_file('sha256', $file);
        }
    }
    return hash('sha256', json_encode([$config, $invalid], JSON_THROW_ON_ERROR));
}

/* CC_COMBINED_ONLY */function loginStatus(): array
{
    // Runtime swaps clear the RAM cache. A failed schedule can be detected
    // from the next Settings visit, without depending on a query parameter.
    $file = dirname(__DIR__) . '/.login-status';
    if (!is_file($file) || is_link($file)) return [];
    $value = json_decode((string)@file_get_contents($file, false, null, 0, 1024), true, 4);
    return is_array($value) && is_string($value['state'] ?? null) ? $value : [];
}

/* CC_END_COMBINED */// Health is optional. Missing, empty and partially deployed copies must never
// prevent the settings writer or login worker from restoring native styles.
function loadHealth(): bool
{
    return loadModule('Health');
}

final class StaleConfig extends \RuntimeException {}
final class StaleImage extends \RuntimeException {}
const CAPACITY_MESSAGE = 'Settings exceed the storage limit. Remove a profile or reduce holiday selections.';

function settingsDocument(array $config): string
{
    // Match the browser's compact UTF-8 settings, including nested profile strings.
    return json_encode($config, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_LINE_TERMINATORS);
}

function settingsFit(array $config): bool
{
    // Leave room to change true to false during native recovery.
    return strlen(settingsDocument($config)) <= MAX_SETTINGS - (int)$config['enabled'];
}

function storeConfig(array $config, string $dir = DIRECTORY, bool $keepEnabled = false, ?string $revision = null,
                     ?array $images = null, ?string &$savedRevision = null): bool
{
    return updateConfig($dir, static function (array $previous, bool $invalid) use ($config, $keepEnabled, $revision, $dir, $images, &$savedRevision): array {
        if ($revision !== null && ((LOGIN_COMPANION && !is_file($dir . '/settings.json'))
            || $revision !== configRevision($previous, $invalid, $dir))) {
            throw new StaleConfig();
        }
        if ($keepEnabled) {
            $config['enabled'] = $previous['enabled'];
        }
        $savedRevision = configRevision($config, false, $dir);
        // Settings and uploads share this lock. Only new references to mutable
        // slots require preview confirmation, including newly scheduled looks.
        if ($images !== null && function_exists(__NAMESPACE__ . '\\imageRevision')) {
            $added = array_diff_key(usedUploads($config), usedUploads($previous));
            foreach (IMAGE_SLOTS as $slot) {
                if (!isset($added[$slot])) continue;
                $actual = imageRevision($slot, $dir);
                if ($actual !== '' && ($images[$slot] ?? null) !== $actual) throw new StaleImage();
            }
        }
        return $config;
    });
}

function restoreNative(string $dir = DIRECTORY): bool
{
    // Recovery must work from an old tab without undoing newer appearance edits.
    return updateConfig($dir, static function (array $previous, bool $invalid) use ($dir): array {
        if ($invalid && is_file($dir . '/settings.json')) {
            $raw = @file_get_contents($dir . '/settings.json', false, null, 0, MAX_SETTINGS + 1);
            $previous = decodeSettings($raw, recover: true) ?? $previous;
        }
        return ['enabled' => false] + $previous;
    }, restoring: true);
}

function updateConfig(string $dir, callable $update, bool $restoring = false): bool
{
    $file = $dir . '/settings.json';
    return withSettingsLock($dir, static function () use ($dir, $file, $update, $restoring): bool {
        $tmp = $pending = null;
        try {
            [$previous, $invalid] = readConfig($dir);
            $config = validate($update($previous, $invalid));
            if ($config === null || ($config['schedule'] === 'time' && $config['clockDay'] === $config['clockNight'])) {
                return false;
            }
            if ($config['enabled'] && ($slot = missingUpload($config, $dir)) !== null) {
                throw new MissingUpload($slot);
            }
            // A missing document reads as native defaults. An explicit save
            // must still publish it so Login can read the saved Core state.
            if (!$invalid && $previous === $config && is_file($file)) {
                return true; // Avoid an unnecessary flash write.
            }
            $data = settingsDocument($config);
            if (strlen($data) > MAX_SETTINGS - (int)$config['enabled']) {
                if (!$restoring) return false;
                // A previous schema can fit on disk but exceed the limit after
                // migration. Use the verified backup path before falling back.
                $invalid = true;
                $data = json_encode(NATIVE_DEFAULTS, JSON_THROW_ON_ERROR);
            }
            if (strlen($data) < MAX_SETTINGS) $data .= "\n";
            $tmp = stageDocument($dir, $data);
            if ($tmp === null) return false;
            // The original can fit on flash while the migrated snapshot no longer
            // fits. Keep the exact source instead of rejecting a smaller edit.
            $needsBackup = $invalid || strlen(settingsDocument($previous)) > MAX_SETTINGS;
            if (!$needsBackup && is_file($file) && loadHealth()) {
                try {
                    if (!stageSnapshot($dir, 'previous', $previous, $pending) && $config['enabled']) return false;
                } catch (\Throwable $failure) {
                    if ($config['enabled']) throw $failure;
                }
            }
            if (($needsBackup && !backupInvalidConfig($file)) || !@rename($tmp, $file)) return false;
            $tmp = null;
            // Only rotate recovery history after the active settings commit. If
            // flash refuses this second rename, retain both the old snapshot and
            // the verified fallback. The active revision has already changed.
            if ($pending !== null) {
                if (!@rename($pending, "$dir/settings.previous.json")) {
                    error_log('Crimson Core kept the preceding settings in a .previous- backup.');
                }
                $pending = null;
            }
            return true;
        } finally {
            if ($pending !== null) @unlink($pending);
            if ($tmp !== null) {
                @unlink($tmp);
            }
        }
    });
}

// Browser-only recovery never participates in login sync or server preferences.
function sessionPaused(): bool
{
    return !empty($_SESSION['unraid_user']) && ($_SESSION['crimson_core_paused'] ?? false) === true;
}

function pageRecovery(array $query): bool
{
    return ($query['crimson-core'] ?? '') === 'off';
}

function bypass(array $state, array $query, string $dir = DIRECTORY): string
{
    if (in_array(strtolower((string)($state['safeMode'] ?? '')), ['yes', '1', 'true', 'on'], true)) {
        return 'Unraid Safe Mode is active.';
    }
    if (file_exists($dir . '/DISABLE')) {
        return 'The DISABLE file is present. Remove it to allow activation.';
    }
    if (pageRecovery($query)) {
        return 'This page is using the native theme for recovery.';
    }
    return '';
}

function asset(string $file): string
{
    if (defined(__NAMESPACE__ . '\\ASSET_VERSIONS') && isset(ASSET_VERSIONS[$file])) {
        return URL . $file . '?v=' . ASSET_VERSIONS[$file];
    }
    $path = dirname(__DIR__) . '/' . $file;
    return URL . $file . '?v=' . (@filemtime($path) ?: 0) . '-' . (@filesize($path) ?: 0);
}

function calendarClock(\DateTimeImmutable $now): string
{
    // Unraid sets the PHP timezone from /etc/localtime in local_prepend.php.
    $zone = htmlspecialchars(date_default_timezone_get(), ENT_QUOTES, 'UTF-8');
    $today = $now->setTime(0, 0);
    return ' data-zone="' . $zone . '" data-clock="' . $now->format('Uv') .
        '" data-day="' . $today->format('Y-m-d') . '" data-day-start="' . $today->format('Uv') .
        '" data-midnight="' . $today->modify('tomorrow')->format('Uv') . '"';
}

function appearanceScript(?array $attributes = null, bool $base = false, string $listTarget = '', bool $scenes = false,
                          ?\DateTimeImmutable $now = null, string $calendarRegion = 'us', string $calendarSkip = ''): void
{
    $now ??= new \DateTimeImmutable();
    $config = '';
    if ($attributes !== null) {
        // Single quotes avoid HTML entity expansion of every JSON key and value.
        $json = json_encode($attributes, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_THROW_ON_ERROR);
        $config = " data-config='" . $json . "'";
        if (isset($attributes['crimsonCoreHolidays'])) {
            // Use the same server calendar as login. Include the full controller
            // the day before a holiday so midnight never waits for a download.
            $options = ['region' => $attributes['crimsonCoreRegion'], 'holidaySkip' => $attributes['crimsonCoreHolidaySkip']];
            $calendarScenes = [loginHoliday($now, $options), loginHoliday($now->modify('tomorrow'), $options)];
            $base = $base && !array_filter($calendarScenes);
            if ($base) $config .= ' data-calendar-src="' . asset('appearance.js') . '"';
        }
    }
    if ($attributes === null || isset($attributes['crimsonCoreHolidays']) || isset($attributes['crimsonCoreEditor'])) {
        $plan = activeCalendar($attributes['crimsonCoreRegion'] ?? $calendarRegion, $attributes['crimsonCoreHolidaySkip'] ?? $calendarSkip);
        if ($plan) $config .= " data-calendar='" . json_encode($plan, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_THROW_ON_ERROR) . "'";
    }
    if ($listTarget !== '') {
        $waits = $listTarget === 'docker_list'
            ? [tr('Loading containers…'), tr('Still loading containers…'), tr('Waiting for Unraid to finish loading the container list.')]
            : [tr('Loading virtual machines…'), tr('Still loading virtual machines…'), tr('Waiting for Unraid to finish loading the VM list.')];
        $config .= ' data-waits="' . htmlspecialchars(json_encode($waits, JSON_UNESCAPED_UNICODE), ENT_QUOTES, 'UTF-8') . '"';
        $config .= ' data-list-target="' . htmlspecialchars($listTarget, ENT_QUOTES, 'UTF-8') . '"';
        if ($scenes) $config .= ' data-scenes="' . asset('scenes.js') . '"';
    }
    $opening = match (uiLocale()) {
        'es' => 'Abriendo',
        'zh-CN' => '正在打开',
        default => '',
    };
    if ($opening !== '') $config .= ' data-opening="' . $opening . '"';
    if ($attributes === null || isset($attributes['crimsonCoreEditor']) || ($attributes['crimsonCoreScheme'] ?? '') === 'time') {
        $config .= ' data-utc-offset="' . ($now->getOffset() * 1000) . '"';
    }
    $switch = $attributes === null ? '' : quickScheme();
    if ($attributes !== null) {
        $labels = [tr('Appearance in this browser'), tr('Resume saved appearance'), tr('Light'), tr('Dark'), tr('Follow system')];
        $config .= ' data-quick="' . $switch . '" data-schemes="' . htmlspecialchars(json_encode($labels, JSON_UNESCAPED_UNICODE), ENT_QUOTES, 'UTF-8') . '"';
    }
    // The editor can switch modes in place. Fixed dark pages skip this request.
    if (($switch || $attributes === null || isset($attributes['crimsonCoreEditor']) || ($attributes['crimsonCoreScheme'] ?? 'dark') !== 'dark')
        && !missingAssets(['light.js'])) {
        echo '<script fetchpriority="high" src="', asset('light.js'), '"></script>', "\n";
    } elseif ($attributes !== null && !$switch && ($attributes['crimsonCoreScheme'] ?? 'dark') === 'dark') {
        // A different tab may enable the switch after this page has loaded.
        $config .= ' data-mode-url="' . asset('light.js') . '" data-mode-style="' . asset('artwork.css') . '"';
    }
    // Keep the first still frame and live animation on the same composition.
    // A day of lead time lets open tabs cross midnight without a network stall.
    if (isset($calendarScenes) || $attributes === null || isset($attributes['crimsonCoreEditor'])) {
        $config .= ' data-festivals="' . asset('festivals.js') . '"';
        if (array_filter($calendarScenes ?? [])) {
            echo '<script fetchpriority="high" src="', asset('festivals.js'), '"></script>', "\n";
        }
    }
    // Resolve the effective design in the head, before any page content.
    echo '<script id="crimson-core-start" fetchpriority="high"', calendarClock($now), $config,
        ' src="', asset($base ? 'appearance-base.js' : 'appearance.js'), '"></script>', "\n";
}

function sceneScript(): void
{
    echo '<script defer fetchpriority="low" src="', asset('scenes.js'), '"></script>', "\n";
}

// Match task names and mounted .page names. Generic panels, meters, tokens and
// dialogs stay in views.css because arbitrary plugin pages can render them.
const VIEW_SHEETS = [
    'views-dashboard.css' => ['Dashboard', 'DashStats'],
    'views-lists.css' => ['Docker', 'DockerContainers', 'VMs', 'VMMachines'],
    'views-tools.css' => ['Syslog', 'Processes', 'Diagnostics', 'Vars'],
    'views-editors.css' => ['AddVM', 'UpdateVM', 'AddContainer', 'UpdateContainer'],
    'views-devices.css' => ['Main', 'ArrayOperation', 'ArrayDevices', 'CacheDevices', 'BootDevice', 'OpenDevices', 'Shares', 'ShareList', 'DiskList'],
    'views-plugins.css' => ['Plugins', 'PluginInstall', 'PluginsStale', 'PluginsError'],
];

// Only verified native routes receive these enhancements. A mounted page
// may be the only match on a third-party task.
const TEMPERATURE_PAGES = ['Dashboard','DashStats','Main','ArrayDevices','CacheDevices','BootDevice','OpenDevices','ArrayOperation'];
const TEMPERATURE_ASSETS = ['lib/Temperatures.php','temperatures.css','temperatures.js'];
const PORT_ASSETS = ['lib/Ports.php', 'ports.js', 'ports.css'];
const PANEL_PAGES = ['Users', 'UserList'];
const VM_PAGES = ['VMs', 'VMMachines'];

// A browser preference only. Keep the native path free of sidebar assets.
// This is a browser preference only. Never change Display Settings or the login theme.
function quickScheme(): string
{
    $mode = $_COOKIE['cc_scheme'] ?? '';
    return in_array($mode, ['saved','light','dark','system'], true) ? $mode : '';
}

function navigationMode(): string
{
    $mode = $_COOKIE['cc_nav'] ?? '';
    return in_array($mode, ['sidebar', 'compact'], true) ? $mode : 'native';
}

function navigationLabels(): string
{
    return htmlspecialchars(json_encode([
        'expand' => tr('Expand navigation'), 'collapse' => tr('Collapse navigation'),
        'open' => tr('Open navigation'), 'close' => tr('Close navigation'),
        'title' => tr('Navigation'), 'temporary' => tr('Cookies are disabled. Navigation changes last for this page only.'),
    ], JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE), ENT_QUOTES, 'UTF-8');
}

const WEBGUI_STYLES = ['tokens.css', 'theme.css', 'views.css'];
const WEBGUI_SCRIPTS = ['appearance.js'];

// The hook and panel must agree on whether the WebGUI can load this design.
function runtimeAssets(array $config, bool $appsPage, bool $settingsPage, array $pages = [], ?string $plugins = null): array
{
    $css = WEBGUI_STYLES;
    $required = WEBGUI_SCRIPTS;
    $optional = [];
    if ($settingsPage || navigationMode() !== 'native') array_push($optional, 'sidebar.css', 'sidebar.js');
    $views = [];
    foreach (VIEW_SHEETS as $file => $owners) {
        $selected = array_intersect($pages, $owners);
        if ($selected) $views[] = $file;
        if ($settingsPage || $selected) $optional[] = $file;
    }
    $deviceReadings = (($config['tempEnabled'] && $config['tempStyle'] !== 'native')
        || ($config['capEnabled'] && $config['capStyle'] !== 'native')) && array_intersect($pages, TEMPERATURE_PAGES);
    if ($settingsPage || $deviceReadings) array_push($optional, ...TEMPERATURE_ASSETS);
    // User portraits and accessible descriptions also work with the filter off.
    $panels = array_intersect($pages, PANEL_PAGES);
    if ($settingsPage || $panels) array_push($optional, 'panels.css', 'panels.js');
    if ($settingsPage || array_intersect($pages, ['Docker', 'VMs'])) $optional[] = 'list.js';
    if ($settingsPage || array_intersect($pages, VM_PAGES)) $optional[] = 'disclosures.js';
    if ($settingsPage || in_array('views-dashboard.css', $views, true)) $optional[] = 'dashboard.js';
    $dynamic = $settingsPage || $config['schedule'] !== 'off';
    // Avoid sibling counting while the native list is assembled. A scheduled
    // profile or the editor may enable striping without another page load.
    if ($dynamic || $config['stripes']) $optional[] = 'stripes.css';
    if ($settingsPage || quickScheme() || $config['scheme'] !== 'dark') $optional[] = 'light.js';
    if ($dynamic || quickScheme() || $config['scheme'] !== 'dark' || $config['rotation'] !== 'off' || isset(NEW_ART[$config['art']]) ||
        $config['ambient'] !== 'off' || $config['presentation'] !== 'panorama' || $config['holidays']) {
        $optional[] = 'artwork.css';
    }
    $faces = array_intersect_key($config, array_flip(FONT_ROLES));
    if ($dynamic || $config['art'] === 'upload' || $config['colors'] !== '{}' ||
        array_diff($faces,['mono','native','system','device','inherit','oxanium','space-grotesk','jetbrains-mono','serif'])) {
        $optional[] = 'extras.css';
    }
    $companions = [];
    $mounted = [];
    if ($config['integration']) {
        array_push($optional, 'integration.css', 'integration.js');
        // Only Community Applications needs the badge observer. A scheduled
        // profile can enable either store without another navigation.
        if ($settingsPage || ($appsPage && ($dynamic || $config['linkca'] || $config['linkmodern']))) {
            $optional[] = 'apps.css';
            if ($dynamic || $config['linkca']) $optional[] = 'apps.js';
        }
        foreach (COMPANION_SHEETS as $file => $features) {
            // Settings checks all assets without loading unrelated plugin styles.
            // Scheduled profiles can enable a companion later on the same page.
            if ($settingsPage) {
                $optional[] = $file;
                continue;
            }
            $needed = false;
            foreach ($features as $flag => $owners) {
                if ((!$dynamic && !$config[$flag]) || !array_intersect($pages, $owners)) continue;
                if (isset(EXTENDED_SHEETS[$file])) {
                    if (!companionPresent($flag, $plugins ?? dirname(__DIR__, 2))) continue;
                    $mounted[$flag] = true;
                }
                $needed = true;
            }
            if ($needed) {
                $optional[] = $file;
                $companions[] = $file;
            }
        }
    }
    // The sample can turn animation on without a navigation.
    $scenes = $settingsPage || $config['schedule'] !== 'off' || ($config['animated'] && !$config['reduce'] && $config['opacity'] > 0
        && ($config['art'] !== 'none' || $config['holidays'] || $config['rotation'] === 'session'));
    if ($scenes) {
        $optional[] = 'scenes.js';
    }
    if ($settingsPage) {
        array_push($required, 'settings.css', 'settings.js', 'save.php', 'lib/Companions.php');
        array_push($optional, 'apps-preview.css', 'review.js', 'gallery.js', 'profiles.js', 'picture.php', 'lib/Uploads.php', 'health.js', 'lib/Health.php', 'timing.js', 'compare.js',
            'appearance-base.js', 'lib/AssetVersions.php');
    }
    $missing = missingAssets(array_merge($css, $required));
    $unavailable = missingAssets($optional);
    if ($settingsPage) {
        if (!loadModule('Companions')) $missing[] = 'lib/Companions.php';
        if (loadHealth() && in_array('settings.js', inventoryIssues(), true)) $missing[] = 'settings.js';
        foreach (['Uploads', 'AssetVersions', 'Health'] as $module) {
            if (!loadModule($module)) $unavailable[] = "lib/$module.php";
        }
        $missing = array_unique($missing);
        $unavailable = array_unique($unavailable);
    }
    if ($deviceReadings && !array_intersect(TEMPERATURE_ASSETS, $unavailable) && loadModule('Temperatures')) {
        $css[] = 'temperatures.css';
    }
    array_push($css, ...array_diff($views, $unavailable));
    if ($panels && !array_intersect(['panels.css','panels.js'], $unavailable)) $css[] = 'panels.css';
    foreach (['stripes.css', 'artwork.css', 'extras.css'] as $file) {
        if (in_array($file,$optional,true) && !in_array($file, $unavailable, true)) $css[] = $file;
    }
    // Avoid emitting dead resources. Companion integrations and animated
    // overlays can fail independently of the native WebGUI's base styling.
    if ($config['integration'] && !array_intersect(['integration.css', 'integration.js'], $unavailable)) {
        $css[] = 'integration.css';
        array_push($css, ...array_diff($companions, $unavailable));
        if ($appsPage && in_array('apps.css', $optional, true) &&
            !array_intersect(['apps.css', 'apps.js'], $unavailable)) $css[] = 'apps.css';
    }
    return [$css, $scenes && !in_array('scenes.js', $unavailable, true), $missing, $unavailable, $mounted];
}

function missingAssets(array $files): array
{
    $missing = [];
    foreach ($files as $file) {
        $path = dirname(__DIR__) . '/' . $file;
        if (!is_file($path) || !is_readable($path) || !@filesize($path)) {
            $missing[] = $file;
        }
    }
    return $missing;
}

/* CC_COMBINED_ONLY */// Scope login diagnostics to Settings. A broken preview should never disable
// the WebGUI theme or prevent the user from turning off login styling.
function missingLoginAssets(array $config): array
{
    $files = ['login-preview.js', 'login.css', 'login-sync.php', 'lib/Login.php', 'lib/LoginRecovery.php', 'lib/Calendar.php',
              'login-palettes.json', 'login-holidays.json'];
    $files[] = $config['loginArt'] === 'upload' ? 'lib/Uploads.php' : 'assets/login-' . $config['loginArt'] . '.svg';
    $missing = missingAssets($files);
    if (!loadModule('LoginRecovery') && !in_array('lib/LoginRecovery.php', $missing, true)) {
        $missing[] = 'lib/LoginRecovery.php';
    }
    if ($config['holidays'] && !array_intersect(['lib/Login.php', 'lib/LoginRecovery.php', 'lib/Calendar.php'], $missing)) {
        try {
            if (!loadModule('Login')) throw new \RuntimeException('Incomplete login renderer');
            $day = loginHoliday(new \DateTimeImmutable(), $config);
            if ($day) $missing = array_merge($missing, missingAssets(["assets/login-holidays/$day.svg"]));
        } catch (\Throwable $e) {
            $missing[] = 'lib/Login.php';
        }
    }
    return $missing;
}

/* CC_END_COMBINED */function reportUnraidVersion(array $state): string
{
    $version = $state['version'] ?? '';
    return is_string($version) && preg_match('/^\d{1,3}\.\d{1,3}(?:\.\d{1,3})?(?:-(?:rc|beta)\.?\d{1,3}(?:\.\d{1,3})?)?$/Di', $version)
        ? $version : 'unknown';
}

// Compare rendering work without exporting artwork choices, font names,
// library identifiers, colors, locations or saved profile details.
function renderingWorkload(array $config, ?string $holiday): string
{
    $work = [$holiday, $config['art'], $config['ambient']];
    foreach (['font','heading','numbers','code'] as $role) {
        $work[] = validFontId($config[$role]) ? 'uploaded' : $config[$role];
    }
    foreach (['size','weight','density','vignette','halo','shadow','presentation','ambientScale',
              'ambientOpacity','imageMove','imageTint','wordmark','workloadIcons','networkLabels'] as $key) {
        $work[] = $config[$key];
    }
    if ($holiday) $work[] = $config['holidayMotion'];
    return substr(hash('sha256', json_encode($work, JSON_THROW_ON_ERROR)), 0, 24);
}

// Session choices are tab-local. The browser selects one digest before
// storing a sample. Neither the order nor the chosen name belongs in it.
function timingWorkload(array $config, ?string $holiday): string|array
{
    if ($config['rotation'] !== 'session') return renderingWorkload($config, $holiday);
    $variants = [];
    foreach (rotationOrder($config) as $id) {
        $variants[$id] = renderingWorkload(['art'=>$id] + $config, $holiday);
    }
    return $variants;
}

function timingContext(array $build, string $unraid, array $config, array $display, array $looks): array
{
    // The same ordered allowlist is used on both legs and by the export UI.
    // Preserve only validated switches and option IDs, never names or uploads.
    $options = [];
    foreach (['performance','motionRate','idleMotion','animated','particles','reduce','compact',
              'integration','linkfv','linkfvpro','linkfolders','effects','glow','scan','stripes','contrast',
              'motion','ambientMotion','opacity','surface','speed','intensity'] as $name) $options[$name] = $config[$name];
    $now = new \DateTimeImmutable();
    $holiday = $config['holidays'] ? loginHoliday($now, $config) : null;
    $options['workload'] = timingWorkload($config, $holiday);
    $identity = ['schema'=>5, 'scheme'=>loginScheme($config, $now), 'channel'=>$build['channel'], 'version'=>$build['version'],
        'unraid'=>$unraid, 'listing'=>isset($display['resize']) ? ($display['resize'] ? 'fixed' : 'automatic') : 'unknown',
        'options'=>$options];
    foreach ($looks as $slot=>$look) {
        $identity['system'][$slot] = array_intersect_key($look, $options);
        $identity['system'][$slot]['workload'] = timingWorkload($look, $holiday);
    }
    return $identity;
}

function measureList(string $page, array $display, string $comparison, array $clock, array $state, array $config): void
{
    localeScript('timing');
    // Monotonic deltas only. Never expose paths, settings or server timestamps.
    $parts = [$clock[2]-$clock[1], $clock[3]-$clock[2], $clock[4]-$clock[3], hrtime(true)-$clock[0]];
    if (isset($clock[6])) $parts[] = $clock[6] - $clock[5]; // No appearance step on the native leg.
    $us = implode(',', array_map(static fn($ns) => (int)round($ns / 1000), $parts));
    // Qualify these tab-local measurements by the build that collected them.
    $build = loadHealth() && function_exists(__NAMESPACE__ . '\\releaseInfo') && function_exists(__NAMESPACE__ . '\\installedBuild')
        ? (releaseInfo() ?: installedBuild()) : ['channel'=>'unknown', 'version'=>'unknown'];
    $context = timingContext($build, reportUnraidVersion($state), $config, $display, browserLooks($config));
    $identity = htmlspecialchars(json_encode($context, JSON_THROW_ON_ERROR), ENT_QUOTES, 'UTF-8');
    if ($comparison !== '') {
        echo '<script defer src="', asset('compare.js'), '"></script>', "\n";
    }
    echo '<script defer data-context="', $identity, '" data-list="', $page, '" data-listing="', $context['listing'],
        '" data-comparison="', $comparison, '" data-hook-us="', $us, '" src="', asset('timing.js'), '"></script>', "\n";
}

// Custom banner mode can also be entered after a schedule or holiday ends.
// Only expose validated color values, never the full Display Settings array.
function bannerColors(array $display): void
{
    $vars = '';
    foreach (['header'=>'text', 'headermetacolor'=>'meta', 'background'=>'bg'] as $key => $role) {
        $color = $display[$key] ?? '';
        if (is_string($color) && preg_match('/^(?:[a-f0-9]{3}){1,2}$/iD', $color)) {
            $vars .= "--cc-banner-$role:#$color;";
        }
    }
    if ($vars !== '') echo '<style>:root{', $vars, '}</style>', "\n";
}

function head(array $state, array $query, string $dir = DIRECTORY, bool $appsPage = false,
              bool $settingsPage = false, bool $containerEditor = false, string $pageName = '', array $subpages = [],
              array $display = [], array $disks = [], array $devs = []): void
{
    $listPage = in_array($pageName, ['Docker', 'VMs'], true);
    $comparison = $query['crimson-core-compare'] ?? '';
    $timed = $listPage && (($query['crimson-core-timing'] ?? '') === '1' || in_array($comparison, ['native', 'theme'], true));
    if ($timed) $clock = [hrtime(true)];
    if (!loadModule('Calendar') || sessionPaused() || bypass($state, $query, $dir) !== '') {
        return;
    }
    if ($timed) $clock[] = hrtime(true);
    [$config] = pageConfig($dir);
    $base = $config;
    if (!$settingsPage && ($config['schedule'] !== 'off' || $config['rotation'] !== 'off')) {
        $config = effectiveTheme($config, $dir);
    }
    if ($timed) $clock[] = hrtime(true);
    if (!$config['enabled'] || themeConflicts()) {
        return;
    }
    if ($timed) $clock[] = hrtime(true);
    [$css, $scenes, $missing, $unavailable, $mounted] = runtimeAssets($config, $appsPage, $settingsPage, [$pageName, ...$subpages]);
    if ($timed) $clock[] = hrtime(true);
    if ($missing) {
        return;
    }
    if (!$listPage || !in_array($comparison, ['native', 'theme'], true) ||
        missingAssets(['timing.js', 'compare.js'])) $comparison = '';
    $timed = $comparison !== '' || ($listPage && ($query['crimson-core-timing'] ?? '') === '1' && !missingAssets(['timing.js']));
    // Only the two measuring scripts participate in the native leg. Never
    // change stored settings, the global hook or the normal recovery bypass.
    if ($comparison === 'native') {
        measureList($pageName, $display, $comparison, $clock, $state, $config);
        return;
    }
    $attributes = ['crimsonCore' => $config['palette'], 'crimsonCoreArt' => $config['art'], 'crimsonCoreFont' => $config['font']];
    $attributes['crimsonCoreIntensity'] = $config['intensity'];
    $attributes['crimsonCoreSpeed'] = $config['speed'];
    foreach (DESIGN_DEFAULTS + INTEGRATION_DEFAULTS + EXTRA_DEFAULTS as $name => $_) {
        if ($name === 'profiles' || $name === 'paletteName') continue;
        if (isset(NEW_INTEGRATIONS[$name]) && !isset($mounted[$name])) continue;
        $attributes['crimsonCore' . ucfirst($name)] = $config[$name];
    }
    foreach (['wordmark', 'compact', 'glow', 'scan', 'motion', 'animated', 'particles', 'holidays'] as $flag) {
        if ($config[$flag]) {
            $attributes['crimsonCore' . ucfirst($flag)] = 'on';
        }
    }
    if (str_starts_with($config['holidaySkip'], '{')) {
        $code = $config['region'];
        $attributes['crimsonCoreHolidaySkip'] = json_encode([$code=>holidayPreferences($config['holidaySkip'], $code)]);
    }
    foreach ($css as $file) {
        // Dashboard ships both sensor and storage rules with its own view.
        if ($file === 'temperatures.css' && in_array('views-dashboard.css', $css, true)) continue;
        echo '<link rel="stylesheet" href="', asset($file), '">', "\n";
    }
    if (navigationMode() !== 'native' && !array_intersect(['sidebar.js', 'sidebar.css'], $unavailable)) {
        echo '<link id="cc-nav-style" rel="stylesheet" href="', asset('sidebar.css'), '">', "\n",
            '<script defer data-nav-labels="', navigationLabels(), '" src="', asset('sidebar.js'), '"></script>', "\n";
    }
    if ($settingsPage || $config['art'] === 'none' || $config['schedule'] !== 'off') bannerColors($display);
    if ($settingsPage) $attributes['crimsonCoreEditor'] = true;
    if ($timed) $attributes['ccTiming'] = true;
    extraHead($config, $dir, $base, $settingsPage, $mounted);
    $target = ['Docker' => 'docker_list', 'VMs' => 'kvm_list'][$pageName] ?? '';
    $simple = !$settingsPage && $config['schedule'] === 'off'
        && !missingAssets(['appearance-base.js']);
    if ($timed) $clock[] = hrtime(true);
    if (in_array('list.js', $unavailable, true)) $target = '';
    appearanceScript($attributes, $simple, $target, $scenes);
    if ($target !== '') echo '<script defer src="', asset('list.js'), '"></script>', "\n";
    if ($timed) $clock[] = hrtime(true);
    if (in_array('integration.css', $css, true)) {
        echo '<script defer src="', asset('integration.js'), '"></script>', "\n";
    }
    if (in_array('apps.css', $css, true) && ($config['linkca'] || $config['schedule'] !== 'off')) {
        localeScript('apps');
        echo '<script defer src="', asset('apps.js'), '"></script>', "\n";
    }
    $dashboard = in_array('views-dashboard.css', $css, true) && !in_array('dashboard.js', $unavailable, true);
    $thermal = '';
    if (in_array('temperatures.css', $css, true)) {
        $policy = temperatureLimits($display, $disks, $devs, includeCapacity: true)
            + array_intersect_key($config, TEMP_DEFAULTS + CAPACITY_DEFAULTS)
            + ['integration'=>$config['integration']];
        $thermal = ' data-thermal="' . htmlspecialchars(json_encode($policy, JSON_THROW_ON_ERROR), ENT_QUOTES, 'UTF-8') . '"';
    }
    if ($dashboard || $thermal) {
        echo '<script defer', $thermal, ' src="', asset($dashboard ? 'dashboard.js' : 'temperatures.js'), '"></script>', "\n";
    }
    if (in_array('panels.css', $css, true)) {
        localeScript('panels');
        $owners = array_intersect([$pageName, ...$subpages], PANEL_PAGES);
        echo '<script defer data-cc-page="', reset($owners), '" src="', asset('panels.js'), '"></script>', "\n";
    }
    if (in_array('views-lists.css', $css, true) && !in_array('disclosures.js', $unavailable, true)) {
        $owners = array_intersect([$pageName, ...$subpages], VM_PAGES);
        if ($owners) echo '<script defer data-cc-page="', reset($owners), '" src="', asset('disclosures.js'), '"></script>', "\n";
    }
    if ($scenes && !$target) {
        sceneScript();
    }
    if ($containerEditor && !missingAssets(PORT_ASSETS) && loadModule('Ports')) {
        localeScript('ports');
        portHints();
    }
    if ($timed) {
        measureList($pageName, $display, $comparison, $clock, $state, $config);
    }
}

const SETTINGS_READY = true;

<?php
declare(strict_types=1);

// Library tests run with PHP CLI. All configuration operations use a temporary
// directory, including on a host that has a real Unraid installation.
namespace CrimsonCore\Tests;

use const CrimsonCore\{ANIMATION_DEFAULTS, DESIGN_DEFAULTS, LOGIN_DEFAULTS, SCHEME_DEFAULTS, EXTRA_DEFAULTS, INTEGRATION_DEFAULTS, RANGES, CHOICES, DEFAULTS, NATIVE_DEFAULTS};
use const CrimsonCore\LOGIN_MOTION_DEFAULTS;
use CrimsonCore\StaleConfig;
use function CrimsonCore\{bypass, configRevision, head, panel, readConfig, restoreNative, scanThemePlugins, storeConfig, validate};

require_once __DIR__ . '/../src/lib/Theme.php';
require_once __DIR__ . '/../src/lib/Panel.php';

function expect(bool $ok, string $message): void
{
    if (!$ok) {
        throw new \RuntimeException($message);
    }
}

function render(string $dir, bool $settings = false, array $state = [], array $query = [], bool $appsPage = false): string
{
    ob_start();
    try {
        if ($settings) {
            panel($state, $query, $dir);
        } else {
            head($state, $query, $dir, $appsPage);
        }
        return (string)ob_get_contents();
    } finally {
        ob_end_clean();
    }
}

function testCalendarStartup(): void
{
    foreach ([
        ['2026-06-29', 'ca', '', true],
        ['2026-06-30', 'ca', '', false],
        ['2026-07-01', 'ca', '', false],
        ['2026-07-01', 'ca', 'canada', true],
        ['2026-07-01', 'us', '', true],
        ['2026-12-31', 'us', 'countdown', false], // New Year's Day follows.
    ] as [$date, $region, $skip, $small]) {
        $config = ['crimsonCoreHolidays'=>'on', 'crimsonCoreRegion'=>$region,
            'crimsonCoreHolidaySkip'=>$skip, 'label'=>"A&B's <test>"];
        ob_start();
        \CrimsonCore\appearanceScript($config, true, now: new \DateTimeImmutable($date));
        $html = ob_get_clean();
        expect(str_contains($html, '/appearance-base.js?') === $small, "Controller for $date $region $skip");
        expect(str_contains($html, ' data-calendar-src=') === $small, 'Defer the calendar only on ordinary days');
        expect(substr_count($html, '/appearance.js?') === 1, 'Exactly one current calendar URL');
        expect(preg_match("/ data-config='([^']+)'/", $html, $matches) === 1 &&
            !str_contains($matches[1], '<') && json_decode($matches[1], true) === $config, 'Safe startup JSON round trip');
    }
}

function validateSchema(): void
{
    expect(DEFAULTS['enabled'] && !NATIVE_DEFAULTS['enabled'], 'Activation requires first install or saved consent');
    expect(DEFAULTS['login'] && !NATIVE_DEFAULTS['login'], 'Only a fresh install enables login styling by default');
    expect(DEFAULTS['loginRate'] === 'auto' && DEFAULTS['loginIdle'] === '300'
        && DEFAULTS['loginIntensity'] === 'cinematic' && DEFAULTS['loginHoliday'] === 'follow',
        'New installations use independent cinematic login motion');
    expect(!DEFAULTS['holidays'], 'Holidays is opt-in');
    foreach (['art', 'palette'] as $key) {
        expect(validate([$key => 'holiday-christmas', 'holidays' => true] + DEFAULTS) === null,
            'Seasonal choices never belong to the saved schema');
    }
    expect(validate(array_reverse(DEFAULTS, true)) === DEFAULTS, 'Canonical key order');
    foreach (CHOICES as $key => $choices) {
        foreach (array_keys($choices) as $choice) {
            // PHP converts numeric option keys to integers. Select values remain strings.
            $candidate = array_replace(DEFAULTS, [$key => (string)$choice]);
            expect(validate($candidate) === $candidate, "Valid option for $key");
        }
    }
    foreach (DEFAULTS as $key => $default) {
        $missing = DEFAULTS;
        unset($missing[$key]);
        expect(validate($missing) === null, "Missing $key");
        expect(validate($missing + ['extra' => $default]) === null, "Substitution for $key");
        foreach ([null, 0, 1, 'true', 'false', [], ['value' => $default], '<invalid>'] as $invalid) {
            if (is_int($default) && is_int($invalid)) continue;
            if (in_array($key, ['paletteName','deviceFont'], true) && in_array($invalid, ['true','false'], true)) continue;
            expect(validate([$key => $invalid] + DEFAULTS) === null, "Invalid type or value for $key");
        }
    }
    foreach (['url(https://a)', 'bad, family', 'a; color:red', 'a"b', str_repeat('x',65)] as $invalid) {
        expect(validate(['deviceFont'=>$invalid] + DEFAULTS) === null, 'Reject unsupported device family');
    }
    $older = array_diff_key(DEFAULTS, ['deviceFont'=>true]);
    expect(\CrimsonCore\decodeSettings(json_encode($older)) === DEFAULTS, 'Preserve older saved settings');
    $named = ['palette'=>'named','paletteName'=>'Midnight 云','paletteBorder'=>'#012345','paletteAccent'=>'#67cdef','paletteSoft'=>'#ffafac'] + DEFAULTS;
    expect(validate($named) !== null, 'A named palette accepts independent colors and localized names');
    foreach (['', ' ', 'bad/label', '<b>Name</b>', str_repeat('a',33)] as $invalid) {
        expect(validate(['paletteName'=>$invalid] + $named) === null, 'Reject malformed palette name');
    }
    foreach (['paletteAccent','paletteSoft','paletteBorder'] as $key) {
        expect(validate([$key=>'#bad'] + $named) === null, 'Reject incomplete named color');
    }
    $legacy = array_diff_key(DEFAULTS, \CrimsonCore\NAMED_PALETTE);
    expect(\CrimsonCore\decodeSettings(json_encode($legacy)) === DEFAULTS, 'Migrate existing palettes');
    expect(\CrimsonCore\decodeSettings(json_encode(['palette'=>'named'] + $legacy)) === null, 'Require named palette fields');
    foreach (RANGES as $key => [$min, $max]) {
        foreach ([$min - 1, $max + 1, '99', 1.5, true] as $invalid) {
            expect(validate([$key => $invalid] + DEFAULTS) === null, "Reject invalid $key");
        }
    }
    foreach (['#abc', '#ffeedd;', '#123456\n', 'red', '#fff}body{'] as $invalid) {
        expect(validate(['custom' => $invalid] + DEFAULTS) === null, 'Reject malformed color');
    }
    foreach ([null, true, 'enabled', [], array_values(DEFAULTS), DEFAULTS + ['future' => 1]] as $invalid) {
        expect(validate($invalid) === null, 'Reject malformed and unsupported schemas');
    }
}

function testPersistence(string $dir, array $active): void
{
    $file = "$dir/settings.json";
    $lock = "$dir/.settings.lock";
    expect(readConfig($dir) === [NATIVE_DEFAULTS, false], 'Keep older installs with no preferences inactive');
    expect(render($dir) === '' && !file_exists($dir), 'Reading a page must not write to flash');
    expect(storeConfig(NATIVE_DEFAULTS, $dir) && is_file($file) && readConfig($dir) === [NATIVE_DEFAULTS, false],
        'An explicit native save must publish a missing settings document');
    unlink($file);
    expect(storeConfig($active, $dir), 'Create and save preferences');
    expect(readConfig($dir) === [$active, false], 'Round-trip settings');
    symlink($dir, "$dir/redirect");
    expect(readConfig("$dir/redirect") === [NATIVE_DEFAULTS, true], 'Do not read redirected preference directories');
    unlink("$dir/redirect");
    $original = ['enabled'=>false, 'login'=>false, 'palette'=>'teal'] + DEFAULTS;
    $stable = array_diff_key($original, EXTRA_DEFAULTS + INTEGRATION_DEFAULTS);
    file_put_contents($file, json_encode($stable));
    expect(readConfig($dir) === [validate($original), false], 'Upgrade both channels without enabling anything');
    expect(file_get_contents($file) === json_encode($stable), 'No writes while loading a stable profile');
    file_put_contents($file, json_encode($stable + ['profiles'=>'[]']));
    expect(readConfig($dir) === [NATIVE_DEFAULTS,true], 'Never complete a partial profile schema');
    $id = '0123456789abcdef';
    $profile = ['id'=>$id,'name'=>'Evening','values'=>['palette'=>'violet','art'=>'neon']];
    $cfg = ['schedule'=>'time','clockDay'=>'19:30','clockNight'=>'06:15','profiles'=>json_encode([$profile]),
            'dayProfile'=>$id,'palette'=>'amber','login'=>false] + DEFAULTS;
    expect(validate($cfg)!==null,'Accept a complete schedule');
    expect(validate(['scheme'=>'time','lightStart'=>'23:00','darkStart'=>'03:01']+$cfg)!==null, 'Allow light across midnight');
    expect(validate(['scheme'=>'time','lightStart'=>'19:00']+$cfg)===null, 'Reject ambiguous light schedule');
    expect(validate(['scheme'=>'automatic']+$cfg)===null && validate(['darkStart'=>'24:00']+$cfg)===null, 'Strict scheme and hours');
    file_put_contents($file, json_encode(array_diff_key($cfg,['lightStart'=>true])));
    expect(readConfig($dir) === [NATIVE_DEFAULTS,true], 'Reject partial appearance settings');
    $previousSettings = json_encode(array_diff_key($cfg, ['idleMotion'=>true, 'motionRate'=>true, 'linkdisklocation'=>true, 'panelSearch'=>true, ...SCHEME_DEFAULTS]));
    file_put_contents($file, $previousSettings);
    expect(readConfig($dir) === [validate($cfg),false] && DEFAULTS['idleMotion'] === '60',
        'Existing settings and profiles inherit a one-minute idle pause');
    expect(file_get_contents($file)===$previousSettings, 'Idle pause migration is read-only');
    $oldLogin = ['motionRate'=>'15', 'idleMotion'=>'off', 'loginMotion'=>false] + array_diff_key($cfg, LOGIN_MOTION_DEFAULTS);
    file_put_contents($file, json_encode($oldLogin));
    $migrated = validate($oldLogin + ['loginRate'=>'follow', 'loginIdle'=>'follow'] + LOGIN_MOTION_DEFAULTS);
    expect(readConfig($dir) === [$migrated,false] && file_get_contents($file) === json_encode($oldLogin),
        'Legacy login keeps both shared settings and any motion opt-out without a flash write');
    foreach (array_keys(LOGIN_MOTION_DEFAULTS) as $missing) {
        file_put_contents($file, json_encode(array_diff_key($cfg, [$missing=>true])));
        expect(readConfig($dir) === [NATIVE_DEFAULTS, true], "Reject partial login motion schema without $missing");
    }
    foreach (['maximum'=>'full', 'custom'=>'full', 'light'=>'15', 'balanced'=>'auto'] as $preset=>$rate) {
        $legacy = ['performance'=>$preset] + array_diff_key($cfg, ['motionRate'=>true]);
        file_put_contents($file, json_encode($legacy));
        expect(readConfig($dir) === [validate(['motionRate'=>$rate] + $legacy),false], "Upgrade $preset preset");
        expect(file_get_contents($file) === json_encode($legacy), 'Rate migration remains read-only');
        $look = \CrimsonCore\profileAppearance(['performance'=>$preset], $cfg);
        expect($look['motionRate']===$rate, "Restore legacy $preset look");
        expect($look['loginRate']==='follow', "Legacy $preset look shares the WebGUI frame rate");
    }
    foreach ([null, 15, 30, '0', '015', '60', 'system'] as $badRate) {
        file_put_contents($file, json_encode(['motionRate'=>$badRate] + $cfg));
        expect(readConfig($dir) === [NATIVE_DEFAULTS,true], 'Do not migrate invalid frame rates');
    }
    foreach ([null, 60, '0', '1', '060', 'never'] as $badIdle) {
        file_put_contents($file, json_encode(['idleMotion'=>$badIdle] + $cfg));
        expect(readConfig($dir) === [NATIVE_DEFAULTS,true], 'Do not migrate invalid idle settings');
    }
    $cfg['idleMotion'] = '300';
    $cfg['motionRate'] = '30';
    $cfg['loginIdle'] = '900';
    $cfg['loginHoliday'] = 'subtle';
    $profile['values'] += ['performance'=>'custom','motionRate'=>'15','loginRate'=>'30','loginEvents'=>false];
    $cfg['profiles'] = json_encode([$profile]);
    foreach (['06:14'=>'violet','06:15'=>'amber','19:29'=>'amber','19:30'=>'violet'] as $time=>$palette) {
        $resolved = \CrimsonCore\effectiveTheme($cfg,$dir,new \DateTimeImmutable("2026-10-01 $time UTC"));
        expect($resolved['idleMotion']==='300', 'The idle pause survives scheduled profile changes');
        expect($resolved['motionRate']===($palette==='violet'?'15':'30'), 'A schedule applies only the active rate');
        expect($resolved['loginRate']===($palette==='violet'?'30':'auto') && $resolved['loginEvents']===($palette!=='violet')
            && $resolved['loginIdle']==='900' && $resolved['loginHoliday']==='subtle',
            'Scheduled login layers respect independent server idle and seasonal preferences');
        expect($resolved['palette']===$palette && !$resolved['login'], 'Overnight schedule and opt-out at '.$time);
    }
    foreach ([['enabled'=>true], ['login'=>true], ['integration'=>true], ['idleMotion'=>'off'], ['profiles'=>'[]'],
              ['loginIdle'=>'off'], ['loginHoliday'=>'dynamic'], ['loginRate'=>'60'], ['loginIntensity'=>'auto'], ['loginEvents'=>1],
              ['motionRate'=>'120'], ['colors'=>'{"bg":"#eeeeee"}'], ['art'=>'christmas'], ['clockDay'=>'10:45'], ['strength'=>202]] as $patch) {
        $invalid = ['profiles'=>json_encode([['values'=>$patch]+$profile])] + $cfg;
        expect(validate($invalid)===null,'Reject invalid or nested imported settings');
    }
    expect(validate(['profiles'=>json_encode([$profile,$profile])]+$cfg)===null,'Reject ambiguous schedule IDs');
    expect(validate(['nightProfile'=>'aaaaaaaaaaaaaaaa']+$cfg)===null, 'Reject a missing scheduled profile');
    foreach (['[', 'null', '{}', '[{"id":"0123456789abcdef"}]'] as $broken) {
        file_put_contents($file, json_encode(['profiles' => $broken] + $cfg));
        expect(readConfig($dir) === [NATIVE_DEFAULTS, true] && render($dir) === '',
            'A damaged profile list never activates the theme');
    }
    file_put_contents($file, json_encode(['clockNight' => $cfg['clockDay']] + $cfg));
    expect(readConfig($dir) === [NATIVE_DEFAULTS, true], 'An ambiguous stored clock fails closed');
    expect(validate(['rotationList'=>'forest,forest']+$cfg)===null,'Reject duplicate rotations');
    expect(validate(['rotationList'=>'upload']+$cfg)===null,'Rotate only built-in scenes');
    $preLogin = array_diff_key($active, LOGIN_DEFAULTS);
    file_put_contents($file, json_encode($preLogin));
    expect(readConfig($dir) === [array_replace($active, ['login' => false]), false], 'Upgrades keep the native login page');
    expect(file_get_contents($file) === json_encode($preLogin), 'Login migration is read-only');
    file_put_contents($file, json_encode($preLogin + ['loginArt' => 'tower']));
    expect(readConfig($dir) === [NATIVE_DEFAULTS, true], 'Reject partial login preferences');
    $old = array_diff_key($active, DESIGN_DEFAULTS);
    file_put_contents($file, json_encode($old));
    expect(readConfig($dir) === [$active, false], 'Keep pre-design preferences');
    expect(file_get_contents($file) === json_encode($old), 'Migration does not touch flash');
    file_put_contents($file, json_encode($old + ['surface' => 'glass']));
    expect(readConfig($dir) === [NATIVE_DEFAULTS, true], 'Reject partial schema');
    $previous = array_diff_key($old, ['holidays' => false]);
    file_put_contents($file, json_encode($previous));
    expect(readConfig($dir) === [$active, false], 'Holidays stays off on upgrade');
    expect(file_get_contents($file) === json_encode($previous), 'Calendar migration is read-only');
    $legacy = array_diff_key($previous, ANIMATION_DEFAULTS);
    file_put_contents($file, json_encode(['motion' => false] + $legacy));
    expect(readConfig($dir) === [array_replace($active, ['motion' => false, 'animated' => false]), false],
        'An old motion opt-out also disables animated artwork');
    file_put_contents($file, json_encode(['wordmark' => false] + $legacy));
    expect(readConfig($dir) === [array_replace($active, ['wordmark' => false]), false],
        'Enable subtle animation without changing existing preferences');
    file_put_contents($file, json_encode($legacy + ['speed' => 'fast']));
    expect(readConfig($dir) === [NATIVE_DEFAULTS, true], 'Do not migrate incomplete animation preferences');
    unset($legacy['wordmark']);
    file_put_contents($file, json_encode($legacy));
    expect(readConfig($dir) === [$active, false], 'Preserve all preferences from before the title switch');
    expect(file_get_contents($file) === json_encode($legacy), 'Loading old preferences must not write to flash');
    expect(storeConfig(['wordmark' => false] + $active, $dir), 'Hide the header title');
    expect(!str_contains(render($dir), 'crimsonCoreWordmark'), 'Omit the disabled title');
    expect(storeConfig($active, $dir), 'Re-enable the title');
    touch($file, 1234567890);
    expect(storeConfig($active, $dir), 'No-op save');
    clearstatcache(true, $file);
    expect(filemtime($file) === 1234567890, 'Unchanged settings must not be rewritten');

    $before = file_get_contents($file);
    expect(!storeConfig(['enabled' => 'yes'] + DEFAULTS, $dir), 'Reject mistyped save');
    unlink($lock);
    symlink($file, $lock);
    expect(!storeConfig(DEFAULTS, $dir), 'Refuse a redirected lock');
    unlink($lock);
    expect(file_get_contents($file) === $before, 'Failed writes must preserve existing preferences');
    rename($file, "$dir/saved");
    symlink("$dir/saved", $file);
    expect(readConfig($dir) === [NATIVE_DEFAULTS, true], 'Do not load redirected preferences');
    expect(!storeConfig(DEFAULTS, $dir), 'Do not overwrite redirected preferences');
    unlink($file);

    // A directory at the final path forces rename() to fail, even when running as root.
    mkdir($file);
    touch("$file/keep");
    expect(!storeConfig($active, $dir), 'Report a failed atomic replacement');
    expect(file_exists("$file/keep") && glob("$dir/.new-*") === [], 'Preserve target and remove staging file');
    unlink("$file/keep");
    rmdir($file);
    rename("$dir/saved", $file);
    expect(file_get_contents($file) === $before, 'Backup data unchanged');
    expect(storeConfig(NATIVE_DEFAULTS, $dir) && render($dir) === '', 'Recover after failed write');
}

function testBadConfig(string $dir, array $active): void
{
    file_put_contents("$dir/settings.json", '{"enabled":');
    preg_match('/data-revision="([0-9a-f]+)"/', render($dir, true), $match);
    $future = json_encode($active + ['future' => ['layout' => 'next']]);
    file_put_contents("$dir/settings.json", $future);
    try {
        storeConfig($active, $dir, revision: $match[1]);
        throw new \RuntimeException('Two different unsupported documents shared a revision');
    } catch (StaleConfig $e) {
        expect(file_get_contents("$dir/settings.json") === $future, 'A stale repair leaves the new document alone');
    }
    expect(restoreNative($dir), 'Recover a newer schema');
    expect(readConfig($dir) === [['enabled' => false] + $active, false], 'Preserve recognized appearance on downgrade');
    $backups = glob("$dir/settings.json.*.bak");
    expect(count($backups) === 1 && file_get_contents($backups[0]) === $future, 'Preserve unsupported fields byte for byte');
    expect(restoreNative($dir) && glob("$dir/settings.json.*.bak") === $backups, 'Do not back up a no-op restore');

    foreach (['{', 'null', '{"enabled":true}', str_repeat(' ', \CrimsonCore\MAX_SETTINGS + 1) . json_encode($active),
              json_encode(['palette' => '<untrusted>'] + $active)] as $bad) {
        file_put_contents("$dir/settings.json", $bad);
        expect(readConfig($dir) === [NATIVE_DEFAULTS, true], 'Malformed data must return safe defaults');
        expect(render($dir) === '', 'Malformed data must leave the theme off');
        $panel = render($dir, true);
        expect(str_contains($panel, 'role="alert"') && !str_contains($panel, '<untrusted>'),
            'Warn on malformed data without rendering it');
    }
    expect(storeConfig($active, $dir), 'Repair malformed preferences');
    $copies = array_diff(glob("$dir/settings.json.*.bak"), $backups);
    expect(count($copies) === 1 && file_get_contents(reset($copies)) === $bad, 'Back up malformed data before an explicit save');
    expect(file_get_contents($backups[0]) === $future, 'Keep older backups intact');

    $file = "$dir/settings.json";
    foreach ([
        ['schedule'=>'time', 'clockNight'=>'07:00', 'scheme'=>'light'],
        ['scheme'=>'time', 'darkStart'=>'07:00', 'schedule'=>'system'],
    ] as $broken) {
        $raw = json_encode($broken + $active);
        file_put_contents($file, $raw);
        expect(readConfig($dir) === [NATIVE_DEFAULTS, true], 'Reject identical start times before repair');
        $before = glob("$file.*.bak");
        expect(restoreNative($dir), 'An invalid clock must not block native recovery');
        $expected = ['enabled'=>false] + (isset($broken['clockNight']) ? ['schedule'=>'off'] : ['scheme'=>'dark']);
        expect(readConfig($dir) === [validate($expected + $broken + $active), false],
            'Recovery disables only the ambiguous schedule and keeps the other appearance choices');
        $copies = array_diff(glob("$file.*.bak"), $before);
        expect(count($copies) === 1 && file_get_contents(reset($copies)) === $raw, 'Retain the broken clock for diagnosis');
    }

    $boundary = $active;
    // A compact UTF-8 document that fits on flash must also fit in snapshots.
    $international = ['deviceFont' => str_repeat('文', 60)] + $active;
    $international['colors'] = str_repeat(' ', \CrimsonCore\MAX_SETTINGS - strlen(\CrimsonCore\settingsDocument($international)) - 2) . '{}';
    expect(strlen(json_encode($international)) > \CrimsonCore\MAX_SETTINGS && \CrimsonCore\settingsFit($international)
        && storeConfig($international, $dir) && readConfig($dir)[0] === \CrimsonCore\validate($international), 'Consistent UTF-8 settings size');
    expect(storeConfig($active, $dir), 'Restore appearance after capacity test');
    $boundary['colors'] = str_repeat(' ', \CrimsonCore\MAX_SETTINGS - strlen(json_encode($active)) - 1) . '{}';
    expect(storeConfig($boundary, $dir) && strlen(file_get_contents($file)) === \CrimsonCore\MAX_SETTINGS,
        'Accept a complete document at the size limit');
    expect(!storeConfig(['colors'=>$boundary['colors'].' '] + $boundary, $dir),
        'Keep one byte available to disable an active document');
    expect(restoreNative($dir) && readConfig($dir) === [['enabled'=>false] + $boundary, false],
        'The extra byte in false cannot leave the theme enabled');

    $legacy = array_diff_key($boundary, ['idleMotion'=>true, 'motionRate'=>true, 'linkdisklocation'=>true,
        'panelSearch'=>true, ...SCHEME_DEFAULTS]);
    $legacy['colors'] .= str_repeat(' ', \CrimsonCore\MAX_SETTINGS - strlen(json_encode($legacy)));
    $raw = json_encode($legacy);
    file_put_contents($file, $raw);
    expect(readConfig($dir)[0]['enabled'] && file_get_contents($file) === $raw,
        'Upgrade a full-sized previous release in memory only');
    $before = glob("$file.*.bak");
    $smaller = array_replace($active, ['palette'=>'cobalt']);
    $revision = configRevision(readConfig($dir)[0], false, $dir);
    expect(storeConfig($smaller, $dir, revision: $revision) && readConfig($dir) === [$smaller, false],
        'Allow a smaller enabled edit after migration exceeds the snapshot limit');
    $copies = array_diff(glob("$file.*.bak"), $before);
    expect(count($copies) === 1 && file_get_contents(reset($copies)) === $raw,
        'Save the exact original before replacing an oversized migration');
    file_put_contents($file, $raw);
    $before = glob("$file.*.bak");
    expect(restoreNative($dir) && readConfig($dir) === [NATIVE_DEFAULTS, false],
        'Restore even if writing the migrated settings exceeds the size limit');
    $copies = array_diff(glob("$file.*.bak"), $before);
    expect(count($copies) === 1 && file_get_contents(reset($copies)) === $raw,
        'A migrated document that outgrows the limit retains a byte-identical backup');
    expect(storeConfig($active, $dir), 'Restore active fixture');
}

function testHead(string $dir, array $active): void
{
    ob_start();
    head([], [], $dir, pageName: 'Dashboard');
    $dashboard = ob_get_clean();
    expect(str_contains($dashboard, 'dashboard.js'), 'Only the Dashboard gets the chart adapter');
    expect(!str_contains(render($dir), 'dashboard.js'), 'No chart adapter on unrelated pages');
    expect(!str_contains($dashboard, 'apps.css') && !str_contains($dashboard, 'apps.js') && str_contains($dashboard, 'integration.css') &&
        str_contains($dashboard, 'integration.js'), 'Other pages retain integrations without loading store styles');
    $html = render($dir, appsPage: true);
    expect(preg_match("/data-config='([^']+)'/", $html, $m) === 1,
        'Boot script must set the theme dataset');
    $expected = ['crimsonCore' => 'amber', 'crimsonCoreArt' => 'dial', 'crimsonCoreFont' => 'native',
                 'crimsonCoreWordmark' => 'on', 'crimsonCoreCompact' => 'on',
                 'crimsonCoreScan' => 'on', 'crimsonCoreMotion' => 'on', 'crimsonCoreAnimated' => 'on',
                 'crimsonCoreParticles' => 'on', 'crimsonCoreIntensity' => 'subtle', 'crimsonCoreSpeed' => 'normal'];
    foreach (DESIGN_DEFAULTS + \CrimsonCore\INTEGRATION_DEFAULTS + \CrimsonCore\EXTRA_DEFAULTS as $name => $value) {
        if ($name === 'profiles' || $name === 'paletteName' || isset(\CrimsonCore\NEW_INTEGRATIONS[$name])) continue;
        $expected['crimsonCore' . ucfirst($name)] = $value;
    }
    expect(json_decode(htmlspecialchars_decode($m[1], ENT_QUOTES), true, 8, JSON_THROW_ON_ERROR) == $expected, 'Only selected flags are exported');
    preg_match_all('/(?:href|src)="([^"]+)"/', $html, $urls);
    $paths = array_map(fn($url) => parse_url($url, PHP_URL_PATH), $urls[1]);
    $assets = ['tokens.css', 'theme.css', 'views.css', 'integration.css', 'apps.css', 'appearance-base.js', 'integration.js', 'apps.js', 'scenes.js'];
    expect($paths === array_map(fn($s) => '/plugins/crimson-core/' . $s, $assets), 'Asset paths and load order');
    foreach ($urls[1] as $url) {
        $path = basename(parse_url($url, PHP_URL_PATH));
        $hash = substr(hash_file('sha256', __DIR__ . '/../src/' . $path), 0, 16);
        expect($url === '/plugins/crimson-core/' . $path . '?v=' . $hash, 'Stable content version for ' . $path);
    }
    foreach ([[true,false], [false,true], [false,false]] as [$ca,$modern]) {
        expect(storeConfig(['linkca' => $ca, 'linkmodern' => $modern] + $active, $dir), 'Set store integrations');
        $store = render($dir, appsPage: true);
        expect(str_contains($store, 'apps.css') === ($ca || $modern), 'Only load enabled store styles');
        expect(str_contains($store, 'apps.js') === $ca, 'Only CA needs badge classification');
    }
    [$scheduled] = \CrimsonCore\runtimeAssets(['schedule' => 'system', 'linkca' => false, 'linkmodern' => false] + $active, true, false);
    expect(in_array('apps.css', $scheduled, true), 'Scheduled profiles can restore the store');
    expect(storeConfig(['integration' => false] + $active, $dir), 'Disable integration');
    $standalone = render($dir, appsPage: true);
    expect(!str_contains($standalone, 'apps.css') && !str_contains($standalone, 'integration.') && str_contains($standalone, 'theme.css'),
        'Companion styles and script are optional');
    expect(storeConfig($active, $dir), 'Restore preferences after integration test');
}

function testThemeRegistry(string $dir): void
{
    $registry = "$dir/registry";
    $plugins = "$dir/plugins";
    expect(scanThemePlugins($registry, $plugins) === [], 'No plugins registered');
    mkdir($registry);
    mkdir($plugins);
    $manifest = "$dir/installed.plg";
    touch($manifest);
    // Match the Plugin Manager registry, including a versioned installer and
    // two channels of one plugin. A regular file or dangling link is stale.
    foreach (['Aurora-Theme', 'aurora.theme-dev', 'theme.engine', 'Glass-Theme',
              'theme.effects-2.8.12', 'Neoraid', 'aether-glass', 'bongit-theme',
              'dark.theme', 'cyberpunk-theme', 'modern.theme.engine', 'themeui',
              'crimson-core', 'theme.music', 'custom.css', 'unraid-login-style',
              'themeswitch', 'dynamix.day.night', 'modern.appstore', 'theme.engine.helper',
              'future', 'widget', 'link', 'unsafe<name>'] as $name) {
        symlink($manifest, "$registry/$name.plg");
    }
    symlink("$dir/absent", "$registry/unraid-themer.plg");
    touch("$registry/phosphor.theme.plg");
    foreach (['future' => "#### Future\n\nA dark, neon WebGUI theme for Unraid.",
              'widget' => 'Works with any Unraid theme. Adds a themed widget.',
              'crimson-core' => 'A dark theme for Unraid.',
              'unsafe<name>' => 'A theme for Unraid.',
              'stale' => 'A modern theme for Unraid.'] as $name => $text) {
        mkdir("$plugins/$name");
        file_put_contents("$plugins/$name/README.md", $text);
    }
    mkdir("$plugins/link");
    symlink("$plugins/future/README.md", "$plugins/link/README.md");
    expect(scanThemePlugins($registry, $plugins) === [
        'Aether Glass', 'Aurora Theme', 'Cyberpunk Theme', 'Dark Theme', 'future', 'Ginkgo',
        'Glass Theme', 'Modern UI & Theme Engine', 'Neoraid', 'Theme Effects', 'Theme Engine', 'ThemeUI',
    ], 'Only installed WebGUI themes should pause activation');
    unlink("$registry/future.plg");
    expect(!in_array('future', scanThemePlugins($registry, $plugins), true), 'Leftover theme data ignored');
}

function testRecoveryAndPanel(string $dir, array $active): void
{
    $html = render($dir, true);
    foreach (['action="/plugins/crimson-core/save.php"', 'method="post"', 'settings.js', 'settings.css',
              'value="restore"', 'value="save"', 'href="/Settings/CrimsonCore?crimson-core=off"', '>Active<'] as $part) {
        expect(str_contains($html, $part), "Missing settings markup: $part");
    }
    foreach (array_keys(DEFAULTS) as $name) {
        expect(str_contains($html, 'name="' . $name . '"'), "Missing control for $name");
    }
    expect((bool)preg_match('/name="palette" value="amber"\s+checked/', $html), 'Saved palette selected');
    expect((bool)preg_match('/value="dial"\s+selected/', $html), 'Saved artwork selected');
    expect((bool)preg_match('/value="native"\s+selected/', $html), 'Saved typography selected');

    foreach (['yes', 'YES', '1', 'true', 'on'] as $mode) {
        expect(render($dir, false, ['safeMode' => $mode]) === '', "Safe Mode $mode");
    }
    expect(bypass(['safeMode' => 'no'], ['crimson-core' => 'on'], $dir) === '', 'Ordinary requests unaffected');
    expect(render($dir, false, [], ['crimson-core' => 'off']) === '', 'Recovery URL suppresses theme');
    $recovery = render($dir, true, [], ['crimson-core' => 'off']);
    expect(str_contains($recovery, '>Bypassed<') && str_contains($recovery, 'value="restore"'),
        'Preserve access to restore while bypassed');
    expect(render($dir) !== '', 'URL bypass ends on next ordinary request');
    touch("$dir/DISABLE");
    expect(render($dir) === '', 'Persistent recovery switch');
    foreach ([render($dir, true), render($dir, true, ['safeMode' => 'yes'])] as $blocked) {
        expect((bool)preg_match('/<input[^>]*name="enabled"[^>]*\bdisabled\b[^>]*>/', $blocked),
            'Prevent activation while blocked');
        expect(!preg_match('/<input[^>]*name="enabled"[^>]*\bchecked\b/', $blocked),
            'Blocked toggle must reflect inactive theme');
    }
    unlink("$dir/DISABLE");
    expect(readConfig($dir) === [$active, false], 'Recovery paths preserve preferences');
    $revision = configRevision(...readConfig($dir));
    expect(str_contains($blocked, 'data-revision="' . $revision . '"'), 'Bypass retains the stored revision');
    $updated = array_replace($active, ['palette' => 'violet']);
    expect(storeConfig(['enabled' => false] + $updated, $dir, true, $revision), 'Edit paused appearance');
    expect(readConfig($dir) === [$updated, false], 'Paused edits preserve activation');
    expect(restoreNative($dir), 'Restore without resetting appearance');
    try {
        storeConfig($active, $dir, revision: $revision);
        throw new \RuntimeException('Stale save was accepted');
    } catch (StaleConfig $e) {
        expect(readConfig($dir) === [['enabled' => false] + $updated, false], 'Stale edits cannot undo Restore');
    }
    expect(restoreNative($dir), 'Stale rejection releases the lock');
    expect(render($dir) === '' && str_contains(render($dir, true), '>Native theme<'), 'Native state after restore');
}

$dir = sys_get_temp_dir() . '/crimson-core-config-' . bin2hex(random_bytes(12));
$active = ['enabled' => true, 'palette' => 'amber', 'art' => 'dial', 'wordmark' => true, 'font' => 'native',
           'compact' => true, 'glow' => false, 'scan' => true, 'motion' => true] + DEFAULTS;
try {
    validateSchema();
    testCalendarStartup();
    testPersistence($dir, $active);
    testBadConfig($dir, $active);
    testHead($dir, $active);
    testRecoveryAndPanel($dir, $active);
    testThemeRegistry($dir);
    echo "Runtime checks passed: schema, persistence, recovery, head output, theme conflicts and settings.\n";
} finally {
    if (is_dir($dir)) {
        $files = new \RecursiveDirectoryIterator($dir, \FilesystemIterator::SKIP_DOTS);
        foreach (new \RecursiveIteratorIterator($files, \RecursiveIteratorIterator::CHILD_FIRST) as $item) {
            $item->isLink() || !$item->isDir() ? unlink($item->getPathname()) : rmdir($item->getPathname());
        }
        rmdir($dir);
    }
}

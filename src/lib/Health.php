<?php
declare(strict_types=1);

namespace CrimsonCore;

// Snapshots stay beside the preferences on flash. Neither these files nor
// user-provided labels, media, error text or plugin names enter a support report.
function readSnapshot(string $dir, string $kind, ?int &$timestamp = null): ?array
{
    $timestamp = null;
    if (!in_array($kind, ['previous', 'applied'], true) || is_link($dir)) return null;
    $path = "$dir/settings.$kind.json";
    if (is_link($path) || !is_file($path)) return null;
    $stream = @fopen($path, 'rb');
    if (!$stream) return null;
    // Read both fields from the same file even if another save replaces it.
    $timestamp = fstat($stream)['mtime'] ?? null;
    $raw = @stream_get_contents($stream, MAX_SETTINGS + 1);
    fclose($stream);
    return decodeSettings($raw);
}

// Check the actual artwork each look can select, including layered banners,
// rotations and active scheduled looks. Return fixed labels only, never paths
// to uploaded files, profile names, or media contents.
function artworkIssues(array $config, string $dir): array
{
    $issues = [];
    $looks = mediaLooks($config);
    foreach (referencedUploads($config, $looks) as $slot => $_) {
        if (!function_exists(__NAMESPACE__ . '\\readUpload') || !readUpload($slot, $dir)) {
            $issues[] = validFontId($slot) ? 'Uploaded font' : "uploaded $slot image";
        }
    }
    $headers = LOGIN_COMPANION ? [] : array_column($looks, 'art');
/* CC_COMBINED_ONLY */    $login = $config['login'] ? array_column($looks, 'loginArt') : [];/* CC_END_COMBINED */
    if ($config['rotation'] !== 'off') {
        $order = rotationOrder($config);
        if (!LOGIN_COMPANION) array_push($headers, ...$order);
/* CC_COMBINED_ONLY */        if ($config['login'] && $config['rotateLogin'] && $config['rotation'] !== 'session') {
            array_push($login, ...$order);
        }
/* CC_END_COMBINED */    }
    $files = [];
    foreach (array_unique($headers) as $art) {
        if ($art === 'none' || $art === 'upload') continue;
        if ($art === 'tower') {
            $files[] = 'signal-tower';
        } else {
            $files[] = "$art-wide";
            if (!isset(NEW_ART[$art])) $files[] = $art;
        }
    }
/* CC_COMBINED_ONLY */    foreach (array_unique($login) as $art) {
        if ($art !== 'upload') $files[] = "login-$art";
    }
/* CC_END_COMBINED */    if (!LOGIN_COMPANION && in_array(true, array_column($looks, 'wordmark'), true)) $files[] = 'wordmark';
    foreach (LOGIN_COMPANION ? [] : array_unique(array_column($looks, 'ambient')) as $pattern) {
        if ($pattern === 'grain') $files[] = 'grain';
        if (in_array($pattern, ['circuit', 'hex', 'rain', 'terrain'], true)) $files[] = "texture-$pattern";
    }
    // Share the verified inventory scan across Health and both snapshots.
    // Damage to an unrelated scene must not disable an otherwise usable look.
    $damaged = inventoryIssues();
    foreach ($files as $file) {
        if (in_array("assets/$file.svg", $damaged, true)) $issues[] = "$file.svg";
    }
    if ($files && !verifiedInventory()) {
        $issues[] = defined(__NAMESPACE__ . '\\RUNTIME_FILES_HASH') ? 'lib/runtime-files.json' : 'lib/AssetVersions.php';
    }
    return $issues;
}

function recoveryPoint(string $dir, string $kind): array
{
    $snapshot = readSnapshot($dir, $kind, $stamp);
    if (!$snapshot) {
        $exists = !is_link($dir) && (is_link("$dir/settings.$kind.json") || file_exists("$dir/settings.$kind.json"));
        return [null, $exists ? tr('Unreadable or incompatible copy. It cannot be restored.') : tr('No copy saved yet.')];
    }
    $description = date('Y-m-d H:i:s T', $stamp) . ' · ' . ($snapshot['palette'] === 'named' ? $snapshot['paletteName'] : tr(CHOICES['palette'][$snapshot['palette']]))
        . ' · ' . tr(CHOICES['art'][$snapshot['art']])/* CC_COMBINED_ONLY */ . ' · '
        . ($snapshot['login'] ? tr('{art} login', ['art' => tr(CHOICES['loginArt'][$snapshot['loginArt']])]) : tr('Native login'))/* CC_END_COMBINED */;
    // Keep profile references with their current list, including unsaved edits.
    unset($snapshot['enabled'], $snapshot['profiles'], $snapshot['schedule'], $snapshot['clockDay'],
          $snapshot['clockNight'], $snapshot['dayProfile'], $snapshot['nightProfile']);
    $issues = artworkIssues($snapshot + DEFAULTS, $dir);
    if ($issues) return [null, $description . '. ' . tr('Restore unavailable. Missing or damaged {files}.',
        ['files' => implode(', ', array_map(__NAMESPACE__ . '\\tr', $issues))])];
    return [$snapshot, $description];
}

function stageSnapshot(string $dir, string $kind, array $config, ?string &$tmp): bool
{
    $tmp = null;
    if (!in_array($kind, ['previous', 'applied'], true) || is_link($dir) || !validate($config)) return false;
    $path = "$dir/settings.$kind.json";
    if (is_link($path) || (file_exists($path) && !is_file($path))) return false;
    if (readSnapshot($dir, $kind) === $config) return true;
    $data = settingsDocument($config);
    if (strlen($data) > MAX_SETTINGS) return false;
    $tmp = stageDocument($dir, $data, ".$kind-");
    return $tmp !== null;
}

function saveSnapshot(string $dir, string $kind, array $config): bool
{
    if (!stageSnapshot($dir, $kind, $config, $tmp)) return false;
    if ($tmp === null || @rename($tmp, "$dir/settings.$kind.json")) return true;
    @unlink($tmp);
    return false;
}

function calendarIssue(array $config): ?string
{
    return loadModule('Calendar') && !empty(holidayCalendar($config['region'])['events'])
        ? null : 'calendars/' . $config['region'] . '.json';
}

// The renderer owns the login lock. Only promote a successful render if the
// exact same preferences are still current. Never wait on a pending edit.
function rememberApplied(string $dir, array $config): bool
{
    $path = "$dir/.settings.lock";
    if (is_link($dir) || is_link($path) || (file_exists($path) && !is_file($path))) return false;
    $lock = @fopen($path, 'c');
    if (!$lock) return false;
    try {
        if (!flock($lock, LOCK_SH | LOCK_NB)) return false;
        clearstatcache(true);
        return readConfig($dir) === [$config, false] && (!$config['holidays'] || !calendarIssue($config))
            && !inventoryIssues() && !artworkIssues($config, $dir)
            && saveSnapshot($dir, 'applied', $config);
    } finally {
        fclose($lock);
    }
}

/* CC_COMBINED_ONLY */function loginHealthWarning(string $dir): bool
{
    return str_starts_with(loginStatus()['state'] ?? '', 'failed-');
}

/* CC_END_COMBINED */// Optional, bounded installer metadata. Never render changelog text as markup.
function releaseInfo(): array
{
    static $cache;
    if (isset($cache)) return $cache;
    return $cache = readRelease(dirname(__DIR__) . '/release.json');
}

function readRelease(string $file): array
{
    if (is_link($file) || !is_file($file)) return [];
    $raw = (string)@file_get_contents($file, false, null, 0, 1025);
    if (strlen($raw) > 1024) return [];
    $info = json_decode($raw, true, 5);
    $version = $info['version'] ?? null;
    $channel = $info['channel'] ?? null;
    if (!is_string($version) || !preg_match('/^\d{4}\.\d\d\.\d\d(?:\.\d\d)?$/D', $version)
        || !in_array($channel, ['dev', 'main'], true)) return [];
    return ['version'=>$version, 'channel'=>$channel];
}

function installedBuild(string $file = '/var/log/plugins/crimson-core.plg'): array
{
    $start = is_file($file) ? (string)@file_get_contents($file, false, null, 0, 1024) : '';
    preg_match('/\bversion="(\d{4}\.\d\d\.\d\d\.\d\d)"/', $start, $version);
    preg_match('~\bpluginURL="https://raw\.githubusercontent\.com/alexphillips-dev/Crimson-Core/(main|dev)/crimson-core\.plg"~', $start, $channel);
    return ['version' => $version[1] ?? 'unknown', 'channel' => $channel[1] ?? 'unknown'];
}

// Use the catalog's mount checks, in provider preference order. Never export paths.
function folderProviders(string $plugins): array
{
    $found = [];
    $routes = COMPANION_LOCATIONS['linkfv'] + COMPANION_LOCATIONS['linkfvpro'];
    foreach (FOLDER_EDITIONS as $slug=>$label) {
        if (companionPage($plugins, $slug, $routes[$slug])) $found[] = $label;
    }
    return $found;
}

// Only installation, Settings and promotion of a changed recovery point
// pay for hashing. Never trust file names from a damaged inventory.
function verifiedInventory(): array
{
    static $files;
    if (isset($files)) return $files;
    $file = 'lib/runtime-files.json';
    $raw = !missingAssets([$file])
        ? @file_get_contents(dirname(__DIR__) . '/' . $file, false, null, 0, 65536) : false;
    if (!defined(__NAMESPACE__ . '\\RUNTIME_FILES_HASH') || !is_string($raw) ||
        !hash_equals(RUNTIME_FILES_HASH, hash('sha256', $raw))) return $files = [];
    return $files = json_decode($raw, true, 2, JSON_THROW_ON_ERROR);
}

function inventoryIssues(): array
{
    static $issues;
    if (isset($issues)) return $issues;
    if ($files = verifiedInventory()) {
        $issues = [];
        foreach ($files as $name => $hash) {
            $path = dirname(__DIR__) . '/' . $name;
            if (is_link($path) || missingAssets([$name]) ||
                ($hash !== null && @hash_file('sha256', $path) !== $hash)) $issues[] = $name;
        }
        return $issues;
    }
    // Retain the independent page and script checks during repairs.
    $file = 'lib/runtime-files.json';
    $indexed = defined(__NAMESPACE__ . '\\RUNTIME_FILES_HASH');
    $assets = defined(__NAMESPACE__ . '\\ASSET_VERSIONS') ? array_keys(ASSET_VERSIONS) : [];
    return $issues = [$indexed ? $file : 'lib/AssetVersions.php',
        ...missingAssets([$file, 'CrimsonCore.page', 'CrimsonCoreHook.page', ...PORT_ASSETS, ...$assets])];
}

function healthSettings(array $config): array
{
    $settings = array_intersect_key($config, array_flip(['enabled', 'scheme', 'palette', 'surface', 'font', 'art', 'ambient',
        'animated', 'particles', 'reduce', 'performance', 'motionRate', 'idleMotion', 'compact', 'holidays',
        'apps', 'integration', 'login', 'loginArt',
        'loginLayout', 'loginStyle', 'loginMotion', 'holidayMotion']) + LOGIN_MOTION_DEFAULTS);
    // Content-derived font IDs and library labels are private to the server.
    if (validFontId($settings['font'])) $settings['font'] = 'uploaded';
    foreach (INTEGRATION_DEFAULTS as $name => $_) {
        if (is_bool($config[$name])) $settings[$name] = $config[$name];
    }
    return $settings;
}

function healthReport(array $state, string $dir, ?array &$timing = null, array $query = [], array $display = []): array
{
    [$config, $invalid] = pageConfig($dir);
    $artwork = $invalid ? [] : artworkIssues($config, $dir);
    $config = effectiveTheme($config, $dir);
    [, , $essential, $optional] = runtimeAssets($config, false, true);
    $extra = inventoryIssues();
    if ($calendar = calendarIssue($config)) $extra[] = $calendar;
    $missing = array_values(array_unique(array_merge($essential, $optional, /* CC_COMBINED_ONLY */missingLoginAssets($config), /* CC_END_COMBINED */$extra)));
/* CC_COMBINED_ONLY */    $scheduled = loadModule('LoginRecovery') && loginSchedulePresent($dir);
    $login = loginStatus()['state'] ?? '';
/* CC_END_COMBINED */    $official = array_values(array_intersect(themeConflicts(), THEME_PLUGINS));
    $unraid = reportUnraidVersion($state);
    $settings = healthSettings($config);
    $build = releaseInfo() ?: installedBuild();
    $looks = browserLooks($config);
    $timing = timingContext($build, $unraid, $config, $display, $looks);
    // Only the local Health UI gets sanitized WebGUI choices for each OS mode.
    foreach ($looks as $slot=>$look) $timing['looks'][$slot] = healthSettings($look);
    $serverBypass = bypass($state, [], $dir) !== '';
    $recovery = pageRecovery($query);
    return $build + [
        'sessionPaused' => sessionPaused(),
        'unraid' => $unraid,
        'folderView' => folderProviders(dirname(__DIR__, 2)),
        'preferences' => $invalid ? 'unreadable' : (is_file("$dir/settings.json") ? 'valid' : 'absent'),
        'conflicts' => $official, 'unlistedConflicts' => count(themeConflicts()) - count($official),
        'bypassed' => $serverBypass || $recovery,
        'serverBypassed' => $serverBypass,
        'pageRecovery' => $recovery,
        'missingAssets' => $missing,
        'artworkIssues' => $artwork,
/* CC_COMBINED_ONLY */        'login' => in_array($login, ['active', 'paused', 'native', 'failed-layout', 'failed-style',
            'failed-render', 'failed-schedule', 'failed-settings'], true) ? $login : 'unchecked',
        'scheduleFile' => $scheduled,
/* CC_END_COMBINED */        'settings' => $settings,
    ];
}

function healthPanel(array $state, string $dir, array $query, array $display): void
{
    if (PHP_SAPI === 'cli') {
        echo '<p>', esc(tr('Health checks and recovery snapshots are available on the installed server.')), '</p>';
        return;
    }
    $report = healthReport($state, $dir, $timing, $query, $display);
    $settings = $report['settings'];
/* CC_COMBINED_ONLY */    $expected = $settings['enabled'] && $settings['login'];/* CC_END_COMBINED */
    $conflicts = count($report['conflicts']) + $report['unlistedConflicts'];
/* CC_COMBINED_ONLY */    $loginFailed = str_starts_with($report['login'], 'failed-');
    $canRepair = ($expected || $loginFailed) && $report['preferences'] === 'valid'
        && !array_intersect(['save.php', 'lib/Login.php', 'lib/LoginRecovery.php', 'login-sync.php', 'health.js'], $report['missingAssets']);
/* CC_END_COMBINED */    $rows = [
        'Plugin' => $report['version'] . ' · ' . $report['channel'],
        'Browser session' => $report['sessionPaused'] ? tr('Paused until sign-out') : tr('Using server settings'),
        'Preferences' => tr(ucfirst($report['preferences'])),
        'WebGUI hook' => in_array('CrimsonCoreHook.page', $report['missingAssets'], true) ? tr('Missing') : tr('Installed'),
        'Theme conflicts' => $conflicts ? tr('{count} detected', ['count' => $conflicts]) : tr('None detected'),
        'Runtime assets' => $report['missingAssets'] ? tr('Missing or damaged {files}', ['files' => implode(', ', $report['missingAssets'])]) : tr('Available'),
        'Selected artwork' => $report['preferences'] !== 'valid' ? tr('Unchecked') :
            ($report['artworkIssues'] ? tr('Missing or damaged {files}',
                ['files' => implode(', ', array_map(__NAMESPACE__ . '\\tr', $report['artworkIssues']))]) : tr('Available')),
/* CC_COMBINED_ONLY */        'Last login sync' => tr(ucfirst(str_replace('-', ' ', $report['login']))),
        'Login schedule file' => $report['scheduleFile'] ? tr('Present') : ($expected ? tr('Missing') : tr('Not needed')),
/* CC_END_COMBINED */        'Plugin integration' => $settings['integration'] ? tr('Enabled') : tr('Disabled'),
    ];
    if (loadModule('Companions')) {
        $catalog = integrationCatalog();
        $installed = array_filter($catalog, static fn($item) => $item['installed']);
        $enabled = $settings['integration'] ? count(array_filter(array_intersect_key($settings, $installed))) : 0;
        $rows['Companion plugins'] = tr('{enabled} of {total} enabled · {attention} need review', [
            'enabled' => $enabled, 'total' => count($installed),
            'attention' => count(array_filter($catalog, static fn($item) => $item['attention'])),
        ]);
    }
    if ($report['folderView']) {
        $rows['FolderView'] = implode(', ', $report['folderView']);
        $adapter = $report['folderView'][0] === 'Pro' ? 'linkfvpro' : 'linkfv';
        $rows['Adapter priority'] = !$settings['integration'] || !$settings[$adapter] ? tr('Disabled') :
            tr('FolderView {edition} when loaded', ['edition' => $report['folderView'][0]]);
    }
    $json = static fn(array $data): string => esc(json_encode($data, JSON_THROW_ON_ERROR | JSON_HEX_TAG));
    ?>
    <section id="crimson-core-health" data-report="<?= $json($report) ?>"
             data-context="<?= $json($timing) ?>">
      <h3><?= esc(tr('Theme health')) ?></h3>
      <dl>
        <?php foreach ($rows as $title => $value): ?>
          <dt><strong><?= esc(tr($title)) ?></strong></dt><dd><?= esc($value) ?></dd>
        <?php endforeach; ?>
      </dl>
      <?php if (count($report['folderView']) > 1): ?>
        <p><?= esc(tr('Multiple FolderView providers detected. Crimson Core uses one adapter per page, preferring Plus when present.')) ?></p>
      <?php endif; ?>
      <?php if ($report['missingAssets']): ?>
        <p><?= esc(tr('Reinstall Crimson Core from Plugins to replace missing files.')) ?></p>
      <?php endif; ?>
      <?php /* CC_COMBINED_ONLY */if ($canRepair && ($loginFailed || !$report['scheduleFile'])): ?>
        <p><?= esc(tr('Check the login artwork, then choose Repair login styling. Turn off login styling to use Unraid’s sign-in page.')) ?></p>
      <?php endif; /* CC_END_COMBINED */ ?>
      <?php if (missingAssets(['health.js'])): ?>
        <p><?= esc(tr('Reinstall to restore the diagnostic and recovery controls.')) ?></p>
      <?php else: ?>
        <div data-health-src="<?= asset('health.js') ?>" inert>
        <?php /* CC_COMBINED_ONLY */if ($canRepair): ?>
          <button type="button" data-repair-login><?= esc(tr('Repair login styling')) ?></button>
        <?php endif; /* CC_END_COMBINED */ ?>
        <?php if ($settings['enabled'] && !$conflicts && !$report['bypassed'] && !$report['sessionPaused']
            && !array_intersect([...WEBGUI_STYLES, ...WEBGUI_SCRIPTS, 'CrimsonCoreHook.page', 'timing.js'], $report['missingAssets'])): ?>
          <h3><?= esc(tr('Page load timing')) ?></h3>
          <small><?= esc(tr('Keep the list visible until the result appears, then return in this tab for details. The second frame after row insertion estimates when the list appears. Wait times include the network. Cache hints, transfer sizes, long tasks and FolderView events depend on browser and plugin support. Diagnostics include this tab’s timings and counts without URLs or row names.')) ?></small>
          <p><a href="/Docker?crimson-core-timing=1"><?= esc(tr('Measure Docker')) ?></a> ·
             <a href="/VMs?crimson-core-timing=1"><?= esc(tr('Measure VMs')) ?></a></p>
          <?php if (!in_array('compare.js', $report['missingAssets'], true)): ?>
            <h3><?= esc(tr('Performance comparison')) ?></h3>
            <small><?= esc(tr('Compare three visits per mode in this tab. Native skips Crimson Core for that visit only. Other plugins stay active. Save or discard edits first and keep this tab visible for all six visits.')) ?></small>
            <div class="cc-compare-buttons">
              <button type="button" data-compare-list="Docker"><?= esc(tr('Compare Docker')) ?></button>
              <button type="button" data-compare-list="VMs"><?= esc(tr('Compare VMs')) ?></button>
            </div>
            <p role="status" id="cc-compare-status"></p>
          <?php endif; ?>
        <?php endif; ?>
        <div id="cc-timings" hidden>
          <div></div>
          <button type="button" data-report-action="clear"><?= esc(tr('Clear timings')) ?></button>
        </div>
        <button type="button" data-report-action="copy"><?= esc(tr('Copy diagnostics')) ?></button>
        <button type="button" data-report-action="download"><?= esc(tr('Download diagnostics')) ?></button>
        <small><?= esc(tr('Includes versions, browser family, viewport, theme options and check results. Excludes server names, addresses, account details, profiles and uploaded files.')) ?></small>
        <details id="cc-issue">
          <summary><?= esc(tr('Report an issue')) ?></summary>
          <p><?= esc(tr('Preview diagnostics here. GitHub opens a blank form. Nothing is attached or submitted automatically.')) ?></p>
          <button type="button" data-report-action="preview"><?= esc(tr('Preview diagnostics')) ?></button>
          <pre hidden tabindex="0"></pre>
          <div>
            <?php foreach (['bug_report'=>'Bug', 'plugin_compatibility'=>'Plugin compatibility',
                'performance_issue'=>'Performance issue', 'installation_update'=>'Installation or update',
                'support_troubleshooting'=>'Troubleshooting', 'feature_request'=>'Feature request'] as $template=>$title): ?>
              <a target="_blank" rel="noopener noreferrer" href="https://github.com/alexphillips-dev/Crimson-Core/issues/new?template=<?= $template ?>.yml"><?= esc(tr($title)) ?> ↗</a>
            <?php endforeach; ?>
          </div>
        </details>
        <h3><?= esc(tr('Recover appearance')) ?></h3>
        <p><?= esc(tr('Preview a saved appearance before selecting Save changes. The enable switch, saved profiles and day/night schedule stay as they are.')) ?></p>
        <?php foreach (['previous' => 'Previous appearance', 'applied' => 'Last good appearance'] as $kind => $title):
          [$snapshot, $details] = recoveryPoint($dir, $kind); ?>
          <div>
            <button type="button" aria-describedby="cc-copy-<?= $kind ?>" <?= $snapshot ? 'data-snapshot="' . $json($snapshot) . '"' : 'disabled' ?>><?= esc(tr($title)) ?></button>
            <small id="cc-copy-<?= $kind ?>">
              <?= esc($kind === 'previous' ? tr('Before the last settings change.') : tr('After a successful theme sync.')) ?>
              <?= esc($details) ?>
            </small>
          </div>
        <?php endforeach; ?>
        <?php /* CC_COMBINED_ONLY */ ?>
        <button type="button" data-snapshot="<?= $json(['login' => false]) ?>"><?= esc(tr('Use native login')) ?></button>
        <button type="button" data-snapshot="<?= $json(LOGIN_DEFAULTS) ?>"><?= esc(tr('Reset login design')) ?></button>
        <?php /* CC_END_COMBINED */ ?>
        <small><?= esc(tr('Times use the server’s time zone. Copies reference the current uploaded images and fonts. Replace missing uploads or reinstall missing bundled artwork, then reload Settings.')) ?></small>
        <p role="status" id="crimson-core-health-message"></p>
        </div>
      <?php endif; ?>
    </section>
    <?php
}

// Used by loadHealth() to detect incomplete optional installations.
const HEALTH_READY = true;

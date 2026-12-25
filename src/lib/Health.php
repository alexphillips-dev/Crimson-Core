<?php
declare(strict_types=1);

namespace CrimsonCore;

// Snapshots stay beside the preferences on flash. Neither these files nor
// user-provided labels, media, error text or plugin names enter a support report.
function readSnapshot(string $dir, string $kind): ?array
{
    if (!in_array($kind, ['previous', 'applied'], true) || is_link($dir)) return null;
    $path = "$dir/settings.$kind.json";
    if (is_link($path) || !is_file($path)) return null;
    $raw = @file_get_contents($path, false, null, 0, MAX_SETTINGS + 1);
    if (!is_string($raw) || strlen($raw) > MAX_SETTINGS) return null;
    return validate(json_decode($raw, true, 8));
}

function saveSnapshot(string $dir, string $kind, array $config): bool
{
    if (!in_array($kind, ['previous', 'applied'], true) || is_link($dir) || !validate($config)) return false;
    $path = "$dir/settings.$kind.json";
    if (is_link($path) || (file_exists($path) && !is_file($path))) return false;
    if (readSnapshot($dir, $kind) === $config) return true;
    $data = json_encode($config, JSON_THROW_ON_ERROR);
    if (strlen($data) > MAX_SETTINGS) return false;
    $tmp = $dir . '/.new-' . bin2hex(random_bytes(10));
    $handle = @fopen($tmp, 'xb');
    if (!$handle) return false;
    try {
        $written = @fwrite($handle, $data) === strlen($data) && @fflush($handle);
        return @fclose($handle) && $written && @file_get_contents($tmp) === $data && @rename($tmp, $path);
    } finally {
        if (is_file($tmp)) @unlink($tmp);
    }
}

function loginHealthWarning(string $dir): bool
{
    return str_starts_with(loginStatus()['state'] ?? '', 'failed-');
}

function loginStatus(): array
{
    // Runtime swaps clear the RAM cache. A failed schedule can be detected
    // from the next Settings visit, without depending on a query parameter.
    $file = dirname(__DIR__) . '/.login-status';
    if (!is_file($file) || is_link($file)) return [];
    $value = json_decode((string)@file_get_contents($file, false, null, 0, 1024), true, 4);
    return is_array($value) && is_string($value['state'] ?? null) ? $value : [];
}

function installedBuild(string $file = '/var/log/plugins/crimson-core.plg'): array
{
    $start = is_file($file) ? (string)@file_get_contents($file, false, null, 0, 1024) : '';
    preg_match('/\bversion="(\d{4}\.\d\d\.\d\d\.\d\d)"/', $start, $version);
    preg_match('~\bpluginURL="https://raw\.githubusercontent\.com/alexphillips-dev/Crimson-Core/(main|dev)/crimson-core\.plg"~', $start, $channel);
    return ['version' => $version[1] ?? 'unknown', 'channel' => $channel[1] ?? 'unknown'];
}

function healthReport(array $state, string $dir): array
{
    [$config, $invalid] = readConfig($dir);
    $config = effectiveTheme($config, $dir);
    [, , $essential, $optional] = runtimeAssets($config, false, true);
    $missing = array_values(array_unique(array_merge($essential, $optional, missingLoginAssets($config),
        missingAssets(['CrimsonCore.page', 'CrimsonCoreHook.page', 'health.js']))));
    $job = "$dir/login.cron";
    $scheduled = !is_link($dir) && !is_link($job) && is_file($job)
        && trim((string)@file_get_contents($job, false, null, 0, 512)) ===
            '* * * * * /usr/bin/php /usr/local/emhttp/plugins/crimson-core/login-sync.php';
    $login = loginStatus()['state'] ?? '';
    $official = array_values(array_intersect(themeConflicts(), THEME_PLUGINS));
    $version = $state['version'] ?? '';
    $unraid = is_string($version) && preg_match('/^\d+\.\d+(?:\.\d+)?(?:-(?:rc|beta)\d+)?$/Di', $version)
        ? $version : 'unknown';
    $settings = array_intersect_key($config, array_flip(['enabled', 'palette', 'surface', 'font', 'art', 'ambient',
        'animated', 'particles', 'reduce', 'compact', 'holidays', 'apps', 'integration', 'login', 'loginArt',
        'loginLayout', 'loginStyle', 'loginMotion']));
    foreach (INTEGRATION_DEFAULTS as $name => $_) {
        if (is_bool($config[$name])) $settings[$name] = $config[$name];
    }
    return installedBuild() + [
        'unraid' => $unraid,
        'preferences' => $invalid ? 'unreadable' : (is_file("$dir/settings.json") ? 'valid' : 'absent'),
        'conflicts' => $official, 'unlistedConflicts' => count(themeConflicts()) - count($official),
        'bypassed' => bypass($state, [], $dir) !== '',
        'missingAssets' => $missing,
        'login' => in_array($login, ['active', 'paused', 'native', 'failed-layout', 'failed-style',
            'failed-render', 'failed-schedule', 'failed-settings'], true) ? $login : 'unchecked',
        'scheduleFile' => $scheduled,
        'settings' => $settings,
    ];
}

function healthPanel(array $state, string $dir): void
{
    if (PHP_SAPI === 'cli') {
        echo '<p>Health checks and recovery snapshots are available on the installed server.</p>';
        return;
    }
    $report = healthReport($state, $dir);
    $settings = $report['settings'];
    $expected = $settings['enabled'] && $settings['login'];
    $conflicts = count($report['conflicts']) + $report['unlistedConflicts'];
    $rows = [
        'Plugin' => $report['version'] . ' · ' . $report['channel'],
        'Preferences' => ucfirst($report['preferences']),
        'WebGUI hook' => in_array('CrimsonCoreHook.page', $report['missingAssets'], true) ? 'Missing' : 'Installed',
        'Theme conflicts' => $conflicts ? "$conflicts detected" : 'None detected',
        'Runtime assets' => $report['missingAssets'] ? 'Missing ' . implode(', ', $report['missingAssets']) : 'Available',
        'Last login sync' => ucfirst(str_replace('-', ' ', $report['login'])),
        'Login schedule file' => $report['scheduleFile'] ? 'Present' : ($expected ? 'Missing' : 'Not needed'),
        'Plugin integration' => $settings['integration'] ? 'Enabled' : 'Disabled',
    ];
    $json = static fn(array $data): string => esc(json_encode($data, JSON_THROW_ON_ERROR | JSON_HEX_TAG));
    ?>
    <section id="crimson-core-health" data-report="<?= $json($report) ?>">
      <h3>Theme health</h3>
      <dl>
        <?php foreach ($rows as $title => $value): ?>
          <dt><strong><?= esc($title) ?></strong></dt><dd><?= esc($value) ?></dd>
        <?php endforeach; ?>
      </dl>
      <?php if ($report['missingAssets']): ?>
        <p>Reinstall Crimson Core from Plugins to replace missing files.</p>
      <?php endif; ?>
      <?php if (str_starts_with($report['login'], 'failed-') || ($expected && !$report['scheduleFile'])): ?>
        <p>Check the login artwork and save again to retry. Turn off login styling to use Unraid’s sign-in page.</p>
      <?php endif; ?>
      <?php if (missingAssets(['health.js'])): ?>
        <p>Reinstall to restore the diagnostic and recovery controls.</p>
      <?php else: ?>
        <button type="button" data-report-action="copy">Copy diagnostics</button>
        <button type="button" data-report-action="download">Download diagnostics</button>
        <small>Includes versions, browser family, viewport, theme options and check results.
          Excludes server names, addresses, account details, profiles and uploaded files.</small>
        <h3>Recover appearance</h3>
        <p>Preview a saved appearance before selecting Save changes. The enable switch, saved profiles and day/night schedule stay as they are.</p>
        <?php foreach (['previous' => 'Previous appearance', 'applied' => 'Last good appearance'] as $kind => $title):
          $snapshot = readSnapshot($dir, $kind);
          // Keep profile references with their current list, including unsaved edits.
          if ($snapshot) unset($snapshot['enabled'], $snapshot['profiles'], $snapshot['schedule'],
              $snapshot['clockDay'], $snapshot['clockNight'], $snapshot['dayProfile'], $snapshot['nightProfile']); ?>
          <button type="button" <?= $snapshot ? 'data-snapshot="' . $json($snapshot) . '"' : 'disabled' ?>><?= esc($title) ?></button>
        <?php endforeach; ?>
        <button type="button" data-snapshot="<?= $json(['login' => false]) ?>">Use native login</button>
        <button type="button" data-snapshot="<?= $json(LOGIN_DEFAULTS) ?>">Reset login design</button>
        <small>Snapshots become available after a successful save. They contain appearance settings, excluding uploaded image data.</small>
        <p role="status" id="crimson-core-health-message"></p>
        <script defer src="<?= asset('health.js') ?>"></script>
      <?php endif; ?>
    </section>
    <?php
}

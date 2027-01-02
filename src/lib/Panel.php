<?php
declare(strict_types=1);

namespace CrimsonCore;

function esc(string $value): string
{
    return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

// Group identical calendar memberships so old CSV exclusions can be
// migrated by the editor without fetching every regional JSON file.
function legacyHolidayGroups(): string
{
    $groups = [];
    foreach (HOLIDAY_EVENTS as $region => $list) {
        $legacy = array_intersect(array_keys(HOLIDAY_LABELS), explode(',', $list));
        $groups[implode(',', $legacy)][] = $region;
    }
    return esc(json_encode($groups, JSON_THROW_ON_ERROR));
}

function searchLabel(string $title): string
{
    return uiLocale() === 'en' ? '' : ' data-cc-english="' . esc($title) . '"';
}

function toggle(array $config, string $name, string $title, string $help, bool $disabled = false): void
{
    // Keep repeated controls free of whitespace-only DOM nodes.
    ?><label class="crimson-core-option"<?= searchLabel($title) ?>><span><strong><?=
        esc(tr($title))
    ?></strong><small><?= esc(tr($help)) ?></small></span><input
        type="checkbox" name="<?= esc($name) ?>" role="switch"
        <?= $name === 'enabled' && themeConflicts() ? 'aria-describedby="crimson-core-conflict"' : '' ?>
        <?= $config[$name] ? 'checked' : '' ?> <?= $disabled ? 'disabled' : '' ?>></label><?php
}

function dropdown(array $config, string $name, string $title, ?array $fonts = null, ?array $choices = null): void
{
    ?><label class="crimson-core-option"<?= searchLabel($title) ?>><strong><?=
        esc(tr($title))
    ?></strong><select name="<?= esc($name) ?>"><?php
        if ($fonts !== null): ?>
          <optgroup label="<?= esc(tr('Uploaded fonts')) ?>" <?= $fonts ? '' : 'hidden' ?>>
            <?php foreach ($fonts as $id => $font): ?>
              <option value="<?= esc($id) ?>"<?= $name === 'font' ? ' data-revision="' . esc($font['revision']) . '"' : '' ?>
                      <?= $config[$name] === $id ? 'selected' : '' ?>><?= esc(str_starts_with($id,'font-') ? $font['name'] : tr($font['name'])) ?></option>
            <?php endforeach; ?>
          </optgroup>
          <?php if (validFontId($config[$name]) && !isset($fonts[$config[$name]])): ?>
            <option selected disabled value="<?= esc($config[$name]) ?>"><?= esc(tr('Missing uploaded font')) ?></option>
          <?php endif; ?>
        <?php endif;
        $groups = $name === 'region' ? [
            ''=>'international', 'North America'=>'ca mx us', 'South America'=>'ar br',
            'Europe'=>'at be dk fi fr de ie it nl no pl pt es se ch gb', 'Africa'=>'za',
            'Asia'=>'cn in jp ph sg kr tw', 'Oceania'=>'au nz',
        ] : [''=>null];
        foreach ($groups as $group=>$codes):
            $options = $choices ?? CHOICES[$name];
            if ($codes) {
                $options = array_intersect_key($options, array_flip(explode(' ', $codes)));
                uasort($options, static fn($a,$b)=>strcasecmp(tr($a),tr($b)));
            }
            if ($group): ?><optgroup label="<?= esc(tr($group)) ?>"><?php endif;
            foreach ($options as $id => $label):
                ?><option value="<?= esc((string)$id) ?>" <?= (string)$config[$name] === (string)$id ? 'selected' : '' ?>><?=
                    esc(tr($label))
                ?></option><?php
            endforeach;
            if ($group): ?></optgroup><?php endif;
        endforeach;
    ?></select></label><?php
}

function temperatureControls(array $config, array $display, array $optional): void
{
    $limits = loadModule('Temperatures') ? temperatureLimits($display, includeCapacity: true) : [];
    ?>
    <div id="cc-temps" data-limits="<?= esc(json_encode($limits)) ?>"
         <?php if (!array_intersect(TEMPERATURE_ASSETS, $optional)): ?>
         data-thermal="<?= asset('temperatures.js') ?>" data-thermal-css="<?= asset('temperatures.css') ?>"
         <?php endif; ?>>
      <h3><?= esc(tr('Temperature display')) ?></h3>
      <?php toggle($config, 'tempEnabled', 'Temperature colors', 'Color the readings on Main and Dashboard. Native alerts still take priority.'); ?>
      <div class="cc-temperature-options">
        <?php dropdown($config, 'tempStyle', 'Color style'); ?>
        <div class="cc-row cc-sensor-row">
          <label class="crimson-core-option"><strong><?= esc(tr('Sample temperatures')) ?></strong>
            <select id="cc-temp-sensor" aria-controls="cc-temp-preview">
              <?php foreach (TEMP_SENSORS as $key => $title): ?>
                <option value="<?= $key ?>"><?= esc(tr($title)) ?></option>
              <?php endforeach; ?>
            </select>
          </label>
        </div>
        <div id="cc-temp-preview" aria-live="polite"></div>
        <div class="cc-temperature-rules">
          <?php dropdown($config, 'tempLimits', 'Temperature thresholds'); ?>
          <small><?= esc(tr('Use Unraid drive limits where available. Custom ranges only change the display, never server alerts.')) ?></small>
          <div class="cc-temperature-limits">
            <strong>°C</strong><strong><?= esc(tr('Warning')) ?></strong><strong><?= esc(tr('Critical')) ?></strong>
            <?php foreach (TEMP_SENSORS as $sensor => $title): ?>
              <span><?= esc(tr($title)) ?></span>
              <?php foreach (['Warn'=>'Warning','Crit'=>'Critical'] as $suffix => $label): $name=$sensor.$suffix; ?>
                <input type="number" name="<?= $name ?>" min="1" max="150" step="1" required
                       aria-label="<?= esc(tr($title).' · '.tr($label)) ?> °C" value="<?= $config[$name] ?>">
              <?php endforeach; ?>
            <?php endforeach; ?>
          </div>
          <?php
            toggle($config, 'tempBlend', 'Smooth color transitions', 'Blend nearby temperatures without animation.');
            toggle($config, 'tempGlow', 'Warning glow', 'Highlight warm and critical readings with a subtle glow.');
            toggle($config, 'tempBold', 'Bold critical temperatures', 'Give critical readings extra weight.');
            toggle($config, 'tempMute', 'Muted temperature units', 'Keep the unit quieter than the number.');
          ?>
        </div>
      </div>
    </div>
    <?php
}

function capacityNumber(array $config, string $name, string $label, string $unit): void
{
    [$min, $max] = CAPACITY_RANGES[$name];
    ?><label<?= searchLabel($label) ?>><strong><?= esc(tr($label)) ?> (<?= $unit ?>)</strong><input
        name="<?= $name ?>" type="number" min="<?= $min ?>" max="<?= $max ?>" step="1" required
        value="<?= $config[$name] ?>"></label><?php
}

function capacityControls(array $config): void
{
    ?>
    <div id="cc-capacity">
      <h3><?= esc(tr('Storage capacity display')) ?></h3>
      <?php toggle($config, 'capEnabled', 'Storage capacity colors', 'Style drive and pool usage on Main and Dashboard.'); ?>
      <div class="cc-cap-options">
        <?php dropdown($config, 'capStyle', 'Capacity style'); ?>
        <div id="cc-cap-preview" aria-label="<?= esc(tr('Sample storage usage')) ?>" role="group"></div>
        <div class="cc-cap-rules">
          <?php
            dropdown($config, 'capColor', 'Capacity colors');
            dropdown($config, 'capLimits', 'Capacity thresholds');
          ?>
          <small><?= esc(tr('Follow Unraid’s disk limits or choose custom display thresholds. Server alerts stay unchanged.')) ?></small>
          <div class="cc-cap-limits"><?php
            capacityNumber($config, 'capWarn', 'Warning', '%');
            capacityNumber($config, 'capCrit', 'Critical', '%');
          ?></div>
          <?php toggle($config, 'capAbsolute', 'Low free space warning', 'Also highlight drives at or below a fixed amount of free space.'); ?>
          <div class="cc-cap-absolute"><?php capacityNumber($config, 'capGB', 'Minimum free space', 'GB'); ?></div>
          <?php
            toggle($config, 'capBlend', 'Blend capacity colors', 'Use gradual color changes across the spectrum.');
            toggle($config, 'capUsed', 'Show Used meter', 'Indicate how much storage is in use.');
            toggle($config, 'capFree', 'Show Free meter', 'Indicate how much storage is available.');
            toggle($config, 'capTint', 'Color Free values', 'Use the capacity color for remaining space.');
            toggle($config, 'capMute', 'Muted storage units', 'Keep the unit quieter than the number.');
            toggle($config, 'capBold', 'Bold critical capacity', 'Give critical readings extra weight.');
            toggle($config, 'capGlow', 'Critical glow', 'Add a subtle glow at critical usage.');
            toggle($config, 'capPercent', 'Show percentages', 'Include the percentage alongside storage values.');
            toggle($config, 'capTips', 'Capacity tooltips', 'Show storage details and thresholds on hover.');
          ?>
        </div>
      </div>
    </div>
    <?php
}

function workloadExamples(): void
{
    ?>
    <?php foreach ([
        'Docker'=>[['Media','Running','bridge','1.2 GB'],['Search','Running','br0','308 MB'],['Backup','Stopped','host','—']],
        'VMs'=>[['Ubuntu','Running','4 vCPU','8 GB'],['Windows','Paused','8 vCPU','16 GB'],['Lab','Stopped','2 vCPU','4 GB']]
    ] as $type=>$rows): ?>
      <template id="cc-example-<?= $type ?>">
        <?php foreach ($rows as [$name,$workloadState,$network,$memory]): ?>
          <div class="crimson-core-sample-row cc-work">
            <b><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="<?= $type === 'Docker' ? 'M12 2 3 7v10l9 5 9-5V7Z M3 7l9 5 9-5M12 12v10' : 'M3 4h18v13H3zM12 17v4M7 21h10' ?>"/></svg><?= esc(tr($name)) ?></b>
            <span class="<?= $workloadState === 'Running' ? 'crimson-core-ok' : ($workloadState === 'Paused' ? 'crimson-core-check' : 'crimson-core-neutral') ?>"><?= esc(tr($workloadState)) ?></span>
            <span><?= esc($network) ?></span><span><?= esc($memory) ?></span>
          </div>
        <?php endforeach; ?>
      </template>
    <?php endforeach; ?>
    <?php
}

function widgetControls(array $config): void
{
    ?><div id="cc-widgets"><h3><?= esc(tr('Dashboard widgets')) ?></h3><?php
    toggle($config, 'widgeticons', 'Widget icons', 'Show decorative Dashboard icons. Status indicators and controls stay visible.');
    dropdown($config, 'widgetgap', 'Widget spacing');
    dropdown($config, 'widgetLine', 'Widget accent line');
    dropdown($config, 'graph', 'Graph style');
    toggle($config, 'widgetAlerts', 'Usage highlights', 'Highlight CPU and memory usage at these percentages. Server alerts stay unchanged.');
    foreach (['cpuWarm'=>'CPU warning', 'cpuHot'=>'CPU critical', 'ramWarm'=>'Memory warning', 'ramHot'=>'Memory critical'] as $name=>$title):
        [$min, $max] = WIDGET_RANGES[$name];
        ?><label class="crimson-core-option"<?= searchLabel($title) ?>><strong><?= esc(tr($title)) ?> (%)</strong><input
            type="number" name="<?= $name ?>" min="<?= $min ?>" max="<?= $max ?>" step="1" required
            value="<?= $config[$name] ?>"></label><?php
    endforeach;
    ?></div><?php
}

function slider(array $config, string $name, string $title, ?array $range = null): void
{
    [$min, $max] = $range ?? RANGES[$name];
    ?><label class="crimson-core-option"<?= searchLabel($title) ?>><strong><?= esc(tr($title)) ?></strong><span
        class="crimson-core-slider"><input type="range" name="<?= esc($name) ?>" min="<?= $min ?>" max="<?= $max ?>"
        value="<?= $config[$name] ?>"><output><?= $config[$name] ?>%</output></span></label><?php
}

// Check the optional runtime before including any of its PHP. In particular,
// mixing in a pre-split library can cause an uncatchable redeclaration.
// Only inspect fixed entry points, never paths supplied by the inventory.
function editorFilesReady(string $root): bool
{
    $read = static function (string $name, int $limit) use ($root): string {
        $path = "$root/$name";
        if (is_link($path) || !is_file($path)) return '';
        $data = (string)@file_get_contents($path, false, null, 0, $limit + 1);
        return strlen($data) <= $limit ? $data : '';
    };
    if (trim($read('.crimson-core-login', 64)) !== 'Crimson Core Login') return false;
    $raw = $read('lib/runtime-files.json', 65536);
    $index = $read('lib/AssetVersions.php', 8192);
    if (!$raw || !str_starts_with($index, "<?php\nnamespace CrimsonCoreLogin;\nconst RUNTIME_FILES_HASH = '"
        . hash('sha256', $raw) . "';\n")) return false;
    $files = json_decode($raw, true, 2);
    foreach (['panel.php', 'save.php', 'picture.php', 'login-sync.php', 'lib/LoginEditor.php',
              'lib/Theme.php', 'lib/Recovery.php', 'lib/Companion.php', 'lib/LoginRecovery.php',
              'lib/Login.php', 'lib/Uploads.php', 'lib/Profiles.php', 'lib/Integrations.php',
              'lib/Locale.php', 'lib/Conflicts.php', 'lib/Calendar.php', 'lib/CalendarIndex.php',
              'lib/Companions.php', 'lib/Health.php', 'native.js', 'login-motion.js', 'gallery.js',
              'holiday-preview.js', 'login-preview.js', 'login.css', 'login-palettes.json',
              'login-holidays.json'] as $name) {
        $path = "$root/$name";
        if (!is_string($files[$name] ?? null) || is_link($path) || !is_file($path) ||
            @hash_file('sha256', $path) !== $files[$name]) return false;
    }
    return true;
}

// Only the optional package provides the editor. Load it on Settings
// requests, never in the global WebGUI hook or the Core settings writer.
function installedEditor(): ?array
{
    $root = dirname(__DIR__, 2) . '/crimson-core-login';
    if (is_link($root) || is_link("$root/lib") || !function_exists(__NAMESPACE__ . '\\readRelease')) return null;
    $release = readRelease("$root/release.json");
    if (!$release || !editorFilesReady($root)) return null;
    ob_start();
    try {
        require_once "$root/lib/LoginEditor.php";
        return LoginEditor::connect($release);
    } catch (\Throwable) {
        return null;
    } finally {
        ob_end_clean();
    }
}

function loginCompanion(array $release): void
{
    $root = dirname(__DIR__, 2) . '/crimson-core-login';
    $channel = $release['channel'] ?? '';
    $repair = is_dir($root);
    ?>
    <div class="cc-companion">
        <div class="cc-companion-title">
          <strong>Crimson Core Login</strong>
          <span><?= esc(tr($repair ? 'Repair needed' : 'Not installed')) ?></span>
        </div>
        <?php if ($repair): ?>
          <span><?= esc(tr('Update both plugins and reload Settings. If the problem persists, check the login preferences.')) ?></span>
          <?php if (is_file("$root/panel.php")): ?>
            <a href="/plugins/crimson-core-login/panel.php?recovery=1"><?= esc(tr('Login recovery')) ?></a>
          <?php endif; ?>
        <?php else: ?>
          <span><?= esc(tr('This optional plugin changes the sign-in page for everyone on this server. Unraid still handles authentication.')) ?></span>
          <div class="cc-login-features">
            <div>
              <strong><?= esc(tr('16 animated scenes')) ?></strong>
              <small><?= esc(tr('Choose a background or upload your own. Preview the panel position, style and dimming on desktop and phone.')) ?></small>
            </div>
            <div>
              <strong><?= esc(tr('57 holiday scenes')) ?></strong>
              <small><?= esc(tr('Enable Holidays to follow your Core calendar and skipped dates. Your usual scene returns when the holiday ends.')) ?></small>
            </div>
          </div>
          <div>
            <strong><?= esc(tr('Why a separate plugin?')) ?></strong>
            <small>
              <?= esc(tr('Community Applications requires Core to leave Unraid’s sign-in page unchanged. A custom layout could hide new sign-in options after an update. Login is a separate, manual install.')) ?>
              <a href="https://github.com/alexphillips-dev/Crimson-Core/issues/11#issuecomment-8273817030" target="_blank" rel="noopener noreferrer"><?= esc(tr('Read the CA requirement ↗')) ?></a>
            </small>
          </div>
        <?php endif; ?>
        <?php if (in_array($channel, ['main', 'dev'], true)): ?>
          <label for="cc-companion-url"><strong><?= esc(tr('Installer URL')) ?> · <?= esc(ucfirst($channel)) ?></strong></label>
          <textarea id="cc-companion-url" readonly rows="3" spellcheck="false" dir="ltr">https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/<?= $channel ?>/crimson-core-login.plg</textarea>
          <div class="cc-companion-actions">
            <button type="button" id="cc-copy-companion"><?= esc(tr('Copy URL')) ?></button>
            <a href="/Plugins/PluginInstall" target="_blank" rel="noopener noreferrer"><?= esc(tr('Open Plugin Installer ↗')) ?></a>
          </div>
          <small id="cc-copy-result" role="status"></small>
          <ol>
            <li><?= esc(tr('Copy the URL, open Plugin Installer, paste the URL and select Install.')) ?></li>
            <li><?= esc(tr('Reload this tab to preview your design and select Save changes.')) ?></li>
          </ol>
        <?php else: ?>
          <small><?= esc(tr('Reinstall Crimson Core to restore your update channel and installer link.')) ?></small>
        <?php endif; ?>
        <?php if (!$repair): ?>
          <details>
            <summary><?= esc(tr('First use, testing and recovery')) ?></summary>
            <small><?= esc(tr('A fresh install starts with Signal lake. If you used the combined plugin, Login imports compatible settings and your saved image.')) ?></small>
            <small><?= esc(tr('Anyone who can reach the sign-in page can see your image. Keep this tab open and test sign-in in a private window.')) ?></small>
            <small><?= esc(tr('Choose Restore native login in this tab to turn off styling. Removing Core also restores native sign-in. Login keeps your preferences until Core returns.')) ?></small>
          </details>
        <?php endif; ?>
    </div>
    <?php
}

function panel(array $state, array $query, string $dir = DIRECTORY, array $display = []): void
{
    [$config, $invalid] = pageConfig($dir);
    $revision = configRevision($config, $invalid, $dir);
    $reason = bypass($state, $query, $dir);
    $conflicts = themeConflicts();
    [, , $missing, $optional] = runtimeAssets($config, false, true);
/* CC_COMBINED_ONLY */
    require_once __DIR__ . '/LoginEditor.php';
    $loginMissing = missingLoginAssets($config);
    $previewAvailable = !array_intersect($loginMissing, ['login-preview.js', 'login.css']);
/* CC_END_COMBINED */
    $health = loadHealth();
    if (!$health && !in_array('lib/Health.php', $optional, true)) $optional[] = 'lib/Health.php';
    $release = $health ? releaseInfo() : [];
    $extension = LOGIN_DEFAULTS ? null : installedEditor();
    $editor = LOGIN_DEFAULTS || $extension;
    $previewAvailable ??= (bool)$extension;
    $config += $extension['values'] ?? [];
    $editorAsset = $extension ? $extension['asset'] : __NAMESPACE__ . '\\asset';
    $paused = sessionPaused();
    $sessionControl = !empty($state['csrf_token']) && !in_array('save.php', $missing, true);
/* CC_COMBINED_ONLY */
    $saveWarning = ($query['crimson-core-login'] ?? '') === 'warning';
    $loginWarning = $saveWarning || ($health && loginHealthWarning($dir));
/* CC_END_COMBINED */
    $blocked = $missing || $conflicts || bypass($state, [], $dir) !== '';
    $active = $config['enabled'] && !$reason && !$blocked && !$paused;
    if (!$active) bannerColors($display);
    $status = match (true) {
        (bool)$missing => 'Repair needed',
        (bool)$conflicts => 'Paused',
        $paused => 'Browser paused',
        $reason !== '' => 'Bypassed',
/* CC_COMBINED_ONLY */
        $active && ($loginMissing || $loginWarning) => 'Login needs repair',
/* CC_END_COMBINED */
        $active => 'Active',
        default => 'Native theme',
    };
    if ($blocked) {
        $config['enabled'] = false;
    }
    ?>
    <?php if ($sessionControl): ?>
    <form id="cc-session-form" action="<?= URL ?>save.php" method="post" hidden>
      <input type="hidden" name="csrf_token" value="<?= esc($state['csrf_token']) ?>">
      <input type="hidden" name="crimson_core_csrf" value="<?= esc($state['csrf_token']) ?>">
      <input type="hidden" name="action" value="<?= $paused ? 'resume-session' : 'pause-session' ?>">
    </form>
    <?php endif; ?>
    <?php if ($missing): ?>
    <div id="crimson-core-repair" role="alert">
      <strong><?= esc(tr('Crimson Core could not load.')) ?></strong>
      <?= esc(tr('Missing or unreadable files include')) ?> <?= esc(implode(', ', $missing)) ?>.
      <?= esc(tr('Reinstall Crimson Core from')) ?> <a href="/Plugins"><?= esc(tr('Plugins')) ?></a> <?= esc(tr('to repair the installation.')) ?>
      <?= esc(tr('Your preferences are preserved.')) ?>
    </div>
    <?php if (array_intersect($missing, ['settings.js', 'save.php', 'lib/Companions.php'])): ?>
    <?php if ($sessionControl): ?>
      <button type="submit" form="cc-session-form"><?= esc(tr($paused ? 'Resume Crimson Core' : 'Pause in this browser')) ?></button>
    <?php endif; ?>
    <?php /* CC_COMBINED_ONLY */ ?>
    <?php if ($loginWarning): ?>
    <p role="alert"><?= esc(tr('Preferences saved, but login styling could not be refreshed. Reinstall Crimson Core to repair login styling.')) ?></p>
    <?php endif; ?>
    <?php /* CC_END_COMBINED */ ?>
    <?php if (!in_array('save.php', $missing, true) && !empty($state['csrf_token'])): ?>
    <?php nativeRecoveryForm($state['csrf_token']); ?>
    <?php endif; ?>
    <p><?= esc(tr('Settings are unavailable. To keep the native theme during repair, create')) ?>
      <code>/boot/config/plugins/crimson-core/DISABLE</code> <?= esc(tr('and reload the WebGUI.')) ?></p>
    <?php return; endif; endif; ?>
    <?php if (!$active && !in_array('tokens.css', $missing, true)): ?>
    <link rel="stylesheet" href="<?= asset('tokens.css') ?>">
    <?php endif; ?>
    <?php if (!in_array('settings.css', $missing, true)): ?>
    <link rel="stylesheet" href="<?= asset('settings.css') ?>">
    <?php endif; ?>
    <?php if (!$active) foreach (array_diff(['extras.css','artwork.css'], $optional) as $file): ?>
    <link rel="stylesheet" href="<?= asset($file) ?>">
    <?php endforeach; ?>
    <?php if (!$active && function_exists(__NAMESPACE__ . '\\headerUploadStyle')) headerUploadStyle($dir); ?>
    <form id="crimson-core-settings" lang="<?= uiLocale() ?>" action="<?= URL ?>save.php" method="post" autocomplete="off"
          data-defaults="<?= esc(json_encode(DEFAULTS + ($extension['client']['defaults'] ?? []), JSON_THROW_ON_ERROR)) ?>"
          <?php if ($extension): ?>data-companion="<?= esc(json_encode($extension['client'], JSON_THROW_ON_ERROR)) ?>"<?php endif; ?>
          data-crimson-core="<?= esc($config['palette']) ?>" data-revision="<?= $revision ?>">
      <?php if ($extension && ($extension['warning'] || ($query['crimson-core-login'] ?? '') === 'warning')): ?>
        <div class="crimson-core-warning" role="alert"><?= esc(tr('The last login theme sync failed.')) ?></div>
      <?php endif; ?>
      <div class="crimson-core-top">
        <div><span class="crimson-core-slashes" aria-hidden="true"></span> Crimson Core <span class="cc-product"><b>/</b> <?= esc(tr('WebGUI theme')) ?></span><?php if (($release['channel'] ?? '') === 'dev'): ?> <span class="cc-dev">Dev</span><?php endif; ?></div>
        <span id="crimson-core-state"><?= esc(tr($status)) ?></span>
      </div>
      <?php if ($paused): ?>
      <div class="crimson-core-warning cc-session" role="status">
        <span><?= esc(tr('Crimson Core is paused in this browser until sign-out. Changes you save still apply to everyone.')) ?></span>
        <?php if ($sessionControl): ?><button type="submit" form="cc-session-form"><?= esc(tr('Resume Crimson Core')) ?></button><?php endif; ?>
      </div>
      <?php endif; ?>
      <div id="crimson-core-conflict" role="alert" <?= $conflicts ? '' : 'hidden' ?>>
        <strong><?= esc(tr('Crimson Core is paused')) ?></strong>
        <div><?= esc(tr('To prevent conflicting WebGUI styles, Crimson Core stays off while these themes are installed.')) ?></div>
        <b><?= esc(implode(', ', $conflicts)) ?></b>
        <div><?= esc(tr('Uninstall the listed themes in')) ?> <a href="/Plugins"><?= esc(tr('Plugins')) ?></a><?= esc(tr(', then reload this page to restore your saved setting.')) ?></div>
      </div>
      <?php if ($reason): ?><div class="crimson-core-warning" role="status"><?= esc(tr($reason)) ?></div><?php endif; ?>
      <?php if ($optional): ?>
        <div class="crimson-core-warning" role="status"><?= esc(tr('Some optional features are unavailable. Reinstall to restore')) ?> <?= esc(implode(', ', $optional)) ?>.</div>
      <?php endif; ?>
    <?php /* CC_COMBINED_ONLY */ ?>
      <?php if ($loginMissing || $loginWarning): ?>
        <div class="crimson-core-warning" id="crimson-core-login-repair" role="alert">
          <?php if ($saveWarning): ?>
            <strong><?= esc(tr('Preferences saved, but login styling could not be refreshed.')) ?></strong>
          <?php elseif ($loginWarning): ?>
            <strong><?= esc(tr('The last login theme sync failed.')) ?></strong>
          <?php endif; ?>
          <?php if ($loginMissing): ?>
            <?= esc(tr('Login styling needs repair. Missing or unreadable files include')) ?> <?= esc(implode(', ', $loginMissing)) ?>.
          <?php endif; ?>
          <?= esc(tr('You can turn off')) ?> <b><?= esc(tr('Theme the login screen')) ?></b> <?= esc(tr('under Login screen and save again.')) ?>
          <?= esc(tr('Reinstall Crimson Core from')) ?> <a href="/Plugins"><?= esc(tr('Plugins')) ?></a> <?= esc(tr('if the problem persists.')) ?>
        </div>
      <?php endif; ?>
    <?php /* CC_END_COMBINED */ ?>
      <?php if ($invalid): ?>
        <div class="crimson-core-warning" role="alert"><?= esc(tr('Preferences could not be read. Saving or restoring backs up the original as')) ?> <code>settings.json.*.bak</code> <?= esc(tr('before replacing it.')) ?></div>
      <?php endif; ?>
      <?php
      $sections = [
          'overview' => ['Overview', 'Installation', 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z'],
          'profiles' => ['Theme profiles', 'Appearance', 'M2 8l10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5'],
          'colors' => ['Colors', 'Appearance#color-palette', 'M12 2a10 10 0 1 0 0 20c4 0-1-6 3-6h3c7 0 4-14-6-14ZM7 11h.1M11 7h.1M16 8h.1M18 12h.1'],
          'layout' => ['Layout', 'Appearance#surfaces-and-layout', 'M2 4h20v16H2zM2 9h20M9 9v11'],
          'typography' => ['Typography', 'Appearance#typography', 'M3 7V4h18v3M12 4v16M8 20h8'],
          'header' => ['Header artwork', 'Header-Artwork', 'M2 4h20v16H2zM2 16l6-6 6 6 3-3 5 5M16 8h.1'],
          'login' => ['Login screen', 'Login-Screen', 'M4 10h16v11H4zM7 10V7a5 5 0 0 1 10 0v3M12 14v3'],
          'background' => ['Background', 'Appearance#surfaces-and-layout', 'M4 4h16v16H4zM4 11l7-7M4 18 18 4M9 20l11-11M16 20l4-4'],
          'effects' => ['Effects', 'Header-Artwork#motion-and-lighting', 'M11 3l2 7 7 2-7 2-2 7-2-7-7-2 7-2zM18 3v5M15.5 5.5h5'],
          'holidays' => ['Holidays', 'Holiday-Themes', 'M3 5h18v16H3zM3 10h18M8 3v4M16 3v4M8 15h3v2H8z'],
          'integrations' => ['Integrations', 'Compatibility', 'M8 8V3M16 8V3M5 8h14v2a7 7 0 0 1-14 0zM12 17v4'],
          'performance' => ['Performance', 'Performance', 'M3 19a10 10 0 1 1 18 0H3ZM12 16l5-7M6 13h1M10 8l1 1'],
          'advanced' => ['Advanced', 'Recovery', 'M3 6h6m4 0h8M3 12h12m4 0h2M3 18h3m4 0h11M9 4h4v4H9zM15 10h4v4h-4zM6 16h4v4H6z'],
      ];
      // These common search terms supplement the original English control labels.
      $aliases = [
          'profiles'=>'Presets|Saved looks|Schedule|Import JSON|Export appearance',
          'colors'=>'Color palette|Custom accent|Color overrides|Palette name|Edit three colors',
          'header'=>'Upload header image',
          'login'=>'Crimson Core Login|Companion',
          'background'=>'Technical grid|Circuit board|Topography|Upload background image',
          'typography'=>'Upload fonts|Uploaded fonts',
          'performance'=>'Local palette',
          'advanced'=>'Reset appearance|Theme health|Page load timing|Diagnostics|Recovery|Backup',
      ];
      ?>
      <fieldset id="crimson-core-controls">
        <div class="cc-workspace">
          <div class="cc-navigation">
            <label class="cc-search">
              <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m16 16 6 6"/></svg>
              <input type="search" aria-label="<?= esc(tr('Search settings')) ?>" placeholder="<?= esc(tr('Search')) ?>">
            </label>
            <nav role="tablist" aria-label="<?= esc(tr('Appearance settings')) ?>" aria-orientation="vertical"><?php
              foreach ($sections as $id => [$title, , $icon]):
                ?><button type="button" role="tab" data-cc-go="<?= $id ?>" aria-controls="cc-section-<?= $id ?>"
                        aria-selected="<?= $id === 'overview' ? 'true' : 'false' ?>" tabindex="<?= $id === 'overview' ? '0' : '-1' ?>"><svg
                        viewBox="0 0 24 24" aria-hidden="true"><path d="<?= $icon ?>"/></svg><?= esc(tr($title)) ?></button><?php
              endforeach;
            ?></nav>
            <select id="cc-jump" aria-label="<?= esc(tr('Settings category')) ?>"><?php
              foreach ($sections as $id => [$title]):
                ?><option value="<?= $id ?>"><?= esc(tr($title)) ?></option><?php
              endforeach;
            ?></select>
          </div>
          <div class="cc-monitor" role="region" aria-label="<?= esc(tr('Live preview and palette')) ?>">
            <div class="cc-monitor-title">
              <strong><?= esc(tr('Live preview')) ?></strong>
              <select aria-label="<?= esc(tr('Preview page')) ?>" id="cc-view"<?php if (!in_array('apps-preview.css', $optional, true)): ?> data-style="<?= asset('apps-preview.css') ?>"<?php endif; ?>>
                <?php foreach (['Dashboard', 'Main', 'Docker', 'VMs', 'Apps', 'Settings', 'Notifications', 'Background' , 'Login'] as $view): ?>
                  <?php if ($view !== 'Login' || !empty($previewAvailable)): ?>
                    <option value="<?= $view ?>"><?= esc(tr($view)) ?></option>
                  <?php endif; ?>
                <?php endforeach; ?>
              </select>
            </div>
            <div id="cc-background-monitor" hidden>
              <div id="cc-background-slot">
                <div id="cc-background-renderer" role="img" aria-label="<?= esc(tr('Background preview')) ?>">
                  <div class="cc-background-canvas"></div>
                </div>
              </div>
              <div class="cc-background-tools">
                <small id="cc-background-caption" role="status"></small>
                <button type="button" id="cc-background-expand" aria-haspopup="dialog"><?= esc(tr('Expand preview')) ?></button>
              </div>
              <dialog id="cc-background-dialog" aria-label="<?= esc(tr('Full background preview')) ?>">
                <button type="button" autofocus><?= esc(tr('Close preview')) ?></button>
              </dialog>
            </div>
            <div id="crimson-core-sample" data-preview="Dashboard" aria-label="<?= esc(tr('Appearance preview with sample data')) ?>">
              <div class="crimson-core-brand" aria-hidden="true">
                <div class="cc-banner-copy"><span><?= esc(tr('Uptime 24 days')) ?></span><?= esc(tr('Media server')) ?></div>
              </div>
              <div class="crimson-core-sample-row"><b><?= esc(tr('Dashboard')) ?></b><span><?= esc(tr('Sample data')) ?></span></div>
                <div class="cc-metrics">
                  <div>
                    <?php foreach (['cpu'=>['CPU',42], 'ram'=>['RAM',78]] as $key=>[$label,$usage]): ?>
                    <div class="cc-resource" data-resource="<?= $key ?>">
                      <b><?= $label ?></b><span><?= $usage ?>%</span>
                      <div><i style="width:<?= $usage ?>%"></i></div>
                    </div>
                    <?php endforeach; ?>
                  </div>
                  <svg viewBox="0 0 190 50" preserveAspectRatio="none" role="img" aria-label="<?= esc(tr('Network traffic')) ?>">
                    <defs>
                      <?php foreach (['rx','tx'] as $series): ?>
                        <linearGradient id="cc-net-<?= $series ?>" x2="0" y2="1">
                          <stop stop-color="currentColor" stop-opacity=".2"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/>
                        </linearGradient>
                      <?php endforeach; ?>
                    </defs>
                    <path class="cc-trace" fill="url(#cc-net-rx)" d="M-2 52 -2 29L10 29 15 22 23 24 34 8 43 19 51 15 58 25 75 23 83 28 90 22 100 25 108 23 117 6 126 20 135 14 142 24 150 25 166 12 174 23 192 18 192 52"/>
                    <path class="cc-trace" fill="url(#cc-net-tx)" d="M-2 52 -2 41L12 38 19 40 25 35 44 39 55 28 64 37 85 38 92 33 102 39 121 38 136 31 142 38 152 34 163 37 170 30 181 37 192 34 192 52"/>
                  </svg>
                </div>
              <div class="crimson-core-sample-row"><b><?= esc(tr('Array')) ?></b><span><?= esc(tr('7.2 TB used')) ?></span><b>60%</b></div>
              <div class="crimson-core-track"><span></span></div>
              <div class="crimson-core-sample-row"><span><?= esc(tr('Disk 1')) ?></span><span class="crimson-core-ok"><?= esc(tr('● Online')) ?></span><span>31 °C</span></div>
              <div class="crimson-core-sample-row"><span><?= esc(tr('Disk 2')) ?></span><span class="crimson-core-check"><?= esc(tr('▲ Check')) ?></span><span>46 °C</span></div>
            </div>
            <?php if ($previewAvailable) LoginEditor::monitor(); ?>
            <?php workloadExamples(); ?>
            <div class="cc-preview-buttons">
              <button type="button" id="cc-compare" aria-pressed="false"><?= esc(tr('Compare with Unraid')) ?></button>
              <button type="button" id="cc-undo" aria-label="<?= esc(tr('Undo')) ?>" title="<?= esc(tr('Undo')) ?>" disabled>↶</button>
              <button type="button" id="cc-redo" aria-label="<?= esc(tr('Redo')) ?>" title="<?= esc(tr('Redo')) ?>" disabled>↷</button>
            </div>
            <?php if (!in_array('review.js', $optional, true)): ?>
              <details id="cc-review" data-review="<?= asset('review.js') ?>">
                <summary><?= esc(tr('Compare saved settings')) ?></summary>
                <div id="cc-review-list"></div>
              </details>
            <?php endif; ?>
            <div class="cc-swatches">
              <fieldset class="crimson-core-choice" aria-describedby="crimson-core-holiday-status">
                <legend><?= esc(tr('Color palette')) ?></legend>
                <?php foreach (CHOICES['palette'] as $id => $label): if ($id === 'named') continue; ?>
                  <label data-crimson-core="<?= $id ?>">
                    <input type="radio" name="palette" value="<?= $id ?>" <?= $config['palette'] === $id ? 'checked' : '' ?>>
                    <span class="crimson-core-swatches" aria-hidden="true"></span><?= esc(tr($label)) ?>
                  </label>
                <?php endforeach; ?>
                <div class="crimson-core-picker">
                  <input type="color" name="custom" aria-label="<?= esc(tr('Custom accent')) ?>" value="<?= esc($config['custom']) ?>">
                  <input type="text" aria-label="<?= esc(tr('Custom hex color')) ?>" aria-describedby="cc-hex-help" id="crimson-core-hex" maxlength="7"
                         spellcheck="false" value="<?= esc($config['custom']) ?>" pattern="#?([0-9a-fA-F]{3}){1,2}">
                </div>
                <label data-crimson-core="named">
                  <input type="radio" name="palette" value="named" <?= $config['palette'] === 'named' ? 'checked' : '' ?>>
                  <span class="crimson-core-swatches" aria-hidden="true"></span>
                  <span id="cc-palette-label"><?= esc($config['paletteName']) ?></span>
                </label>
                <button type="button" class="cc-name-action" id="cc-edit-palette"><?= esc(tr('Edit three colors')) ?></button>
                <div class="crimson-core-picker cc-band" hidden>
                  <input type="text" name="paletteName" aria-describedby="cc-name-hint" maxlength="32" required spellcheck="false"
                         aria-label="<?= esc(tr('Palette name')) ?>" placeholder="<?= esc(tr('Palette name')) ?>"
                         pattern="[\p{L}\p{N}][\p{L}\p{M}\p{N} .\(\)_\-]{0,31}" value="<?= esc($config['paletteName']) ?>">
                  <small id="cc-name-hint"><?= esc(tr('Start with a letter or number. Use up to 32 letters, numbers, spaces, periods, hyphens, underscores or parentheses.')) ?></small>
                </div>
                <?php foreach (['paletteBorder'=>'Border','paletteAccent'=>'Accent','paletteSoft'=>'Secondary accent'] as $field=>$title): ?>
                  <div class="cc-band" <?= $config['palette'] !== 'named' ? 'hidden' : '' ?>>
                    <strong><?= esc(tr($title)) ?></strong>
                    <div class="crimson-core-picker">
                      <input type="color" name="<?= $field ?>" aria-label="<?= esc(tr($title)) ?>" value="<?= esc($config[$field]) ?>">
                      <input type="text" aria-describedby="cc-hex-help" aria-label="<?= esc(tr('{color} hex', ['color'=>tr($title)])) ?>" maxlength="7" spellcheck="false"
                             pattern="#?([0-9a-fA-F]{3}){1,2}" value="<?= esc($config[$field]) ?>">
                    </div>
                  </div>
                <?php endforeach; ?>
              </fieldset>
              <small id="cc-hex-help"><?= esc(tr('Choose a swatch or enter a three- or six-digit hex color.')) ?></small>
            </div>
            <small id="crimson-core-holiday-status" role="status" hidden></small>
          </div>
          <div class="cc-editor" aria-label="<?= esc(tr('Theme controls')) ?>" role="region" tabindex="0">
            <p role="status" id="cc-no-results" hidden><?= esc(tr('No matching settings. Try a shorter search.')) ?></p>
            <?php foreach ($sections as $id => [$title, $wiki]): ?>
              <section role="tabpanel" data-cc-section="<?= $id ?>"<?= searchLabel($title . '|' . ($aliases[$id] ?? '')) ?> id="cc-section-<?= $id ?>"
                       aria-labelledby="cc-label-<?= $id ?>"<?= $id === 'overview' ? '' : ' hidden' ?>>
                <div class="cc-heading">
                  <strong id="cc-label-<?= $id ?>" tabindex="-1" role="heading" aria-level="3"><?= esc(tr($title)) ?></strong>
                  <button type="button" data-cc-reset-section="<?= $id ?>" aria-label="<?= esc(tr('Reset {section}', ['section'=>tr($title)])) ?>" hidden><?= esc(tr('Reset')) ?></button>
                  <a href="https://github.com/alexphillips-dev/Crimson-Core/wiki/<?= $wiki ?>" target="_blank" rel="noopener noreferrer" aria-label="<?= esc(tr('{section} guide in the wiki', ['section'=>tr($title)])) ?>"><?= esc(tr('Guide ↗')) ?></a>
                </div>
                <?php
                switch ($id) {
                    case 'overview':
                        toggle($config, 'enabled', 'Enable Crimson Core', 'Apply to the WebGUI for everyone using this server.', $blocked);
                        $shortcuts = [
                            'profiles' => ['Choose a preset', 'Looks and schedules'],
                            'header' => ['Change artwork', 'Scenes and rotation'],
                            'login' => ['Login screen', 'Crimson Core Login'],
                            'colors' => ['Fine-tune colors', 'Text and accents'],
                            'layout' => ['Adjust layout', 'Surfaces and spacing'],
                            'typography' => ['Choose fonts', 'Headings and logs'],
                            'background' => ['Set background', 'Patterns and opacity'],
                            'effects' => ['Adjust effects', 'Glow and animation'],
                            'holidays' => ['Manage holidays', 'Calendar and dates'],
                            'integrations' => ['Style plugins', 'Apps and add-ons'],
                            'performance' => ['Tune performance', 'Effects presets'],
                            'advanced' => ['Check theme health', 'Recovery options'],
                        ];
                        ?>
                        <div class="cc-links-heading">
                          <strong id="cc-links-title"><?= esc(tr('Quick links')) ?></strong>
                          <small id="cc-deviations"></small>
                        </div>
                        <div class="cc-shortcuts" role="group" aria-labelledby="cc-links-title"><?php
                          foreach ($shortcuts as $target => [$action, $hint]):
                            ?><button type="button" data-cc-link="<?= $target ?>" aria-controls="cc-section-<?= $target ?>"><svg
                              viewBox="0 0 24 24" aria-hidden="true"><path d="<?= $sections[$target][2] ?>"/></svg><span><?=
                              esc(tr($action)) ?><small><?= esc(tr($hint)) ?></small></span></button><?php
                          endforeach;
                        ?></div>
                        <?php
                        break;
                    case 'colors':
                        dropdown($config, 'scheme', 'Appearance');
                        $timed = $config['scheme'] === 'time';
                        ?>
                        <?php if ($active && !in_array('light.js', $optional, true)): ?>
                          <label class="crimson-core-option">
                            <span><strong><?= esc(tr('Header appearance switch')) ?></strong>
                              <small><?= esc(tr('Applies immediately in this browser. Resume saved appearance to follow the server schedule.')) ?></small>
                              <small id="cc-quick-note" role="status" hidden><?= esc(tr('Cookies are disabled. This choice lasts for this page only.')) ?></small>
                            </span>
                            <input id="cc-quick" type="checkbox" role="switch" <?= quickScheme() ? 'checked' : '' ?>>
                          </label>
                        <?php endif; ?>
                        <div id="cc-scheme-hours"<?= $timed ? '' : ' hidden' ?>>
                          <small id="cc-scheme-hint"><?= esc(tr('Hours use the Unraid server clock and can cross midnight.')) ?></small>
                          <?php foreach (['lightStart'=>'Light starts', 'darkStart'=>'Dark starts'] as $field => $title): ?>
                            <label class="crimson-core-option"<?= searchLabel($title) ?>><strong><?= esc(tr($title)) ?></strong>
                              <input type="time" name="<?= $field ?>" value="<?= esc($config[$field]) ?>"
                                     aria-describedby="cc-scheme-hint" <?= $timed ? 'required' : 'disabled' ?>>
                            </label>
                          <?php endforeach; ?>
                        </div>
                        <small><?= esc(tr('Choose a palette in Live preview, then refine your colors here.')) ?></small><?php
                        slider($config, 'chroma', 'Accent saturation');
                        slider($config, 'tint', 'Surface tint');
                        slider($config, 'edge', 'Border intensity');
                        temperatureControls($config, $display, $optional);
                        capacityControls($config);
                        break;
                    case 'layout':
                        ?><h3><?= esc(tr('Surfaces and spacing')) ?></h3><?php
                        dropdown($config, 'surface', 'Surface style');
                        dropdown($config, 'shadow', 'Shadow intensity');
                        dropdown($config, 'density', 'Base spacing');
                        if (!array_intersect(['sidebar.js','sidebar.css'], $optional)): ?>
                          <label class="crimson-core-option"<?= searchLabel('Navigation') ?>>
                            <span><strong><?= esc(tr('Navigation')) ?></strong>
                              <small><?= esc(tr('Applies immediately in this browser. On small screens, use the menu button to open the sidebar.')) ?></small>
                              <small id="cc-nav-status" role="status"></small>
                            </span>
                            <select id="cc-navigation" data-nav-labels="<?= navigationLabels() ?>"
                                    data-script="<?= asset('sidebar.js') ?>" data-style="<?= asset('sidebar.css') ?>">
                              <?php foreach (['native'=>'Unraid default', 'sidebar'=>'Sidebar', 'compact'=>'Icons only'] as $mode=>$caption): ?>
                                <option value="<?= $mode ?>" <?= navigationMode() === $mode ? 'selected' : '' ?>><?= esc(tr($caption)) ?></option>
                              <?php endforeach; ?>
                            </select>
                          </label>
                        <?php endif;
                        toggle($config, 'compact', 'Compact spacing', 'Override base spacing in widgets, titles and disk rows.');
                        ?><h3><?= esc(tr('Panels and accessibility')) ?></h3><?php
                        if (function_exists(__NAMESPACE__ . '\\viewControls')) viewControls($config);
                        widgetControls($config);
                        ?><h3><?= esc(tr('Docker and virtual machines')) ?></h3><?php
                        toggle($config, 'workloadIcons', 'Icon backgrounds', 'Give container and VM icons a consistent background.');
                        toggle($config, 'networkLabels', 'Compact network labels', 'Display network names as compact labels.');
                        break;
                    case 'typography':
                        $fonts = function_exists(__NAMESPACE__ . '\\fontLibrary') ? fontLibrary($dir) : [];
                        dropdown($config, 'font', 'Body typeface', $fonts);
                        ?>
                        <label class="crimson-core-option">
                          <span><strong><?= esc(tr('Device font family')) ?></strong>
                            <small><?= esc(tr('Enter a family name, then choose Device font. Only the name is saved. Other devices use their system font if unavailable.')) ?></small>
                            <small id="cc-device-note" role="status"></small>
                          </span>
                          <input type="text" name="deviceFont" maxlength="64" spellcheck="false" autocomplete="off"
                                 pattern="[\p{L}\p{N}][\p{L}\p{M}\p{N} .\(\)_\-]{0,63}" placeholder="Arial"
                                 value="<?= esc($config['deviceFont']) ?>" aria-describedby="cc-device-note">
                        </label>
                        <details>
                          <summary><?= esc(tr('Advanced typography')) ?></summary>
                          <?php
                          dropdown($config, 'heading', 'Headings', $fonts);
                          dropdown($config, 'numbers', 'Numbers and meters', $fonts);
                          dropdown($config, 'code', 'Code and logs', $fonts);
                          dropdown($config, 'size', 'Text scale');
                          dropdown($config, 'weight', 'Body weight');
                          ?>
                          <small><?= esc(tr('Typography sets the body font. Match body follows that selection.')) ?></small>
                        </details>
                        <?php
                        break;
                    case 'header':
                        dropdown($config, 'art', 'Header artwork');
                        if (isset(CHOICES['presentation'])) dropdown($config, 'presentation', 'Presentation');
                        toggle($config, 'wordmark', 'Show Crimson Core title', 'Display the name alongside the artwork on wide screens.');
                        toggle($config, 'scan', 'CRT scanlines', 'Add fine horizontal lines to the header only.');
                        toggle($config, 'motion', 'Signal flicker', 'Briefly pulse the header brightness independently of artwork motion.');
                        break;
                    case 'login':
                        if ($editor) {
                            if ($extension && $extension['channel'] !== ($release['channel'] ?? '')) {
                                echo '<small>', esc(tr('Your companion and WebGUI theme use different update channels.')), '</small>';
                            }
                            LoginEditor::controls($config, $previewAvailable, $extension);
                            break;
                        }
                        loginCompanion($release);
                        break;
                    case 'background':
                        dropdown($config, 'ambient', 'Background');
                        if (isset(RANGES['ambientOpacity'])) {
                            slider($config, 'ambientOpacity', 'Background opacity');
                            slider($config, 'ambientScale', 'Pattern scale');
                            toggle($config, 'ambientMotion', 'Animate background effects', 'Allow movement on animated patterns.');
                        }
                        break;
                    case 'effects':
                        toggle($config, 'glow', 'Accent glow', 'Highlight the active tab and focused settings cards.');
                        ?>
                        <details>
                          <summary><?= esc(tr('Artwork and effects')) ?></summary>
                          <?php
                          slider($config, 'brightness', 'Brightness');
                          slider($config, 'saturation', 'Saturation');
                          slider($config, 'opacity', 'Artwork opacity');
                          slider($config, 'strength', 'Glow intensity');
                          toggle($config, 'vignette', 'Header vignette', 'Shade the edges of the artwork.');
                          toggle($config, 'halo', 'Header glow', 'Extend soft light beneath the header.');
                          toggle($config, 'effects', 'Interactive effects', 'Smooth button and card transitions. Unraid controls meter movement.');
                          toggle($config, 'reduce', 'Reduce motion', 'Pause artwork, flicker, ambient particles and transitions.');
                          ?>
                        </details>
                        <fieldset class="crimson-core-animation">
                          <legend><?= esc(tr('Artwork motion')) ?></legend>
                          <?php
                          toggle($config, 'animated', 'Animated artwork', 'Bring the landscape and foreground to life.');
                          toggle($config, 'particles', 'Atmospheric particles', 'Add drifting dust, sparks or shooting stars.');
                          dropdown($config, 'intensity', 'Animation intensity');
                          dropdown($config, 'speed', 'Animation speed');
                          ?>
                          <small class="crimson-core-reduced"><?= esc(tr('Your system’s reduced motion setting pauses animations and flicker.')) ?></small>
                        </fieldset>
                        <?php
                        break;
                    case 'holidays':
                        toggle($config, 'holidays', 'Holidays', 'Use seasonal colors and artwork on the server’s local holiday dates.');
                        if (isset(CHOICES['region'])) {
                            dropdown($config, 'region', 'Holiday calendar');
                            dropdown($config, 'holidayMotion', 'Holiday motion');
                            ?>
                            <input type="text" hidden name="holidaySkip" value="<?= esc($config['holidaySkip']) ?>">
                            <div id="cc-holiday-manager" data-version="<?= HOLIDAY_VERSION ?>" data-legacy="<?= legacyHolidayGroups() ?>"
                                 data-integrity="<?= defined(__NAMESPACE__ . '\\HOLIDAY_DIGESTS') ? esc(json_encode(HOLIDAY_DIGESTS, JSON_UNESCAPED_SLASHES)) : '' ?>"
                                 data-art="<?= defined(__NAMESPACE__ . '\\HOLIDAY_ART') ? esc(HOLIDAY_ART) : '' ?>"
                                 data-festivals="<?= asset('festivals.js') ?>" data-preview="<?= asset('holiday-preview.js') ?>" data-css="<?= asset('holiday-preview.css') ?>"
                                 data-script="<?= asset('holiday-manager.js') ?>" data-style="<?= asset('holiday-manager.css') ?>"></div>
                            <?php
                        }
                        break;
                    case 'integrations':
                        toggle($config, 'integration', 'Plugin integration', 'Identify the theme to FolderView Plus and style compatible plugins. Native colors still apply when off.');
                        dropdown($config, 'apps', 'App Store cards');
                        if (loadModule('Companions')) {
                            ?><fieldset id="cc-integration-options"><legend><?= esc(tr('Companion plugins')) ?></legend><?php
                            integrationControls($config);
                            ?></fieldset><?php
                        }
                        break;
                    case 'advanced':
                        ?><button type="button" id="cc-factory"><?= esc(tr('Reset appearance to defaults')) ?></button>
                        <small><?= esc(tr('Keep your saved profiles and current activation state. Review the changes before saving.')) ?></small><?php
                        if ($health) healthPanel($state, $dir, $query, $display);
                        break;
                }
                if (($id !== 'login' || $editor) && function_exists(__NAMESPACE__ . '\\panelExtras')) {
                    panelExtras($id, $config, $dir, $extension['images'] ?? []);
                }
                ?>
              </section>
            <?php endforeach; ?>
          </div>
        </div>
        <dialog id="cc-gallery" data-gallery-src="<?= asset('gallery.js') ?>" aria-labelledby="cc-gallery-title">
          <div class="cc-heading"><strong id="cc-gallery-title"></strong><button type="button" id="cc-gallery-close"><?= esc(tr('Close')) ?></button></div>
          <div class="cc-gallery-grid"></div>
        </dialog>
      </fieldset>
      <div class="crimson-core-actions">
        <button type="button" value="restore"><?= esc(tr('Restore native theme')) ?></button>
        <span id="crimson-core-feedback" role="status" aria-live="polite"><?= esc(tr('No changes')) ?></span>
        <button type="reset"><?= esc(tr('Discard')) ?></button>
        <button type="submit" value="save"><?= esc(tr('Save changes')) ?></button>
      </div>
      <?php if ($sessionControl && !$paused): ?>
      <div class="crimson-core-help cc-session">
        <span><?= esc(tr('Pause styling in this browser until sign-out. Other sessions and the login screen stay unchanged. Save or discard edits first.')) ?></span>
        <button type="submit" form="cc-session-form"><?= esc(tr('Pause in this browser')) ?></button>
      </div>
      <?php endif; ?>
      <small class="crimson-core-help"><?= esc(tr('For recovery, open')) ?> <a href="/Settings/CrimsonCore?crimson-core=off"><?= esc(tr('this page without the theme')) ?></a><?= esc(tr('. Restore keeps your saved appearance preferences.')) ?></small>
    </form>
    <?php
    if (!$active && !in_array('appearance.js', $missing, true)) {
        appearanceScript(calendarRegion: $config['region'], calendarSkip: $config['holidaySkip']);
        if (!in_array('scenes.js', [...$missing, ...$optional], true)) {
            sceneScript();
        }
    }
    ?>
    <?php localeScript('editor'); ?>
    <?php if ($extension): ?>
      <script defer src="<?= $editorAsset('login-motion.js') ?>"></script>
      <script defer src="<?= $editorAsset('native.js') ?>"></script>
    <?php endif; ?>
    <script defer src="<?= asset('settings.js') ?>"></script>
    <?php if (!in_array('profiles.js', $optional, true)): ?>
    <script defer src="<?= asset('profiles.js') ?>"></script>
    <?php endif; ?>
    <?php
}

<?php
declare(strict_types=1);

namespace CrimsonCore;

function esc(string $value): string
{
    return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function toggle(array $config, string $name, string $title, string $help, bool $disabled = false): void
{
    ?>
    <label class="crimson-core-option">
      <span><strong><?= esc($title) ?></strong><small><?= esc($help) ?></small></span>
      <input type="checkbox" name="<?= esc($name) ?>" role="switch"
        <?= $name === 'enabled' && themeConflicts() ? 'aria-describedby="crimson-core-conflict"' : '' ?>
        <?= $config[$name] ? 'checked' : '' ?> <?= $disabled ? 'disabled' : '' ?>>
    </label>
    <?php
}

function dropdown(array $config, string $name, string $title): void
{
    ?>
    <label class="crimson-core-option"><strong><?= esc($title) ?></strong>
      <select name="<?= esc($name) ?>">
        <?php foreach (CHOICES[$name] as $id => $label): ?>
          <option value="<?= esc((string)$id) ?>" <?= (string)$config[$name] === (string)$id ? 'selected' : '' ?>><?= esc($label) ?></option>
        <?php endforeach; ?>
      </select>
    </label>
    <?php
}

function slider(array $config, string $name, string $title): void
{
    [$min, $max] = RANGES[$name];
    ?>
    <label class="crimson-core-option">
      <strong><?= esc($title) ?></strong>
      <span class="crimson-core-slider">
        <input type="range" name="<?= esc($name) ?>" min="<?= $min ?>" max="<?= $max ?>" value="<?= $config[$name] ?>">
        <output><?= $config[$name] ?>%</output>
      </span>
    </label>
    <?php
}

function panel(array $state, array $query, string $dir = DIRECTORY, array $display = []): void
{
    [$config, $invalid] = pageConfig($dir);
    $revision = configRevision($config, $invalid, $dir);
    $reason = bypass($state, $query, $dir);
    $conflicts = themeConflicts();
    [, , $missing, $optional] = runtimeAssets($config, false, true);
    $loginMissing = missingLoginAssets($config);
    $previewAvailable = !array_intersect($loginMissing, ['login-preview.js', 'login.css']);
    if (is_readable(__DIR__ . '/Health.php')) require_once __DIR__ . '/Health.php';
    $release = function_exists(__NAMESPACE__ . '\\releaseInfo') ? releaseInfo() : [];
    $paused = sessionPaused();
    $sessionControl = !empty($state['csrf_token']) && !in_array('save.php', $missing, true);
    $saveWarning = ($query['crimson-core-login'] ?? '') === 'warning';
    $loginWarning = $saveWarning ||
        (function_exists(__NAMESPACE__ . '\\loginHealthWarning') && loginHealthWarning($dir));
    $blocked = $missing || $conflicts || bypass($state, [], $dir) !== '';
    $active = $config['enabled'] && !$reason && !$blocked && !$paused;
    if (!$active) bannerColors($display);
    $status = match (true) {
        (bool)$missing => 'Repair needed',
        (bool)$conflicts => 'Paused',
        $paused => 'Browser paused',
        $reason !== '' => 'Bypassed',
        $active && ($loginMissing || $loginWarning) => 'Login needs repair',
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
      <strong>Crimson Core could not load.</strong>
      Missing or unreadable files include <?= esc(implode(', ', $missing)) ?>.
      Reinstall Crimson Core from <a href="/Plugins">Plugins</a> to repair the installation.
      Your preferences are preserved.
    </div>
    <?php if (array_intersect($missing, ['settings.js', 'save.php'])): ?>
    <?php if ($sessionControl): ?>
      <button type="submit" form="cc-session-form"><?= $paused ? 'Resume Crimson Core' : 'Pause in this browser' ?></button>
    <?php endif; ?>
    <?php if ($loginWarning): ?>
    <p role="alert">Preferences saved, but login styling could not be refreshed. Reinstall Crimson Core to repair login styling.</p>
    <?php endif; ?>
    <?php if (!in_array('save.php', $missing, true) && !empty($state['csrf_token'])): ?>
    <form action="<?= URL ?>save.php" method="post">
      <input type="hidden" name="csrf_token" value="<?= esc($state['csrf_token']) ?>">
      <input type="hidden" name="crimson_core_csrf" value="<?= esc($state['csrf_token']) ?>">
      <input type="hidden" name="recovery" value="1">
      <button type="submit" name="action" value="restore">Restore native theme</button>
    </form>
    <?php endif; ?>
    <p>Settings are unavailable. To keep the native theme during repair, create
      <code>/boot/config/plugins/crimson-core/DISABLE</code> and reload the WebGUI.</p>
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
    <form id="crimson-core-settings" action="<?= URL ?>save.php" method="post" autocomplete="off"
          data-defaults="<?= esc(json_encode(DEFAULTS, JSON_THROW_ON_ERROR)) ?>"
          data-crimson-core="<?= esc($config['palette']) ?>" data-revision="<?= $revision ?>">
      <div class="crimson-core-top">
        <div><span class="crimson-core-slashes" aria-hidden="true"></span> Crimson Core <span class="cc-product"><b>/</b> WebGUI theme</span><?php if (($release['channel'] ?? '') === 'dev'): ?> <span class="cc-dev">Dev</span><?php endif; ?></div>
        <span id="crimson-core-state"><?= $status ?></span>
      </div>
      <?php if ($paused): ?>
      <div class="crimson-core-warning cc-session" role="status">
        <span>Crimson Core is paused in this browser until sign-out. Changes you save still apply to everyone.</span>
        <?php if ($sessionControl): ?><button type="submit" form="cc-session-form">Resume Crimson Core</button><?php endif; ?>
      </div>
      <?php endif; ?>
      <div id="crimson-core-conflict" role="alert" <?= $conflicts ? '' : 'hidden' ?>>
        <strong>Crimson Core is paused</strong>
        <div>To prevent conflicting WebGUI styles, Crimson Core stays off while these themes are installed.</div>
        <b><?= esc(implode(', ', $conflicts)) ?></b>
        <div>Uninstall the listed themes in <a href="/Plugins">Plugins</a>, then reload this page to restore your saved setting.</div>
      </div>
      <?php if ($reason): ?><div class="crimson-core-warning" role="status"><?= esc($reason) ?></div><?php endif; ?>
      <?php if ($optional): ?>
        <div class="crimson-core-warning" role="status">Some optional features are unavailable. Reinstall to restore <?= esc(implode(', ', $optional)) ?>.</div>
      <?php endif; ?>
      <?php if ($loginMissing || $loginWarning): ?>
        <div class="crimson-core-warning" id="crimson-core-login-repair" role="alert">
          <?php if ($saveWarning): ?>
            <strong>Preferences saved, but login styling could not be refreshed.</strong>
          <?php elseif ($loginWarning): ?>
            <strong>The last login theme sync failed.</strong>
          <?php endif; ?>
          <?php if ($loginMissing): ?>
            Login styling needs repair. Missing or unreadable files include <?= esc(implode(', ', $loginMissing)) ?>.
          <?php endif; ?>
          You can turn off <b>Theme the login screen</b> under Login screen and save again.
          Reinstall Crimson Core from <a href="/Plugins">Plugins</a> if the problem persists.
        </div>
      <?php endif; ?>
      <?php if ($invalid): ?>
        <div class="crimson-core-warning" role="alert">Preferences could not be read. Saving or restoring backs up the original as <code>settings.json.*.bak</code> before replacing it.</div>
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
      ?>
      <fieldset id="crimson-core-controls">
        <div class="cc-workspace">
          <div class="cc-navigation">
            <label class="cc-search">
              <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m16 16 6 6"/></svg>
              <input type="search" aria-label="Search settings" placeholder="Search">
            </label>
            <nav role="tablist" aria-label="Appearance settings" aria-orientation="vertical">
              <?php foreach ($sections as $id => [$title, , $icon]): ?>
                <button type="button" role="tab" data-cc-go="<?= $id ?>" aria-controls="cc-section-<?= $id ?>"
                        aria-selected="<?= $id === 'overview' ? 'true' : 'false' ?>" tabindex="<?= $id === 'overview' ? '0' : '-1' ?>">
                  <svg viewBox="0 0 24 24" aria-hidden="true"><path d="<?= $icon ?>"/></svg><?= esc($title) ?>
                </button>
              <?php endforeach; ?>
            </nav>
            <select id="cc-jump" aria-label="Settings category">
              <?php foreach ($sections as $id => [$title]): ?>
                <option value="<?= $id ?>"><?= esc($title) ?></option>
              <?php endforeach; ?>
            </select>
          </div>
          <div class="cc-monitor" role="region" aria-label="Live preview and palette">
            <div class="cc-monitor-title">
              <strong>Live preview</strong>
              <select aria-label="Preview page" id="cc-view">
                <?php foreach (['Dashboard', 'Main', 'Docker', 'VMs', 'Apps', 'Settings', 'Notifications', 'Background', 'Login'] as $view): ?>
                  <?php if ($view !== 'Login' || $previewAvailable): ?>
                    <option><?= $view ?></option>
                  <?php endif; ?>
                <?php endforeach; ?>
              </select>
            </div>
            <div id="cc-background-monitor" hidden>
              <div id="cc-background-slot">
                <div id="cc-background-renderer" role="img" aria-label="Background preview">
                  <div class="cc-background-canvas"></div>
                </div>
              </div>
              <div class="cc-background-tools">
                <small id="cc-background-caption" role="status"></small>
                <button type="button" id="cc-background-expand" aria-haspopup="dialog">Expand preview</button>
              </div>
              <dialog id="cc-background-dialog" aria-label="Full background preview">
                <button type="button" autofocus>Close preview</button>
              </dialog>
            </div>
            <div id="crimson-core-sample" aria-label="Appearance preview with sample data">
              <div class="crimson-core-brand" aria-hidden="true">
                <div class="cc-banner-copy"><span>Uptime 24 days</span>Media server</div>
              </div>
              <div class="crimson-core-sample-row"><b>Array</b><span>Sample data</span></div>
              <div class="crimson-core-sample-row"><span>Disk 1</span><span class="crimson-core-ok">● Online</span><span>31 °C</span></div>
              <div class="crimson-core-sample-row"><span>Disk 2</span><span class="crimson-core-check">▲ Check</span><span>46 °C</span></div>
              <div class="crimson-core-track"><span></span></div>
              <div class="crimson-core-sample-row"><span>7.2 TB used</span><b>60%</b></div>
            </div>
            <?php if ($previewAvailable): ?>
              <div id="cc-login-monitor" hidden>
                <div id="crimson-core-login-slot">
                  <div id="crimson-core-login-preview" role="img" aria-label="Login design preview with sample data"></div>
                </div>
                <small id="crimson-core-login-caption" role="status"></small>
                <button type="button" id="crimson-core-login-expand">Expand preview</button>
                <dialog id="crimson-core-login-dialog" aria-label="Login screen preview">
                  <button type="button">Close preview</button>
                </dialog>
              </div>
            <?php endif; ?>
            <div class="cc-preview-buttons">
              <button type="button" id="cc-compare" aria-pressed="false">Compare with Unraid</button>
              <button type="button" id="cc-undo" aria-label="Undo" title="Undo" disabled>↶</button>
              <button type="button" id="cc-redo" aria-label="Redo" title="Redo" disabled>↷</button>
            </div>
            <div class="cc-swatches">
              <fieldset class="crimson-core-choice" aria-describedby="crimson-core-holiday-status">
                <legend>Color palette</legend>
                <?php foreach (CHOICES['palette'] as $id => $label): ?>
                  <label data-crimson-core="<?= $id ?>">
                    <input type="radio" name="palette" value="<?= $id ?>" <?= $config['palette'] === $id ? 'checked' : '' ?>>
                    <span class="crimson-core-swatches" aria-hidden="true"></span><?= $label ?>
                  </label>
                <?php endforeach; ?>
                <div class="crimson-core-picker">
                  <input type="color" name="custom" aria-label="Custom accent" value="<?= esc($config['custom']) ?>">
                  <input type="text" aria-label="Custom hex color" aria-describedby="cc-hex-help" id="crimson-core-hex" maxlength="7"
                         spellcheck="false" value="<?= esc($config['custom']) ?>" pattern="#?([0-9a-fA-F]{3}){1,2}">
                </div>
              </fieldset>
              <small id="cc-hex-help">Choose a swatch or enter a three- or six-digit hex color.</small>
            </div>
            <small id="crimson-core-holiday-status" role="status" hidden></small>
          </div>
          <div class="cc-editor" aria-label="Theme controls" role="region" tabindex="0">
            <p role="status" id="cc-no-results" hidden>No matching settings. Try a shorter search.</p>
            <?php foreach ($sections as $id => [$title, $wiki]): ?>
              <section role="tabpanel" data-cc-section="<?= $id ?>" id="cc-section-<?= $id ?>"
                       aria-labelledby="cc-label-<?= $id ?>"<?= $id === 'overview' ? '' : ' hidden' ?>>
                <div class="cc-heading">
                  <strong id="cc-label-<?= $id ?>" tabindex="-1" role="heading" aria-level="3"><?= esc($title) ?></strong>
                  <button type="button" data-cc-reset-section="<?= $id ?>" aria-label="Reset <?= esc($title) ?>" hidden>Reset</button>
                  <a href="https://github.com/alexphillips-dev/Crimson-Core/wiki/<?= $wiki ?>" target="_blank" rel="noopener noreferrer" aria-label="<?= esc($title) ?> guide in the wiki">Guide ↗</a>
                </div>
                <?php
                switch ($id) {
                    case 'overview':
                        toggle($config, 'enabled', 'Enable Crimson Core', 'Apply to the WebGUI for everyone using this server.', $blocked);
                        $shortcuts = [
                            'profiles' => ['Choose a preset', 'Looks and schedules'],
                            'header' => ['Change artwork', 'Scenes and rotation'],
                            'login' => ['Style login screen', 'Backdrop and layout'],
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
                          <strong id="cc-links-title">Quick links</strong>
                          <small id="cc-deviations"></small>
                        </div>
                        <div class="cc-shortcuts" role="group" aria-labelledby="cc-links-title">
                          <?php foreach ($shortcuts as $target => [$action, $hint]): ?>
                            <button type="button" data-cc-link="<?= $target ?>" aria-controls="cc-section-<?= $target ?>">
                              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="<?= $sections[$target][2] ?>"/></svg>
                              <span><?= esc($action) ?><small><?= esc($hint) ?></small></span>
                            </button>
                          <?php endforeach; ?>
                        </div>
                        <?php if ($release): ?>
                        <details id="cc-news" data-version="<?= esc($release['version']) ?>">
                          <summary>What’s new · <?= esc($release['version']) ?> <span></span></summary>
                          <?php foreach ($release['changes'] as $version => $lines): ?>
                            <div data-release="<?= esc($version) ?>"<?= $version === $release['version'] ? '' : ' hidden' ?>>
                              <?php if ($version !== $release['version']): ?><strong><?= esc($version) ?></strong><?php endif; ?>
                              <ul><?php foreach ($lines as $line): ?><li><?= esc($line) ?></li><?php endforeach; ?></ul>
                            </div>
                          <?php endforeach; ?>
                        </details>
                        <?php endif; ?>
                        <?php
                        break;
                    case 'colors':
                        ?><small>Choose a palette in Live preview, then refine your colors here.</small><?php
                        break;
                    case 'layout':
                        dropdown($config, 'surface', 'Surface style');
                        toggle($config, 'compact', 'Compact spacing', 'Reduce spacing in widgets, titles and disk rows.');
                        if (function_exists(__NAMESPACE__ . '\\viewControls')) viewControls($config);
                        break;
                    case 'typography':
                        dropdown($config, 'font', 'Body typeface');
                        ?>
                        <details>
                          <summary>Advanced typography</summary>
                          <?php
                          dropdown($config, 'heading', 'Headings');
                          dropdown($config, 'numbers', 'Numbers and meters');
                          dropdown($config, 'code', 'Code and logs');
                          dropdown($config, 'size', 'Text scale');
                          dropdown($config, 'weight', 'Body weight');
                          ?>
                          <small>Typography sets the body font. Match body follows that selection.</small>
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
                        ?>
                        <details id="crimson-core-login-options">
                          <summary>Login screen options</summary>
                          <?php
                          toggle($config, 'login', 'Theme the login screen', 'Applies to everyone before sign-in. Unraid keeps its native login form, SSO and password recovery.');
                          if (!$previewAvailable): ?><small>Login preview unavailable until the missing files are restored.</small><?php endif;
                          dropdown($config, 'loginArt', 'Login artwork');
                          dropdown($config, 'loginLayout', 'Panel position');
                          dropdown($config, 'loginStyle', 'Panel style');
                          slider($config, 'loginDim', 'Background dimming');
                          toggle($config, 'loginMotion', 'Animate background', 'Independent of banner motion. Respects Reduce motion and your device preferences.');
                          ?>
                          <small>Turn off login styling to keep the native sign-in page. Save and reload the login page to see changes.</small>
                        </details>
                        <?php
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
                          <summary>Artwork and effects</summary>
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
                          <legend>Artwork motion</legend>
                          <?php
                          toggle($config, 'animated', 'Animated artwork', 'Bring the landscape and foreground to life.');
                          toggle($config, 'particles', 'Atmospheric particles', 'Add drifting dust, sparks or shooting stars.');
                          dropdown($config, 'intensity', 'Animation intensity');
                          dropdown($config, 'speed', 'Animation speed');
                          ?>
                          <small class="crimson-core-reduced">Your system’s reduced motion setting pauses animations and flicker.</small>
                        </fieldset>
                        <?php
                        break;
                    case 'holidays':
                        toggle($config, 'holidays', 'Holidays', 'Use seasonal colors and artwork on the server’s local holiday dates.');
                        if (isset(CHOICES['region'])) {
                            dropdown($config, 'region', 'Holiday calendar');
                            dropdown($config, 'holidayMotion', 'Holiday motion');
                            ?>
                            <details class="cc-exclusions">
                              <summary>Skip selected holidays</summary>
                              <input type="text" hidden name="holidaySkip" value="<?= esc($config['holidaySkip']) ?>">
                              <small>Checked dates keep your everyday appearance.</small>
                              <?php foreach (HOLIDAY_LABELS as $key => $holiday): ?>
                                <label><input type="checkbox" data-cc-skip="<?= esc($key) ?>"> <?= esc($holiday) ?></label>
                              <?php endforeach; ?>
                            </details>
                            <?php
                        }
                        break;
                    case 'integrations':
                        toggle($config, 'integration', 'Plugin integration', 'Identify the theme to FolderView Plus and style compatible plugins. Native colors still apply when off.');
                        dropdown($config, 'apps', 'App Store cards');
                        if (function_exists(__NAMESPACE__ . '\\integrationControls')) {
                            ?><fieldset id="cc-integration-options"><legend>Companion plugins</legend><?php
                            integrationControls($config);
                            ?></fieldset><?php
                        }
                        break;
                    case 'advanced':
                        ?><button type="button" id="cc-factory">Reset appearance to defaults</button>
                        <small>Keep your saved profiles and current activation state. Review the changes before saving.</small><?php
                        if (function_exists(__NAMESPACE__ . '\\healthPanel')) healthPanel($state, $dir);
                        break;
                }
                if (function_exists(__NAMESPACE__ . '\\panelExtras')) panelExtras($id, $config, $dir);
                ?>
              </section>
            <?php endforeach; ?>
          </div>
        </div>
        <dialog id="cc-gallery" aria-labelledby="cc-gallery-title">
          <div class="cc-heading"><strong id="cc-gallery-title"></strong><button type="button" id="cc-gallery-close">Close</button></div>
          <div class="cc-gallery-grid"></div>
        </dialog>
      </fieldset>
      <div class="crimson-core-actions">
        <button type="button" value="restore">Restore native theme</button>
        <span id="crimson-core-feedback" role="status" aria-live="polite">No changes</span>
        <button type="reset">Discard</button>
        <button type="submit" value="save">Save changes</button>
      </div>
      <?php if ($sessionControl && !$paused): ?>
      <div class="crimson-core-help cc-session">
        <span>Pause styling in this browser until sign-out. Other sessions and the login screen stay unchanged. Save or discard edits first.</span>
        <button type="submit" form="cc-session-form">Pause in this browser</button>
      </div>
      <?php endif; ?>
      <small class="crimson-core-help">For recovery, open <a href="/Settings/CrimsonCore?crimson-core=off">this page without the theme</a>. Restore keeps your appearance preferences.</small>
    </form>
    <?php
    if (!$active && !in_array('appearance.js', $missing, true)) {
        appearanceScript();
        if (!in_array('scenes.js', [...$missing, ...$optional], true)) {
            sceneScript();
        }
    }
    ?>
    <script defer src="<?= asset('settings.js') ?>"></script>
    <?php if (!in_array('profiles.js', $optional, true)): ?>
    <script defer src="<?= asset('profiles.js') ?>"></script>
    <?php endif; ?>
    <?php if ($previewAvailable): ?>
    <script defer src="<?= asset('login-preview.js') ?>"></script>
    <?php endif; ?>
    <?php
}

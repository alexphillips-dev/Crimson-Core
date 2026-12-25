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
          <option value="<?= esc($id) ?>" <?= $config[$name] === $id ? 'selected' : '' ?>><?= esc($label) ?></option>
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

function panel(array $state, array $query, string $dir = DIRECTORY): void
{
    [$config, $invalid] = readConfig($dir);
    $revision = configRevision($config, $invalid, $dir);
    $reason = bypass($state, $query, $dir);
    $conflicts = themeConflicts();
    [, , $missing] = runtimeAssets($config, false, true);
    $loginMissing = missingLoginAssets($config);
    $previewAvailable = !array_intersect($loginMissing, ['login-preview.js', 'login.css']);
    $loginWarning = ($query['crimson-core-login'] ?? '') === 'warning';
    $blocked = $missing || $conflicts || bypass($state, [], $dir) !== '';
    $active = $config['enabled'] && !$reason && !$blocked;
    $status = match (true) {
        (bool)$missing => 'Repair needed',
        (bool)$conflicts => 'Paused',
        $reason !== '' => 'Bypassed',
        $active && ($loginMissing || $loginWarning) => 'Login needs repair',
        $active => 'Active',
        default => 'Native theme',
    };
    if ($blocked) {
        $config['enabled'] = false;
    }
    ?>
    <?php if ($missing): ?>
    <div id="crimson-core-repair" role="alert">
      <strong>Crimson Core could not load.</strong>
      Missing or unreadable files include <?= esc(implode(', ', $missing)) ?>.
      Reinstall Crimson Core from <a href="/Plugins">Plugins</a> to repair the installation.
      Your preferences are preserved.
    </div>
    <?php if (array_intersect($missing, ['settings.js', 'save.php'])): ?>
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
    <form id="crimson-core-settings" action="<?= URL ?>save.php" method="post" autocomplete="off"
          data-crimson-core="<?= esc($config['palette']) ?>" data-revision="<?= $revision ?>">
      <div class="crimson-core-top">
        <div><span class="crimson-core-slashes" aria-hidden="true"></span> Crimson Core <b>/</b> WebGUI theme</div>
        <span id="crimson-core-state"><?= $status ?></span>
      </div>
      <div id="crimson-core-conflict" role="alert" <?= $conflicts ? '' : 'hidden' ?>>
        <strong>Crimson Core is paused</strong>
        <div>To prevent conflicting WebGUI styles, Crimson Core stays off while these themes are installed.</div>
        <b><?= esc(implode(', ', $conflicts)) ?></b>
        <div>Uninstall the listed themes in <a href="/Plugins">Plugins</a>, then reload this page to restore your saved setting.</div>
      </div>
      <?php if ($reason): ?><div class="crimson-core-warning" role="status"><?= esc($reason) ?></div><?php endif; ?>
      <?php if ($loginMissing || $loginWarning): ?>
        <div class="crimson-core-warning" id="crimson-core-login-repair" role="alert">
          <?php if ($loginWarning): ?>
            <strong>Preferences saved, but login styling could not be refreshed.</strong>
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
      <fieldset id="crimson-core-controls">
      <div class="crimson-core-columns">
        <div>
          <?php toggle($config, 'enabled', 'Enable Crimson Core', 'Apply to the WebGUI for everyone using this server.', $blocked); ?>
          <div id="crimson-core-sample" aria-label="Appearance preview with sample data">
            <div class="crimson-core-brand" aria-hidden="true"></div>
            <div class="crimson-core-sample-row"><b>Array</b><span>Sample data</span></div>
            <div class="crimson-core-sample-row"><span>Disk 1</span><span class="crimson-core-ok">● Online</span><span>31 °C</span></div>
            <div class="crimson-core-sample-row"><span>Disk 2</span><span class="crimson-core-check">▲ Check</span><span>46 °C</span></div>
            <div class="crimson-core-track"><span></span></div>
            <div class="crimson-core-sample-row"><span>7.2 TB used</span><b>60%</b></div>
          </div>
          <fieldset class="crimson-core-choice">
            <legend>Color palette</legend>
            <?php foreach (CHOICES['palette'] as $id => $label): ?>
              <label data-crimson-core="<?= $id ?>">
                <input type="radio" name="palette" value="<?= $id ?>" <?= $config['palette'] === $id ? 'checked' : '' ?>>
                <span class="crimson-core-swatches" aria-hidden="true"></span><?= $label ?>
              </label>
            <?php endforeach; ?>
            <div class="crimson-core-picker">
              <input type="color" name="custom" aria-label="Custom accent" value="<?= esc($config['custom']) ?>">
              <input type="text" aria-label="Custom hex color" id="crimson-core-hex" maxlength="7"
                     spellcheck="false" value="<?= esc($config['custom']) ?>" pattern="#?[0-9a-fA-F]{6}">
            </div>
          </fieldset>
          <small>Pick a swatch or enter a six-digit hex color. Very dark accents lighten automatically for readability.</small>
          <?php toggle($config, 'holidays', 'Holidays', 'Use seasonal colors and artwork for the WebGUI and themed login on U.S. holidays.'); ?>
          <small id="crimson-core-holiday-status" role="status" hidden></small>
        </div>
        <div>
          <?php
          dropdown($config, 'surface', 'Surface style');
          dropdown($config, 'ambient', 'Background');
          dropdown($config, 'apps', 'App Store cards');
          dropdown($config, 'art', 'Header artwork');
          toggle($config, 'wordmark', 'Show Crimson Core title', 'Display the name alongside the artwork on wide screens.');
          dropdown($config, 'font', 'Typography');
          toggle($config, 'compact', 'Compact spacing', 'Reduce spacing in widgets, titles and disk rows.');
          toggle($config, 'glow', 'Accent glow', 'Highlight the active tab and focused settings cards.');
          toggle($config, 'scan', 'CRT scanlines', 'Add fine horizontal lines to the header only.');
          toggle($config, 'motion', 'Signal flicker', 'Briefly pulse the header brightness independently of artwork motion.');
          toggle($config, 'integration', 'Plugin integration', 'Identify the theme to FolderView Plus and style compatible plugins. Native colors still apply when off.');
          ?>
        </div>
      </div>
      <details id="crimson-core-login-options">
        <summary>Login screen</summary>
        <div class="crimson-core-columns">
          <div>
            <?php toggle($config, 'login', 'Theme the login screen', 'Applies to everyone before sign-in. Unraid keeps its native login form, SSO and password recovery.'); ?>
            <?php if ($previewAvailable): ?>
            <div id="crimson-core-login-slot">
              <div id="crimson-core-login-preview" role="img" aria-label="Login design preview with sample data"></div>
            </div>
            <small id="crimson-core-login-caption" role="status"></small>
            <button type="button" id="crimson-core-login-expand">Expand preview</button>
            <dialog id="crimson-core-login-dialog" aria-label="Login screen preview">
              <button type="button">Close preview</button>
            </dialog>
            <?php else: ?>
              <small>Login preview unavailable until the missing files are restored.</small>
            <?php endif; ?>
          </div>
          <div>
            <?php
            dropdown($config, 'loginArt', 'Login artwork');
            dropdown($config, 'loginLayout', 'Panel position');
            dropdown($config, 'loginStyle', 'Panel style');
            slider($config, 'loginDim', 'Background dimming');
            toggle($config, 'loginMotion', 'Animate background', 'Independent of banner motion. Respects Reduce motion and your device preferences.');
            ?>
          </div>
        </div>
        <small class="crimson-core-login-help">Turn off login styling to keep the native sign-in page. Save and reload the login page to see changes. Holidays temporarily replace your chosen scene and palette.</small>
      </details>
      <details>
        <summary>Advanced typography</summary>
        <div class="crimson-core-columns">
          <div>
            <?php
            dropdown($config, 'heading', 'Headings');
            dropdown($config, 'numbers', 'Numbers and meters');
            dropdown($config, 'code', 'Code and logs');
            ?>
          </div>
          <div>
            <?php
            dropdown($config, 'size', 'Text scale');
            dropdown($config, 'weight', 'Body weight');
            ?>
            <small>Typography sets the body font. Match body follows that selection.</small>
          </div>
        </div>
      </details>
      <details>
        <summary>Artwork and effects</summary>
        <div class="crimson-core-columns">
          <div>
            <?php
            slider($config, 'brightness', 'Brightness');
            slider($config, 'saturation', 'Saturation');
            slider($config, 'opacity', 'Artwork opacity');
            slider($config, 'strength', 'Glow intensity');
            ?>
          </div>
          <div>
            <?php
            toggle($config, 'vignette', 'Header vignette', 'Shade the edges of the artwork.');
            toggle($config, 'halo', 'Header glow', 'Extend soft light beneath the header.');
            toggle($config, 'effects', 'Interactive effects', 'Smooth button and card transitions. Unraid controls meter movement.');
            toggle($config, 'reduce', 'Reduce motion', 'Pause artwork, flicker, ambient particles and transitions.');
            ?>
          </div>
        </div>
      </details>
      <fieldset class="crimson-core-animation">
        <legend>Artwork motion</legend>
        <div class="crimson-core-columns">
          <div>
            <?php
            toggle($config, 'animated', 'Animated artwork', 'Bring the landscape and foreground to life.');
            toggle($config, 'particles', 'Atmospheric particles', 'Add drifting dust, sparks or shooting stars.');
            ?>
          </div>
          <div>
            <?php
            dropdown($config, 'intensity', 'Animation intensity');
            dropdown($config, 'speed', 'Animation speed');
            ?>
          </div>
        </div>
        <small class="crimson-core-reduced">Your system’s reduced motion setting pauses animations and flicker.</small>
      </fieldset>
      </fieldset>
      <div class="crimson-core-actions">
        <button type="button" value="restore">Restore native theme</button>
        <span id="crimson-core-feedback" role="status" aria-live="polite">No changes</span>
        <button type="reset">Discard</button>
        <button type="submit" value="save">Save changes</button>
      </div>
      <small class="crimson-core-help">For recovery, open <a href="/Settings/CrimsonCore?crimson-core=off">this page without the theme</a>. Restore keeps your appearance preferences.</small>
    </form>
    <?php
    if (!$active && !in_array('appearance.js', $missing, true)) {
        appearanceScript();
        if (!in_array('scenes.js', $missing, true)) {
            sceneScript();
        }
    }
    ?>
    <script defer src="<?= asset('settings.js') ?>"></script>
    <?php if ($previewAvailable): ?>
    <script defer src="<?= asset('login-preview.js') ?>"></script>
    <?php endif; ?>
    <?php
}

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
        <?= $config[$name] ? 'checked' : '' ?> <?= $disabled ? 'disabled' : '' ?>>
    </label>
    <?php
}

function panel(array $state, array $query, string $dir = DIRECTORY): void
{
    [$config, $invalid] = readConfig($dir);
    $reason = bypass($state, $query, $dir);
    $blocked = bypass($state, [], $dir) !== '';
    $active = $config['enabled'] && !$reason;
    if ($blocked) {
        $config['enabled'] = false;
    }
    ?>
    <link rel="stylesheet" href="<?= asset('tokens.css') ?>">
    <link rel="stylesheet" href="<?= asset('settings.css') ?>">
    <form id="crimson-core-settings" action="<?= URL ?>save.php" method="post" autocomplete="off"
          data-crimson-core="<?= esc($config['palette']) ?>">
      <div class="crimson-core-top">
        <div><span class="crimson-core-slashes" aria-hidden="true"></span> Crimson Core <b>/</b> WebGUI theme</div>
        <span id="crimson-core-state"><?= $reason ? 'Bypassed' : ($active ? 'Active' : 'Native theme') ?></span>
      </div>
      <?php if ($reason): ?><div class="crimson-core-warning" role="status"><?= esc($reason) ?></div><?php endif; ?>
      <?php if ($invalid): ?>
        <div class="crimson-core-warning" role="alert">Preferences could not be read. Saving replaces them with your selections.</div>
      <?php endif; ?>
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
          </fieldset>
          <small>Choose a palette to preview the controls and header artwork. The preview uses sample data.</small>
        </div>
        <div>
          <?php foreach (['art' => 'Header artwork', 'font' => 'Typography'] as $key => $title): ?>
          <label class="crimson-core-option"><strong><?= $title ?></strong>
            <select name="<?= $key ?>">
              <?php foreach (CHOICES[$key] as $id => $label): ?>
                <option value="<?= $id ?>" <?= $config[$key] === $id ? 'selected' : '' ?>><?= $label ?></option>
              <?php endforeach; ?>
            </select>
          </label>
          <?php if ($key === 'art') {
              toggle($config, 'wordmark', 'Show Crimson Core title', 'Display the name alongside the artwork on wide screens.');
          } ?>
          <?php endforeach; ?>
          <?php
          toggle($config, 'compact', 'Compact spacing', 'Reduce spacing in widgets, titles and disk rows.');
          toggle($config, 'glow', 'Accent glow', 'Highlight the active tab and focused settings cards.');
          toggle($config, 'scan', 'CRT scanlines', 'Add fine horizontal lines to the header only.');
          toggle($config, 'motion', 'Signal flicker', 'Briefly pulse the artwork. Respects reduced motion.');
          toggle($config, 'integration', 'Plugin integration', 'Identify the theme to FolderView Plus and style compatible plugins. Native colors still apply when off.');
          ?>
        </div>
      </div>
      <div class="crimson-core-actions">
        <button type="submit" value="restore">Restore native theme</button>
        <span id="crimson-core-feedback" role="status" aria-live="polite">No changes</span>
        <button type="reset">Discard</button>
        <button type="submit" value="save">Save changes</button>
      </div>
      <small class="crimson-core-help">For recovery, open <a href="/Settings/CrimsonCore?crimson-core=off">this page without the theme</a>. Restore keeps your appearance preferences.</small>
    </form>
    <script defer src="<?= asset('settings.js') ?>"></script>
    <?php
}

<?php
declare(strict_types=1);

namespace CrimsonCore;

header('Content-Type: text/html; charset=UTF-8');
header('Cache-Control: no-store');
header('X-Frame-Options: SAMEORIGIN');
header("Content-Security-Policy: frame-ancestors 'self'; form-action 'self'; base-uri 'none'; object-src 'none'");
if (session_status() !== PHP_SESSION_ACTIVE) session_start(['read_and_close'=>true]);
if (empty($_SESSION['unraid_user'])) {
    http_response_code(403);
    exit('Sign in to Unraid to manage Crimson Core Login.');
}
if (session_status() === PHP_SESSION_ACTIVE) session_write_close();
$state = @parse_ini_file('/var/local/emhttp/var.ini', false, INI_SCANNER_RAW) ?: [];
$token = $state['csrf_token'] ?? '';

function h(string $value): string
{
    return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function control(array $settings, string $key, string $label): void
{
    $value = $settings[$key];
    echo '<label class="row"><span>', h(tr($label)), '</span>';
    $attrs = ' data-setting name="' . $key . '"';
    if (is_bool($value)) {
        echo '<input type="checkbox" role="switch"', $attrs, ($value ? ' checked' : ''), '>';
    } elseif (isset(CHOICES[$key])) {
        echo '<select', $attrs, '>';
        foreach (CHOICES[$key] as $id => $text) {
            // Neither a browser session nor device-specific time is available to the job.
            if (($key === 'rotation' && $id === 'session') || ($key === 'schedule' && $id === 'system')) continue;
            echo '<option value="', h((string)$id), '"', ((string)$id === $value ? ' selected' : ''), '>', h(tr($text)), '</option>';
        }
        echo '</select>';
    } elseif (isset(RANGES[$key])) {
        [$low, $high] = RANGES[$key];
        echo '<span class="slider"><input type="range"', $attrs, ' min="', $low, '" max="', $high,
            '" value="', $value, '"><output>', $value, '%</output></span>';
    } else {
        $type = str_ends_with($key, 'Start') ? 'time' : 'color';
        echo '<input type="', $type, '"', $attrs, ' value="', h($value), '">';
    }
    echo '</label>';
}

function restoreForm(string $token): void
{
    echo '<form method="post" action="/plugins/crimson-core-login/save.php">',
        '<input type="hidden" name="csrf_token" value="', h($token), '">',
        '<input type="hidden" name="crimson_core_login_csrf" value="', h($token), '">',
        '<input type="hidden" name="recovery" value="1">',
        '<button name="action" value="restore">Restore native login</button></form>';
}

try {
    if (!$token) throw new \RuntimeException();
    require_once __DIR__ . '/lib/Recovery.php';
    foreach (['Theme', 'Login', 'Companion', 'Uploads'] as $module) {
        if (!loadModule($module)) throw new \RuntimeException();
    }
    [$cfg, $invalid] = readConfig();
    $revision = configRevision($cfg, $invalid);
    $image = imageRevision('login', DIRECTORY);
    $cfg['login'] = $cfg['enabled'] && $cfg['login'];
    $core = coreAppearance(DIRECTORY);
    $reason = companionConflict($state);
    $build = loadHealth() ? releaseInfo() : [];
    $sync = loginStatus()['state'] ?? 'unknown';
    $job = loginSchedulePresent(DIRECTORY);
    $view = companionTheme($cfg, DIRECTORY, new \DateTimeImmutable());
    $accent = loginSceneAccent(loginColors($view), null);
} catch (\Throwable) {
    http_response_code(503);
    echo '<p role="alert">Login settings are unavailable. Reinstall Crimson Core Login from Plugins.</p>';
    if ($token) restoreForm($token);
    exit;
}
?>
<!doctype html>
<html lang="<?= h(uiLocale()) ?>">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Crimson Core Login</title>
<link rel="stylesheet" href="<?= h(asset('editor.css')) ?>">
<script defer src="<?= h(asset('editor.js')) ?>"></script>
</head>
<body style="--accent:<?= h($accent) ?>">
<header>
  <h1>Crimson Core Login</h1>
  <span><?= h(($build['version'] ?? '') . ' · ' . ($build['channel'] ?? '')) ?></span>
</header>
<?php if ($invalid): ?><p role="alert">The saved preferences are invalid. Restore native login before editing.</p><?php endif; ?>
<?php if ($reason): ?><p role="alert"><?= h($reason) ?></p><?php endif; ?>
<?php if (str_starts_with($sync, 'failed-') || ($cfg['login'] && !$job)): ?>
  <p role="alert" id="warning">Login styling needs attention. Refresh the saved design or restore native login before signing out.</p>
<?php endif; ?>
<main>
  <section class="monitor">
    <div class="line">
      <h2><?= h(tr('Live preview')) ?></h2>
      <button type="button" id="expand">Expand</button>
    </div>
    <div class="buttons" id="devices" role="group" aria-label="Login preview size">
      <button type="button" data-size="1440 810" aria-pressed="true">Desktop</button>
      <button type="button" data-size="2560 1080" aria-pressed="false">Ultrawide</button>
      <button type="button" data-size="390 844" aria-pressed="false">Phone</button>
      <button type="button" id="art-only" aria-pressed="false">Artwork only</button>
    </div>
    <dialog id="expanded" aria-label="Login preview"><button type="button" id="close">Close</button></dialog>
    <div id="canvas"><iframe title="Sample login design" tabindex="-1" sandbox="allow-same-origin"></iframe></div>
    <template id="sample">
      <section id="login">
        <div class="logo"><div class="wordmark">UNRAID</div></div>
        <div class="content"><h1>unraid-server</h1><h2>Media server</h2>
          <div class="case"><svg viewBox="0 0 48 48" width="48" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M3 17 12 4h24l9 13v25H3zM3 17h42M3 25h42M3 33h42M9 21h4m-4 8h4m-4 8h4"/></svg></div>
          <div class="form"><span class="cc-field">Username</span><span class="cc-field">Password</span>
            <span class="button">Login</span></div>
          <span class="cc-link">Password recovery</span>
        </div>
      </section>
    </template>
    <div class="line">
      <span role="status" id="caption">Preparing preview…</span>
      <select aria-label="Preview mode" id="mode">
        <option value="">Now</option><option value="base">Base scene</option><option value="date">Other date</option>
      </select>
    </div>
    <label class="row" hidden id="date-row">Preview date <input type="date" id="date" value="<?= date('Y-m-d') ?>"></label>
    <small>Sample only. Previews never change the sign-in screen.</small>
    <p><?= $core ? 'Using saved Core colors, calendar, display mode and motion limits. Changes in Core can take a minute to appear here.'
      : 'Standalone mode. Configure colors and seasonal artwork below.' ?></p>
    <div class="line"><span>Login status</span><strong id="sync"><?= h($sync) ?></strong></div>
    <div class="line"><span>Refresh schedule</span><span id="schedule"><?= $job ? 'Present' : 'Absent' ?></span></div>
    <button type="button" id="repair">Refresh saved design</button>
  </section>
  <form id="editor" autocomplete="off" method="post" action="<?= h(URL) ?>save.php" data-revision="<?= h($revision) ?>" data-image="<?= h($image) ?>">
    <input type="hidden" name="csrf_token" value="<?= h($token) ?>">
    <fieldset<?= $invalid ? ' disabled' : '' ?>>
      <?php control($cfg, 'login', 'Theme the login screen'); ?>
      <small>Styles the native Unraid sign-in screen for everyone. Save login settings separately from the WebGUI theme.</small>
      <?php
      control($cfg, 'loginArt', 'Login artwork');
      ?>
      <button id="browse" type="button">Browse scenes</button>
      <dialog id="gallery" aria-label="Login artwork gallery">
        <div class="line">
          <select id="group" aria-label="Artwork category">
            <option value="all">All scenes</option><option value="favorites">Favorites</option>
          </select>
          <button type="button" id="gallery-close">Close</button>
        </div>
        <div id="scenes"></div>
        <p id="empty" hidden>No favorites yet. Choose a star to favorite a scene.</p>
      </dialog>
      <?php
      control($cfg, 'loginLayout', 'Panel position');
      control($cfg, 'loginStyle', 'Panel style');
      control($cfg, 'loginDim', 'Background dimming');
      control($cfg, 'rotateLogin', $core ? 'Match timed header rotation' : 'Rotate login artwork');
      if (!$core) control($cfg, 'rotation', 'Rotation interval');
      if ($cfg['profiles'] !== '[]') {
          control($cfg, 'schedule', 'Imported timed looks');
          echo '<small>Uses the original day and night scenes. Turn off to use your base scene all day.</small>';
      }
      ?>
      <details open>
        <summary><?= h(tr('Upload login image')) ?></summary>
        <small>Visible before sign-in. PNG, JPEG or WebP, up to 1.5 MiB and 16 megapixels. Upload immediately replaces the stored image. Save a different scene before removal.</small>
        <input type="file" aria-label="Login image" id="file" accept="image/png,image/jpeg,image/webp">
        <div class="buttons"><button type="button" id="upload">Upload image</button>
          <button type="button" id="remove" <?= $image === '' ? 'disabled' : '' ?>>Remove image</button></div>
        <div id="crop" <?= $image === '' ? 'hidden' : '' ?>>
          <?php foreach (array_combine(LOGIN_IMAGE, ['Zoom','Horizontal position','Vertical position','Mobile horizontal','Mobile vertical','Tint image','Animate pan']) as $key=>$label) control($cfg, $key, $label); ?>
        </div>
      </details>
      <details open>
        <summary>Motion</summary>
        <?php
        control($cfg, 'loginMotion', 'Animate background');
        control($cfg, 'loginIntensity', 'Login animation intensity');
        control($cfg, 'loginRate', 'Login frame rate');
        control($cfg, 'loginIdle', 'Pause login motion when idle');
        control($cfg, 'loginHoliday', 'Holiday login intensity');
        ?>
        <small>Reduced motion takes priority. Click or tap the login screen to resume after the idle timer.</small>
      </details>
      <details>
        <summary>Animation layers</summary>
        <?php
        foreach (['loginEnvironment'=>'Environmental movement','loginParticles'=>'Atmospheric particles',
            'loginLighting'=>'Dynamic lighting','loginReflections'=>'Animated reflections','loginEvents'=>'Special events'] as $key=>$label) control($cfg, $key, $label);
        ?>
      </details>
      <?php if (!$core): ?>
        <details>
          <summary>Colors and holidays</summary>
          <?php
          foreach (['palette'=>'Color palette','custom'=>'Custom accent','paletteAccent'=>'Named palette accent',
              'scheme'=>'Display mode','lightStart'=>'Light from','darkStart'=>'Dark from','reduce'=>'Reduce motion',
              'holidays'=>'Holidays','region'=>'Holiday calendar'] as $key=>$label) control($cfg, $key, $label);
          ?>
          <small>Holidays override the scene and colors on matching server dates. Saved Core preferences take priority when Core is installed.</small>
        </details>
      <?php endif; ?>
    </fieldset>
  </form>
</main>
<footer>
  <span role="status" id="status"></span>
  <div class="buttons">
    <?php restoreForm($token); ?>
    <button id="reset" type="button">Discard</button>
    <button id="save" type="submit" form="editor" <?= $invalid ? 'disabled' : '' ?>>Save login settings</button>
  </div>
</footer>
</body>
</html>

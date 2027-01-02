<?php
declare(strict_types=1);

namespace CrimsonCore;

use CrimsonCoreLogin as Companion;

// Shipped only by Login. Keep both plugin runtimes isolated while using
// the host form controls, locale, theme variables and live preview column.
final class LoginEditor
{
    public static function connect(array $release): ?array
    {
        require_once __DIR__ . '/Theme.php';
        if (!Companion\loadModule('Companion') || !Companion\companionCoreInstalled()
            || !Companion\loadModule('Uploads') || !Companion\loadModule('AssetVersions')
            || !Companion\loadModule('LoginRecovery')) return null;
        [$saved, $invalid] = Companion\readConfig();
        if ($invalid || !is_file(Companion\DIRECTORY . '/settings.json')) return null;
        $asset = static fn(string $name): string => Companion\asset($name) . '&build=' . $release['version'];
        $defaults = Companion\LOGIN_DEFAULTS + ['rotateLogin'=>Companion\DEFAULTS['rotateLogin']];
        $values = ['login'=>$saved['enabled'] && $saved['login']] + array_intersect_key($saved, $defaults);
        // Older combined builds could store login scenes in timed profiles.
        // Let their owners opt out without changing Core's profile schedule.
        if ($saved['profiles'] !== '[]' && ($saved['dayProfile'] || $saved['nightProfile'])) {
            $defaults['loginSchedule'] = false;
            $values['loginSchedule'] = $saved['schedule'] === 'time';
        }
        return [
            'client'=>['defaults'=>$defaults, 'revision'=>Companion\configRevision($saved, false),
                'gallery'=>$asset('gallery.js'), 'preview'=>$asset('holiday-preview.js')],
            'values'=>$values,
            'images'=>['login'=>Companion\imageRevision('login', Companion\DIRECTORY)],
            'warning'=>str_starts_with(Companion\loginStatus()['state'] ?? '', 'failed'),
            'missingJob'=>$values['login'] && !Companion\loginSchedulePresent(Companion\DIRECTORY),
            'channel'=>$release['channel'],
            'asset'=>static fn(string $name): string => esc($asset($name)),
        ];
    }

    public static function monitor(): void
    {
        ?>
          <div id="cc-login-monitor" hidden>
            <div id="crimson-core-login-slot">
              <div id="crimson-core-login-preview" role="img" aria-label="<?= esc(tr('Login design preview with sample data')) ?>"></div>
            </div>
            <small id="crimson-core-login-caption" role="status"></small>
            <button type="button" id="crimson-core-login-expand"><?= esc(tr('Expand preview')) ?></button>
            <dialog id="crimson-core-login-dialog" aria-label="<?= esc(tr('Login screen preview')) ?>">
              <button type="button"><?= esc(tr('Close preview')) ?></button>
            </dialog>
          </div>
        <?php
    }

    public static function controls(array $config, bool $previewAvailable, ?array $extension): void
    {
        $preview = $extension ? $extension['asset']('login-preview.js') : asset('login-preview.js');
        $range = $extension ? Companion\RANGES['loginDim'] : RANGES['loginDim'];
        $choice = static fn(string $name, string $title) =>
            dropdown($config, $name, $title, choices: $extension ? Companion\CHOICES[$name] : CHOICES[$name]);
        ?>
        <details id="crimson-core-login-options"<?php if ($previewAvailable): ?> data-preview-src="<?= $preview ?>"<?php endif; ?>>
          <summary><?= esc(tr('Login screen options')) ?></summary>
          <?php
          toggle($config, 'login', 'Theme the login screen', 'Applies to everyone before sign-in. Unraid keeps its native login form, SSO and password recovery.');
          if (!$previewAvailable): ?><small><?= esc(tr('Login preview unavailable until the missing files are restored.')) ?></small><?php endif;
          if (isset($config['loginSchedule'])) {
              toggle($config, 'loginSchedule', 'Imported timed looks', 'Use the imported day and night scenes. Turn off to use the previewed scene all day.');
          }
          $choice('loginArt', 'Login artwork');
          $choice('loginLayout', 'Panel position');
          $choice('loginStyle', 'Panel style');
          slider($config, 'loginDim', 'Background dimming', $range);
          toggle($config, 'loginMotion', 'Animate background', 'Independent of banner motion. Respects Reduce motion and your device preferences.');
          $choice('loginIntensity', 'Login animation intensity');
          $choice('loginRate', 'Login frame rate');
          ?>
          <small><?= esc(tr('Subtle runs only environmental motion and particles at 15 fps. Cinematic, Dynamic and Maximum increase the pace. At these intensities, Display rate also plays the original animation.')) ?></small>
          <?php
          $choice('loginIdle', 'Pause login motion when idle');
          ?>
          <small><?= esc(tr('The timer starts when the login page loads. Click or tap to resume motion.')) ?></small>
          <?php
          $choice('loginHoliday', 'Holiday login intensity');
          ?>
          <small><?= esc(tr('Still under Holidays always stops holiday motion on the login screen.')) ?></small>
          <h4><?= esc(tr('Scene effects')) ?></h4>
          <small><?= esc(tr('At 15 fps, extra reflections and special events pause. Uploaded photos use their own pan setting.')) ?></small>
          <?php
          toggle($config, 'loginEnvironment', 'Environmental movement', 'Animate details such as clouds, machinery and passing traffic.');
          toggle($config, 'loginParticles', 'Atmospheric particles', 'Add drifting snow, sparks and other small details.');
          toggle($config, 'loginLighting', 'Dynamic lighting', 'Vary the brightness of local light sources.');
          toggle($config, 'loginReflections', 'Animated reflections', 'Bring movement to reflected light and surface details.');
          toggle($config, 'loginEvents', 'Special events', 'Occasionally show an extra moment unique to the scene.');
          ?>
          <small><?= esc(tr('Turn off login styling to keep the native sign-in page. Save and reload the login page to see changes.')) ?></small>
        </details>
        <?php
        if ($extension) {
            toggle($config, 'rotateLogin', 'Match login artwork', 'Timed rotation only. Sessions use this browser tab.');
            if ($extension['missingJob']) {
                ?><small class="crimson-core-warning" role="alert"><?= esc(tr('The login schedule is missing or invalid. Choose Refresh login styling to restore automatic updates.')) ?></small><?php
            }
            ?>
            <div class="cc-tools">
              <button type="button" data-cc-login-action="repair"><?= esc(tr('Refresh login styling')) ?></button>
              <button type="button" data-cc-login-action="restore"><?= esc(tr('Restore native login')) ?></button>
            </div>
            <?php
        }
    }
}

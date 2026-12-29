<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/Theme.php';

// Installation swaps the entire runtime. A worker that was waiting on the
// login lock must not write CSS using helpers from the previous installation.
define(__NAMESPACE__ . '\\LOGIN_HELPER_INODE', @fileinode(__FILE__));

require_once __DIR__ . '/Calendar.php';

function loginMix(string $a, string $b, float $fraction): string
{
    $color = '#';
    foreach ([1, 3, 5] as $i) {
        $start = hexdec(substr($a, $i, 2));
        $color .= sprintf('%02x', round($start + (hexdec(substr($b, $i, 2)) - $start) * $fraction));
    }
    return $color;
}

// Match customColors() and readable() without requiring Node on an Unraid server.
function loginAccent(string $seed, ?string $surface = null): string
{
    $luminance = static function (string $color): float {
        $value = 0;
        foreach ([1 => .2126, 3 => .7152, 5 => .0722] as $i => $weight) {
            $c = hexdec(substr($color, $i, 2)) / 255;
            $value += $weight * ($c <= .04045 ? $c / 12.92 : (($c + .055) / 1.055) ** 2.4);
        }
        return $value;
    };
    $target = ($luminance($surface ?? loginMix('#030407', $seed, .035)) + .05) * 4.55 - .05;
    for ($i = 0; $i < 100; ++$i) {
        $color = loginMix($seed, '#ffffff', $i / 100);
        if ($luminance($color) >= $target) return $color;
    }
    return '#ffffff';
}

const LOGIN_LIGHT_QUERY = '@media all /*login-light*/';

function loginFile(string $file): string
{
    $path = dirname(__DIR__) . '/' . $file;
    $value = is_file($path) && !is_link($path) ? @file_get_contents($path, false, null, 0, 1048576) : false;
    if (!$value || (str_ends_with($file, '.svg') && (!str_contains($value, '<svg ') || !str_ends_with(rtrim($value), '</svg>')))
        || ($file === 'login.css' && (substr_count($value, '/*login-vars*/') !== 1
            || substr_count($value, LOGIN_LIGHT_QUERY) !== 1 || !str_contains($value, '.cc-screen[data-light]')
            || substr_count($value, '{') !== substr_count($value, '}')))) {
        throw new \RuntimeException("Missing or incomplete login asset $file");
    }
    return $value;
}

// The login page has no theme script. Let the browser track its own scheme,
// and use the same server clock as the calendar for a scheduled change.
function loginScheme(array $config, \DateTimeImmutable $date): string
{
    $mode = $config['scheme'] ?? 'dark';
    if ($mode !== 'time') return $mode;
    $now = $date->format('H:i');
    $start = $config['lightStart'];
    $end = $config['darkStart'];
    $light = $start <= $end ? $now >= $start && $now < $end : $now >= $start || $now < $end;
    return $light ? 'light' : 'dark';
}

function loginCss(array $config, \DateTimeImmutable $date, string $dir = DIRECTORY): string
{
    $config = validate($config);
    if (!$config || !$config['enabled'] || !$config['login']) return '';
    $day = $config['holidays'] ? loginHoliday($date, $config) : null;
    $upload = !$day && $config['loginArt'] === 'upload';
    if ($day) {
        $data = json_decode(loginFile('login-holidays.json'), true, 8, JSON_THROW_ON_ERROR);
        $accent = $data[$day]['colors']['accent'] ?? '';
    } else {
        $data = json_decode(loginFile('login-palettes.json'), true, 8, JSON_THROW_ON_ERROR);
        $accent = match ($config['palette']) {
            'custom' => loginAccent($config['custom']),
            'named' => loginAccent($config['paletteAccent']),
            default => $data[$config['palette']]['accent'] ?? '',
        };
    }
    if (!is_string($accent) || !preg_match('/^#[a-f0-9]{6}$/iD', $accent)) throw new \RuntimeException('Invalid accent');
    if ($day) {
        $svg = loginFile("assets/login-holidays/$day.svg");
    } else {
        $background = $config['ambient']==='oled' ? '#000000' : (json_decode($config['colors'],true)['bg'] ?? null);
        if ($background && $accent) $accent = loginAccent($accent, $background);
        $svg = $upload ? '' : strtr(loginFile('assets/login-' . $config['loginArt'] . '.svg'), [
            '#ff4050' => $accent, '#ffadb0' => loginMix($accent, '#ffffff', .54),
            '#85182e' => loginMix('#100823', $accent, .5), '#290c20' => loginMix('#090618', $accent, .14),
        ]);
    }
    $side = $config['loginLayout'];
    $style = $config['loginStyle'];
    if ($side === 'right') $svg = str_replace('<svg ', '<svg class="mirrored" ', $svg);
    $moving = $config['loginMotion'] && !$config['reduce'] && (!$day || $config['holidayMotion'] !== 'still');
    $rate = $config['motionRate'];
    $timeline = $moving && $rate === 'full' && !$upload;
    $scene = $rate === 'full' ? 'full' : ($day ?: $config['loginArt']);
    $uploadVars = '';
    if ($upload) {
        require_once __DIR__ . '/Uploads.php';
        $image = customLoginImage($config, $dir);
        if (!is_string($image) || !preg_match('~^data:image/(?:png|jpeg|webp);base64,[a-zA-Z0-9+/=]+$~D', $image)) {
            throw new \RuntimeException('Missing custom login image');
        }
        $uploadVars = "--cc-upload-size:{$config['zoom']}%;--cc-upload-x:{$config['imageX']}%;--cc-upload-y:{$config['imageY']}%;"
            . "--cc-mobile-x:{$config['mobileX']}%;--cc-mobile-y:{$config['mobileY']}%;"
            . '--cc-upload-tint:' . ($config['imageTint'] ? '20%' : '0%') . ';'
            . '--cc-upload-move:' . ($moving && $config['imageMove'] ? 'cc-upload-pan' : 'none') . ';';
    }
    // SVG timelines animate independently of CSS. Strip their self-closing
    // elements as well as disabling keyframes, in sync with login-preview.js.
    $still = preg_replace('~<animate(?:Transform)?\b[^>]*/>~', '', $svg);
    $still = str_replace('</svg>', '<style>*{animation:none!important}</style></svg>', $still);
    // Every selector is constrained to the native login form, including on shared case styles.
    $scope = 'body:has(>section#login > .content > .form > form[action="/login"])';
    // Embedded SVG animations run on their own clock. At limited rates the
    // scene stays sharp and a small independent layer carries its motion.
    if (!$upload) $image = 'data:image/svg+xml;base64,' . base64_encode($timeline ? $svg : $still);
    $css = strtr(loginFile('login.css'), [
        LOGIN_LIGHT_QUERY => match (loginScheme($config, $date)) {
            'light' => '@media all',
            'system' => '@media (prefers-color-scheme: light)',
            default => '@media not all',
        },
        '.cc-screen[data-light]' => $scope,
        '.cc-screen' => $scope,
        '/*login-vars*/' => "--cc-accent:$accent;--cc-dim:{$config['loginDim']}%;"
            . ($moving ? '--cc-sparks:"";' : '')
            . "--cc-fps:var(--cc-fps-$rate);--cc-sky:var(--cc-sky-$scene,var(--cc-stars));"
            . "--cc-sky-path:var(--cc-path-$scene,cc-login-drift);--cc-sky-top:var(--cc-top-$scene,10%);"
            . '--cc-align:' . ['left'=>'flex-start', 'right'=>'flex-end', 'center'=>'center'][$side] . ';'
            . '--cc-flip:' . ($side === 'right' ? '-1' : '1') . ';'
            . '--cc-radius:' . ($style === 'terminal' ? '0px' : '18px') . ';'
            . '--cc-opacity:' . ($style === 'glass' ? '86%' : '100%') . ';'
            . '--cc-font:' . ($style === 'terminal' ? 'ui-monospace,monospace' : 'clear-sans,system-ui,sans-serif') . ';'
            . $uploadVars . '--cc-image:url("' . $image . '");',
    ]);
    // Embedded SVG images do not consistently inherit the page's motion preference.
    if ($timeline) {
        $css .= $scope . '{--cc-login-still:url("data:image/svg+xml;base64,' . base64_encode($still) . '")}'
            . '@media (prefers-reduced-motion:reduce){' . $scope . '{--cc-image:var(--cc-login-still)}}';
    }
    // A single delayed switch retires the SVG timeline, sky and upload pan.
    // Pressing the page cancels the delay and starts a new one on release.
    $idle = $config['idleMotion'];
    if ($moving && $idle !== 'off') {
        $css .= '@media (forced-colors:none) and (prefers-reduced-motion:no-preference){'
            . '@keyframes cc-login-rest{to{--cc-sparks:none;'
            . ($upload ? '--cc-upload-move:none' : ($timeline ? '--cc-image:var(--cc-login-still)' : '')) . '}}'
            . $scope . ':not(:active){animation:cc-login-rest 0s ' . $idle . 's forwards}}';
    }
    return $css;
}

// Unraid serves this RAM stylesheet on the login page, versioned by filemtime.
// Keep the original bytes (including other plugins' rules) outside our own block.
const LOGIN_START = "\n/* crimson-core:login:start */\n";
const LOGIN_END = "\n/* crimson-core:login:end */\n";

function writeLoginStyle(string $path, string $css): void
{
    if (is_link($path)) throw new \RuntimeException('Unexpected case stylesheet symlink');
    if (!$css && !file_exists($path)) return;
    $old = @file_get_contents($path);
    if (!$old) throw new \RuntimeException('Missing case stylesheet');
    $base = $old;
    // A host editor can convert only part of the shared stylesheet to CRLF.
    // Match marker lines without normalizing any other plugin's bytes.
    $start = trim(LOGIN_START);
    $end = trim(LOGIN_END);
    if (str_contains($old, $start) || str_contains($old, $end)) {
        if (substr_count($old, $start) !== 1 || substr_count($old, $end) !== 1 ||
            !preg_match('~\r?\n' . preg_quote($start, '~') . '\r?\n~', $old, $first, PREG_OFFSET_CAPTURE) ||
            !preg_match('~\r?\n' . preg_quote($end, '~') . '\r?\n~', $old, $last, PREG_OFFSET_CAPTURE) ||
            $last[0][1] <= $first[0][1]) {
            throw new \RuntimeException('Damaged login style markers');
        }
        $base = substr($old, 0, $first[0][1]) . substr($old, $last[0][1] + strlen($last[0][0]));
    }
    $new = $base . ($css ? LOGIN_START . $css . LOGIN_END : '');
    if ($old === $new) return;
    $tmp = $path . '.cc-' . bin2hex(random_bytes(8));
    try {
        $version = max(time(), filemtime($path) + 1);
        if (file_put_contents($tmp, $new) !== strlen($new) || !chmod($tmp, fileperms($path) & 0777)
            || !touch($tmp, $version) || file_get_contents($path) !== $old || !rename($tmp, $path)) {
            throw new \RuntimeException('Could not refresh login style');
        }
    } finally {
        if (is_file($tmp)) @unlink($tmp);
    }
}

const LOGIN_JOB = "* * * * * /usr/bin/php /usr/local/emhttp/plugins/crimson-core/login-sync.php\n";

// Verify bundled content before reusing the active, RAM-resident stylesheet.
// Uploads are atomically replaced on flash, so compare their file identity
// instead of reading the entire image from the boot device every minute.
function loginRenderKey(array $config, \DateTimeImmutable $date, string $dir): string
{
    $day = $config['holidays'] ? loginHoliday($date, $config) : null;
    // Only the resolved mode affects output. A clock tick inside the same
    // interval should not rebuild the embedded scene.
    $parts = [$day, loginScheme($config, $date), array_intersect_key($config, LOGIN_DEFAULTS + array_flip(['reduce', 'palette', 'custom', 'paletteAccent', 'holidayMotion', 'colors','ambient','idleMotion','motionRate']))];
    if ($day) {
        $assets = ['login-holidays.json', "assets/login-holidays/$day.svg"];
    } elseif ($config['loginArt'] === 'upload') {
        $file = "$dir/login.image";
        if (is_link($dir) || is_link($file) || !is_file($file) || !is_readable($file) || !($info = @stat($file))) {
            throw new \RuntimeException('Missing custom login image');
        }
        $parts[] = array_intersect_key($info, array_flip(['ino','size','mtime','ctime']));
        $parts[] = array_intersect_key($config, array_flip(['zoom','imageX','imageY','mobileX','mobileY','imageTint','imageMove']));
        $assets = ['login-palettes.json', 'lib/Uploads.php'];
    } else {
        $assets = ['login-palettes.json', 'assets/login-' . $config['loginArt'] . '.svg'];
    }
    foreach (['login.css', ...$assets] as $file) {
        $path = dirname(__DIR__) . '/' . $file;
        $hash = is_file($path) && !is_link($path) ? @hash_file('sha256', $path) : false;
        if ($hash === false) throw new \RuntimeException('Missing login asset');
        $parts[] = $hash;
    }
    return hash('sha256', json_encode($parts, JSON_THROW_ON_ERROR));
}

// The runtime lives in RAM. Store no secrets, paths, user media or raw
// exceptions. A cache write failure can never block native sign-in.
function recordLoginStatus(array $status): void
{
    $path = dirname(__DIR__) . '/.login-status';
    if (is_link($path) || (file_exists($path) && !is_file($path))) return;
    $data = json_encode($status, JSON_THROW_ON_ERROR);
    if (@file_get_contents($path, false, null, 0, 1024) === $data) return;
    $temp = $path . '.' . bin2hex(random_bytes(8));
    $stream = @fopen($temp, 'xb');
    if (!$stream) return;
    $ok = @fwrite($stream, $data) === strlen($data);
    if (!@fclose($stream) || !$ok || !@rename($temp, $path)) @unlink($temp);
}

// Recognize only our single command. A second command beyond the read limit
// must never be hidden by trimming whitespace or truncating a foreign file.
function loginScheduleContents(string $dir): string|false|null
{
    $job = $dir . '/login.cron';
    if (is_link($dir) || is_link($job)) return false;
    if (!file_exists($job)) return null;
    if (!is_file($job)) return false;
    $raw = @file_get_contents($job, false, null, 0, 513);
    return $raw !== false && strlen($raw) <= 512 && trim($raw, " \t\r\n") === rtrim(LOGIN_JOB)
        ? $raw : false;
}

function loginSchedulePresent(string $dir): bool
{
    return is_string(loginScheduleContents($dir));
}

function loginSchedule(string $dir, bool $on, bool $refresh, bool $defer): void
{
    $job = $dir . '/login.cron';
    if (is_link($job) || is_link($dir)) throw new \RuntimeException('Unexpected schedule symlink');
    $existing = loginScheduleContents($dir);
    $changed = $existing !== ($on ? LOGIN_JOB : null);
    if (!$changed && !$refresh) return;
    if ($existing === false) {
        if (!$on) return;
        throw new \RuntimeException('Unrecognized login schedule');
    }
    if ($changed && $on) {
        // A CRLF job or missing final LF may not run. Publish the canonical
        // command atomically when repairing an existing schedule.
        $target = $existing === null ? $job : $job . '.' . bin2hex(random_bytes(8));
        $handle = @fopen($target, 'xb');
        if (!$handle) throw new \RuntimeException('Cannot create login schedule');
        $written = fwrite($handle, LOGIN_JOB);
        $closed = fclose($handle);
        if (!$closed || $written !== strlen(LOGIN_JOB) ||
            ($existing !== null && (loginScheduleContents($dir) !== $existing || !@rename($target, $job)))) {
            @unlink($target);
            throw new \RuntimeException('Cannot write login schedule');
        }
    } elseif ($changed && !unlink($job)) {
        throw new \RuntimeException('Cannot remove login schedule');
    }
    if (!$defer && $dir === '/boot/config/plugins/crimson-core' && is_executable('/usr/local/sbin/update_cron')) {
        exec('/usr/local/sbin/update_cron', $output, $status);
        if ($status !== 0) {
            if ($changed && $existing === null) @unlink($job);
            elseif ($changed) file_put_contents($job, $existing, LOCK_EX);
            throw new \RuntimeException('Cannot refresh Unraid schedules');
        }
    }
}

function syncLogin(string $dir, array $state, bool $remove = false, ?\DateTimeImmutable $date = null,
                   bool $refreshSchedule = false, bool $installer = false): void
{
    $plugins = dirname(__DIR__, 2);
    $path = $plugins . '/dynamix/styles/default-cases.css';
    // The installer holds descriptor 8 until the runtime swap/removal finishes.
    // Never open the same lock a second time inside that transaction.
    $file = $plugins . '/.crimson-core-login.lock';
    if (is_link($file)) throw new \RuntimeException('Unexpected login lock symlink');
    $lock = $installer ? fopen('php://fd/8', 'w') : fopen($file, 'c');
    if (!$lock || !flock($lock, LOCK_EX)) throw new \RuntimeException('Cannot lock login styling');
    $stage = 'settings';
    try {
        // A cron process or save may have been waiting while removal ran.
        clearstatcache(true);
        if (LOGIN_HELPER_INODE === false || @fileinode(__FILE__) !== LOGIN_HELPER_INODE) return;
        [$config, $invalid] = readConfig($dir);
        if (!$remove && ($invalid || !is_file($dir . '/settings.json'))) {
            // Fail closed but leave the previous retry job intact. A missing or
            // unreadable flash file is not a request to disable future checks.
            writeLoginStyle($path, '');
            recordLoginStatus(['state' => 'failed-settings']);
            return;
        }
        $enabled = !$remove && $config['enabled'] && $config['login'];
        if (!$enabled && !file_exists($dir . '/login.cron') && !is_file($path)) {
            if (!$remove) recordLoginStatus(['state' => 'native']);
            return;
        }
        $health = is_readable(__DIR__ . '/Health.php');
        if ($health) require_once __DIR__ . '/Health.php';
        $previous = $health ? loginStatus() : [];
        $refresh = $refreshSchedule || ($previous['state'] ?? '') === 'failed-schedule';
        // CLI preview intentionally ignores installed themes. Login workers
        // need the live registry even when only the WebGUI is themed.
        $allowed = !$remove && $config['enabled'] && bypass($state, [], $dir) === ''
            && !scanThemePlugins('/var/log/plugins', $plugins);
        $active = $enabled && $allowed;
        $next = ['state' => $active ? 'active' : ($enabled ? 'paused' : 'native')];
        $cached = false;
        $css = '';
        // Register retries before the first render, including when a selected
        // upload or the native template is temporarily unavailable. The post-
        // hook refreshes cron after Plugin Manager registers the .plg.
        $defer = $installer && !$remove && is_executable($plugins . '/dynamix.plugin.manager/post-hooks/crimson-core-login');
        if ($enabled) {
            $stage = 'schedule';
            loginSchedule($dir, true, $refresh, $defer);
        }
        if ($active) {
            $stage = 'layout';
            $template = @file_get_contents($plugins . '/dynamix/include/.login.php');
            if (!$template || !str_contains($template, '/webGui/styles/default-cases.css')
                || !str_contains($template, 'id="login"') || !str_contains($template, 'action="/login"')) {
                throw new \RuntimeException('Unsupported login layout');
            }
            $stage = 'render';
            $date ??= new \DateTimeImmutable();
            $effective = effectiveTheme($config, $dir, $date);
            $next['input'] = loginRenderKey($effective, $date, $dir);
            if (($previous['input'] ?? null) === $next['input']
                && !is_link($path) && is_file($path) && is_string($previous['output'] ?? null)
                && $previous['output'] === @hash_file('sha256', $path)) {
                $cached = true;
                $next['output'] = $previous['output'];
            } else {
                $css = loginCss($effective, $date, $dir);
            }
        }
        $stage = 'style';
        if (!$cached) {
            writeLoginStyle($path, $css);
            if ($active) $next['output'] = @hash_file('sha256', $path);
        }
        if (!$enabled) {
            // Keep retries until the native stylesheet is safely restored.
            $stage = 'schedule';
            loginSchedule($dir, false, $refresh, $defer);
        }
        if (!$remove) {
            if ($health && $allowed && !runtimeAssets($config, false, false)[2]) {
                // Only capture an applied appearance after all active components
                // succeeded. Skip unchanged snapshots and all writes on routine ticks.
                $revision = configRevision($config, false);
                $unchanged = ($previous['applied'] ?? null) === $revision && readSnapshot($dir, 'applied') === $config;
                if ($unchanged || rememberApplied($dir, $config)) {
                    $next['applied'] = $revision;
                }
            }
            recordLoginStatus($next);
        }
    } catch (\Throwable $failure) {
        // A stale design must never survive a failed refresh or calendar change.
        if (!$remove) recordLoginStatus(['state' => 'failed-' . $stage]);
        writeLoginStyle($path, '');
        throw $failure;
    } finally {
        fclose($lock);
    }
}

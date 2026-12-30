<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/LoginRecovery.php';
require_once __DIR__ . '/Theme.php';

// Installation swaps the entire runtime. A worker that was waiting on the
// login lock must not write CSS using helpers from the previous installation.
define(__NAMESPACE__ . '\\LOGIN_HELPER_INODE', @fileinode(__FILE__));

if (!loadModule('Calendar')) throw new \RuntimeException('Incomplete login calendar');

// The native template contains short PHP tags. Inspect its static markup
// without running it or requiring a browser/HTML extension on the server.
// The ancestor chain must match the CSS scope used by loginCss().
function loginLayoutSupported(string $template): bool
{
    if (!str_contains($template, '/webGui/styles/default-cases.css')) return false;
    $html = preg_replace(['~<\?.*?\?>~s', '~<!--.*?-->|<(script|style|svg)\b.*?</\1\s*>~is'], '', $template);
    if (!$html) return false;
    $body = stripos($html, '<body');
    if ($body !== false) $html = substr($html, $body);
    preg_match_all('~<(/?)([a-z][a-z0-9:-]*)\b([^>]*)>~i', $html, $tags, PREG_SET_ORDER);
    $stack = [];
    foreach ($tags as [, $closing, $tag, $attrs]) {
        $tag = strtolower($tag);
        if ($tag === 'body') {
            if ($closing) break;
            continue;
        }
        if ($closing) {
            if ((array_pop($stack)[0] ?? null) !== $tag) return false;
            continue;
        }
        if (in_array($tag, ['area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'], true)) continue;
        preg_match('~\sclass\s*=\s*(["\x27])(.*?)\1~is', $attrs, $classes);
        $tokens = preg_split('/\s+/', $classes[2] ?? '');
        $depth = count($stack);
        if ($depth === 3 && $stack[2][1] && $tag === 'form' && preg_match('~\saction\s*=\s*(["\x27])/login\1~', $attrs)) return true;
        $stack[] = [$tag, match ($depth) {
            0 => $tag === 'section' && preg_match('~\sid\s*=\s*(["\x27])login\1~', $attrs),
            1 => $stack[0][1] && in_array('content', $tokens, true),
            2 => $stack[1][1] && in_array('form', $tokens, true),
            default => false,
        }];
    }
    return false;
}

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
        if (!loadModule('Uploads')) throw new \RuntimeException('Incomplete upload helper');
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

function syncLogin(string $dir, array $state, bool $remove = false, ?\DateTimeImmutable $date = null,
                   bool $refreshSchedule = false, bool $installer = false): void
{
    $plugins = dirname(__DIR__, 2);
    $path = $plugins . '/dynamix/styles/default-cases.css';
    $lock = loginLock($installer);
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
        $previous = loginStatus();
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
            if (!$template || !loginLayoutSupported($template)) {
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
            if ($allowed && loadHealth() && !runtimeAssets($config, false, false)[2]) {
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

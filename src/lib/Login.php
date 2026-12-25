<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/Theme.php';

// Installation swaps the entire runtime. A worker that was waiting on the
// login lock must not write CSS using helpers from the previous installation.
define(__NAMESPACE__ . '\\LOGIN_HELPER_INODE', @fileinode(__FILE__));

// Match scripts/holidays.js in the server's local calendar, including the June overlap.
function loginHoliday(\DateTimeImmutable $date): ?string
{
    [$year, $month, $day, $weekday] = array_map('intval', explode('-', $date->format('Y-n-j-w')));
    $week = intdiv($day - 1, 7) + 1;
    if ($weekday === 1) {
        if ($month === 5 && $day >= 25) return 'memorial';
        $monday = [13 => 'king', 23 => 'presidents', 91 => 'labor', 102 => 'october'][$month * 10 + $week] ?? null;
        if ($monday) return $monday;
    }
    if ($month === 11 && $weekday === 4 && $week === 4) return 'thanksgiving';
    if ($weekday === 0) {
        if ($month === 5 && $week === 2) return 'mothers';
        if ($month === 6 && $week === 3) return $day === 19 ? 'joint' : 'fathers';
        if ($month === 3 || $month === 4) {
            $a = $year % 19;
            $b = intdiv($year, 100);
            $c = $year % 100;
            $g = intdiv($b - intdiv($b + 8, 25) + 1, 3);
            $h = (19*$a + $b - intdiv($b, 4) - $g + 15) % 30;
            $l = (32 + 2*($b % 4) + 2*intdiv($c, 4) - $h - $c % 4) % 7;
            $easter = $h + $l - 7*intdiv($a + 11*$h + 22*$l, 451) + 114;
            if ($month === intdiv($easter, 31) && $day === $easter % 31 + 1) return 'easter';
        }
    }
    return [
        101 => 'newyear', 214 => 'valentine', 317 => 'patrick', 619 => 'juneteenth',
        704 => 'fourth', 1031 => 'halloween', 1111 => 'veterans', 1224 => 'eve',
        1225 => 'christmas', 1231 => 'countdown',
    ][$month * 100 + $day] ?? null;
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
function loginAccent(string $seed): string
{
    $luminance = static function (string $color): float {
        $value = 0;
        foreach ([1 => .2126, 3 => .7152, 5 => .0722] as $i => $weight) {
            $c = hexdec(substr($color, $i, 2)) / 255;
            $value += $weight * ($c <= .04045 ? $c / 12.92 : (($c + .055) / 1.055) ** 2.4);
        }
        return $value;
    };
    $target = ($luminance(loginMix('#030407', $seed, .035)) + .05) * 4.55 - .05;
    for ($i = 0; $i < 100; ++$i) {
        $color = loginMix($seed, '#ffffff', $i / 100);
        if ($luminance($color) >= $target) return $color;
    }
    return '#ffffff';
}

function loginFile(string $file): string
{
    $value = @file_get_contents(dirname(__DIR__) . '/' . $file);
    if (!$value) throw new \RuntimeException("Missing login asset $file");
    return $value;
}

function loginCss(array $config, \DateTimeImmutable $date): string
{
    $config = validate($config);
    if (!$config || !$config['enabled'] || !$config['login']) return '';
    $day = $config['holidays'] ? loginHoliday($date) : null;
    if ($day) {
        $data = json_decode(loginFile('login-holidays.json'), true, 8, JSON_THROW_ON_ERROR);
        $accent = $data[$day]['colors']['accent'];
        $svg = loginFile("assets/login-holidays/$day.svg");
    } else {
        $data = json_decode(loginFile('login-palettes.json'), true, 8, JSON_THROW_ON_ERROR);
        $accent = $config['palette'] === 'custom' ? loginAccent($config['custom']) : $data[$config['palette']]['accent'];
        $svg = strtr(loginFile('assets/login-' . $config['loginArt'] . '.svg'), [
            '#ff4050' => $accent, '#ffadb0' => loginMix($accent, '#ffffff', .54),
            '#85182e' => loginMix('#100823', $accent, .5), '#290c20' => loginMix('#090618', $accent, .14),
        ]);
    }
    if (!preg_match('/^#[a-f0-9]{6}$/iD', $accent)) throw new \RuntimeException('Invalid accent');
    $side = $config['loginLayout'];
    $style = $config['loginStyle'];
    if ($side === 'right') $svg = str_replace('<svg ', '<svg class="mirrored" ', $svg);
    $moving = $config['loginMotion'] && !$config['reduce'];
    // SVG timelines animate independently of CSS. Strip their self-closing
    // elements as well as disabling keyframes, in sync with login-preview.js.
    $still = preg_replace('~<animate(?:Transform)?\b[^>]*/>~', '', $svg);
    $still = str_replace('</svg>', '<style>*{animation:none!important}</style></svg>', $still);
    // Every selector is constrained to the native login form, including on shared case styles.
    $scope = 'body:has(>section#login > .content > .form > form[action="/login"])';
    $css = strtr(loginFile('login.css'), [
        '.cc-screen' => $scope,
        '/*login-vars*/' => "--cc-accent:$accent;--cc-dim:{$config['loginDim']}%;"
            . ($moving ? '--cc-sparks:"";' : '')
            . '--cc-align:' . ['left'=>'flex-start', 'right'=>'flex-end', 'center'=>'center'][$side] . ';'
            . '--cc-flip:' . ($side === 'right' ? '-1' : '1') . ';'
            . '--cc-radius:' . ($style === 'terminal' ? '0px' : '18px') . ';'
            . '--cc-opacity:' . ($style === 'glass' ? '86%' : '100%') . ';'
            . '--cc-font:' . ($style === 'terminal' ? 'ui-monospace,monospace' : 'clear-sans,system-ui,sans-serif') . ';'
            . '--cc-image:url("data:image/svg+xml;base64,' . base64_encode($moving ? $svg : $still) . '");',
    ]);
    // Embedded SVG images do not consistently inherit the page's motion preference.
    if ($moving) {
        $css .= '@media (prefers-reduced-motion:reduce){' . $scope
            . '{--cc-image:url("data:image/svg+xml;base64,' . base64_encode($still) . '")}}';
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
    if (str_contains($old, LOGIN_START) || str_contains($old, LOGIN_END)) {
        $begin = strpos($old, LOGIN_START);
        $end = strpos($old, LOGIN_END);
        if ($begin === false || $end === false || $end <= $begin ||
            substr_count($old, LOGIN_START) !== 1 || substr_count($old, LOGIN_END) !== 1) {
            throw new \RuntimeException('Damaged login style markers');
        }
        $base = substr($old, 0, $begin) . substr($old, $end + strlen(LOGIN_END));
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

function loginSchedule(string $dir, bool $on, bool $refresh, bool $defer): void
{
    $job = $dir . '/login.cron';
    if (is_link($job) || is_link($dir)) throw new \RuntimeException('Unexpected schedule symlink');
    $existing = is_file($job) ? file_get_contents($job) : null;
    $changed = $existing !== ($on ? LOGIN_JOB : null);
    if (!$changed && (!$refresh || !$on)) return;
    if ($existing !== null && $existing !== LOGIN_JOB) {
        if (!$on) return;
        throw new \RuntimeException('Unrecognized login schedule');
    }
    if ($changed && $on) {
        $handle = @fopen($job, 'xb');
        if (!$handle) throw new \RuntimeException('Cannot create login schedule');
        $written = fwrite($handle, LOGIN_JOB);
        $closed = fclose($handle);
        if (!$closed || $written !== strlen(LOGIN_JOB)) {
            @unlink($job);
            throw new \RuntimeException('Cannot write login schedule');
        }
    } elseif ($changed && !unlink($job)) {
        throw new \RuntimeException('Cannot remove login schedule');
    }
    if (!$defer && $dir === '/boot/config/plugins/crimson-core' && is_executable('/usr/local/sbin/update_cron')) {
        exec('/usr/local/sbin/update_cron', $output, $status);
        if ($status !== 0) {
            if ($changed && $on) @unlink($job);
            elseif ($changed) file_put_contents($job, LOGIN_JOB, LOCK_EX);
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
    try {
        // A cron process or save may have been waiting while removal ran.
        clearstatcache(true);
        if (LOGIN_HELPER_INODE === false || @fileinode(__FILE__) !== LOGIN_HELPER_INODE) return;
        [$config, $invalid] = readConfig($dir);
        if (!$remove && ($invalid || !is_file($dir . '/settings.json'))) {
            // Fail closed but leave the previous retry job intact. A missing or
            // unreadable flash file is not a request to disable future checks.
            writeLoginStyle($path, '');
            return;
        }
        $enabled = !$remove && $config['enabled'] && $config['login'];
        if (!$enabled && !file_exists($dir . '/login.cron') && !is_file($path)) return;
        $active = $enabled && bypass($state, [], $dir) === '' && !scanThemePlugins('/var/log/plugins', $plugins);
        if ($active) {
            $template = @file_get_contents($plugins . '/dynamix/include/.login.php');
            if (!$template || !str_contains($template, '/webGui/styles/default-cases.css')
                || !str_contains($template, 'id="login"') || !str_contains($template, 'action="/login"')) {
                throw new \RuntimeException('Unsupported login layout');
            }
        }
        $css = $active ? loginCss($config, $date ?? new \DateTimeImmutable()) : '';
        writeLoginStyle($path, $css);
        // The Plugin Manager hook refreshes cron after registering the .plg.
        // Calling update_cron earlier can drop our job from the active table.
        $defer = $installer && !$remove && is_executable($plugins . '/dynamix.plugin.manager/post-hooks/crimson-core-login');
        loginSchedule($dir, $enabled, $refreshSchedule, $defer);
    } catch (\Throwable $failure) {
        // A stale design must never survive a failed refresh or calendar change.
        writeLoginStyle($path, '');
        throw $failure;
    } finally {
        fclose($lock);
    }
}

<?php
declare(strict_types=1);

namespace CrimsonCore;

header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

function reply(int $code, string $message, array $details = [], bool $loginWarning = false, ?string $imageRevision = null): never
{
    http_response_code($code);
    echo json_encode(['ok'=>$code === 200, 'message'=>$message, 'loginWarning'=>$loginWarning,
        'imageRevision'=>$imageRevision] + $details, JSON_UNESCAPED_SLASHES);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    reply(405, 'Use POST.');
}
if (session_status() !== PHP_SESSION_ACTIVE) session_start(['read_and_close'=>true]);
if (empty($_SESSION['unraid_user'])) reply(403, 'Sign in to Unraid again.');
if (session_status() === PHP_SESSION_ACTIVE) session_write_close();
$state = @parse_ini_file('/var/local/emhttp/var.ini', false, INI_SCANNER_RAW) ?: [];
$token = $state['csrf_token'] ?? '';
// Unraid consumes csrf_token in local_prepend.php. Check a separate copy.
$posted = $_POST['crimson_core_login_csrf'] ?? null;
if (!is_string($token) || $token === '' || !is_string($posted) || !hash_equals($token, $posted)) {
    reply(403, 'Your session changed. Reload the login editor.');
}
$action = $_POST['action'] ?? null;
if (!in_array($action, ['save','preview','upload','repair','restore'], true)) reply(400, 'Unknown action.');
try {
    require_once __DIR__ . '/lib/Recovery.php';
    if ($action === 'restore') {
        $warning = false;
        if (loadModule('Theme')) {
            if (!restoreNative()) reply(500, 'Could not disable login styling. Check the boot device.');
            if (!loadModule('LoginRecovery')) throw new \RuntimeException();
            // A newer save may already have re-enabled the design. Let the
            // worker re-read it under the login lock before touching the job.
            if (loadModule('Login')) {
                refreshLogin(DIRECTORY, $state);
                if ((loginStatus()['state'] ?? '') !== 'native') {
                    reply(409, 'The login settings changed during recovery. Reload and check their status.');
                }
            } else {
                // Renderer damage must never prevent native recovery.
                recoverLogin(DIRECTORY, false, remove: true);
                recordLoginStatus(['state'=>'native']);
            }
        } elseif (!emergencyRestore(DIRECTORY, $warning) || $warning) {
            throw new \RuntimeException();
        }
        if (($_POST['recovery'] ?? '') === '1') {
            header('Location: /plugins/crimson-core-login/panel.php', true, 303);
            exit;
        }
        reply(200, 'Native login restored.');
    }
    if (!loadModule('Theme') || !loadModule('Companion') || !loadModule('LoginRecovery')) {
        reply(503, 'Reinstall Crimson Core Login to repair missing files.');
    }
    if ($action === 'upload') {
        if (($_POST['slot'] ?? '') !== 'login' || !loadModule('Uploads')) reply(422, 'Choose a login image.');
        handleUpload();
    }
    [$saved, $invalid] = readConfig();
    if ($invalid) reply(409, 'Invalid preferences. Restore native login first.');
    if ($action === 'repair') {
        refreshLogin(DIRECTORY, $state, repair: true);
        reply(200, 'Login styling refreshed.', ['state'=>loginStatus()['state'], 'job'=>loginSchedulePresent(DIRECTORY)]);
    }
    $cfg = loginDraft($saved, $_POST['settings'] ?? null);
    if (!$cfg || !settingsFit($cfg)) reply(422, 'Invalid login preferences. Review the controls and try again.');
    if ($action === 'preview') {
        if (!loadModule('Login')) throw new \RuntimeException();
        $date = new \DateTimeImmutable();
        $sample = $_POST['sample'] ?? '';
        if ($sample !== '' && $sample !== 'base') {
            $day = is_string($sample) ? \DateTimeImmutable::createFromFormat('!Y-m-d', $sample) : false;
            if (!$day || $day->format('Y-m-d') !== $sample) reply(422, 'Choose a valid preview date.');
            $date = $day->setTime((int)$date->format('H'), (int)$date->format('i'));
        }
        $effective = companionTheme(['enabled'=>true, 'login'=>true] + $cfg, DIRECTORY, $date);
        if ($sample === 'base') {
            $effective = array_intersect_key($cfg, LOGIN_DEFAULTS + array_flip(LOGIN_IMAGE)) + $effective;
            $effective['login'] = true;
            $effective['holidays'] = false;
        }
        $holiday = $effective['holidays'] ? loginHoliday($date, $effective) : null;
        if (!$holiday && $effective['loginArt'] === 'upload' && !readImage('login', DIRECTORY)) {
            reply(422, 'Upload a login image to preview this selection.');
        }
        $name = $holiday ? json_decode(loginFile('login-holidays.json'), true, 8, JSON_THROW_ON_ERROR)[$holiday]['name']
            : CHOICES['loginArt'][$effective['loginArt']];
        $css = loginCss($effective, $date);
        // Use the actual renderer with an inert, non-interactive sample. No
        // credential inputs, HTML from Unraid or remote resources are needed.
        $scope = 'body:has(>section#login > .content > .form > form[action="/login"])';
        if (!str_contains($css, $scope)) throw new \RuntimeException();
        reply(200, $name, ['css'=>str_replace($scope, '.cc-screen', $css), 'holiday'=>(bool)$holiday]);
    }
    if ($cfg['enabled'] && ($reason = companionConflict($state))) reply(409, $reason);
    $revision = $_POST['revision'] ?? null;
    if (!is_string($revision) || !hash_equals(configRevision($saved, false), $revision)) throw new StaleConfig();
    if (!storeConfig($cfg, revision: $revision, images: ['login'=>$_POST['imageRevision'] ?? ''])) {
        reply(500, 'Could not save login settings. Check the boot device.');
    }
    try {
        refreshLogin(DIRECTORY, $state);
    } catch (\Throwable) {
        reply(200, 'Saved, but sign-in styling could not be refreshed. Check Login status before signing out.', loginWarning: true);
    }
    reply(200, 'Login settings saved.');
} catch (StaleConfig|StaleImage) {
    reply(409, 'Settings or the image changed in another tab. Reload before saving.');
} catch (MissingUpload) {
    reply(422, 'Upload a login image or select a built-in scene first.');
} catch (\Throwable) {
    reply(503, $action === 'restore' ? 'Could not restore native login. Remove or reinstall Crimson Core Login from Plugins.'
        : 'Login styling is unavailable. Check the installation and native layout.');
}

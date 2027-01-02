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
if (!in_array($action, ['save','upload','sync','repair','restore'], true)) reply(400, 'Unknown action.');
try {
    require_once __DIR__ . '/lib/Recovery.php';
    if ($action === 'restore') {
        $warning = false;
        if (loadModule('Theme')) {
            if (!restoreNative()) reply(500, 'Could not disable login styling. Check the boot device.');
            if (!loadModule('LoginRecovery')) throw new \RuntimeException();
            // A newer save may already have re-enabled the design. Let the
            // worker re-read it under the login lock before touching the job.
            if (loadModule('Login') && loadModule('Companion') && companionCoreInstalled()) {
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
    if (!companionCoreInstalled()) {
        reply(409, 'Install or update Crimson Core before using its Login screen tab.');
    }
    if (($action === 'save' || $action === 'upload') && !is_file(DIRECTORY . '/settings.json')) {
        reply(409, 'Login preferences are unavailable. Check the boot device before editing.');
    }
    if ($action === 'upload') {
        if (($_POST['slot'] ?? '') !== 'login' || !loadModule('Uploads')) reply(422, 'Choose a login image.');
        handleUpload();
    }
    if ($action === 'sync' || $action === 'repair') {
        // A Core save needs the new calendar and palette immediately, but
        // only an explicit repair should force Unraid to reload its cron jobs.
        refreshLogin(DIRECTORY, $state, repair: $action === 'repair');
        $status = loginStatus()['state'] ?? '';
        if (!in_array($status, ['active', 'native', 'paused'], true)) throw new \RuntimeException();
        reply(200, 'Login styling refreshed.', ['state'=>$status, 'job'=>loginSchedulePresent(DIRECTORY)]);
    }
    [$saved, $invalid] = readConfig();
    if ($invalid) reply(409, 'Invalid preferences. Restore native login first.');
    $cfg = loginDraft($saved, $_POST['settings'] ?? null);
    if (!$cfg || !settingsFit($cfg)) reply(422, 'Invalid login preferences. Review the controls and try again.');
    if ($cfg['enabled'] && ($reason = companionConflict($state))) reply(409, $reason);
    $revision = $_POST['revision'] ?? null;
    if (!is_string($revision) || !hash_equals(configRevision($saved, false), $revision)) throw new StaleConfig();
    if (!storeConfig($cfg, revision: $revision, images: ['login'=>$_POST['imageRevision'] ?? ''])) {
        reply(500, 'Could not save login settings. Check the boot device.');
    }
    $savedDetails = ['revision'=>configRevision($cfg, false)];
    try {
        refreshLogin(DIRECTORY, $state);
    } catch (\Throwable) {
        reply(200, 'Saved, but sign-in styling could not be refreshed. Check Login status before signing out.', $savedDetails, loginWarning: true);
    }
    reply(200, 'Login settings saved.', $savedDetails);
} catch (StaleConfig|StaleImage) {
    reply(409, 'Settings or the image changed in another tab. Reload before saving.');
} catch (MissingUpload) {
    reply(422, 'Upload a login image or select a built-in scene first.');
} catch (\Throwable) {
    reply(503, $action === 'restore' ? 'Could not restore native login. Remove or reinstall Crimson Core Login from Plugins.'
        : 'Login styling is unavailable. Check the installation and native layout.');
}

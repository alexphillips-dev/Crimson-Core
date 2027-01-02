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
// Older Core builds embedded this URL. Redirecting an iframe into Settings
// could load a second editor recursively during a companion-first upgrade.
if (in_array($_SERVER['HTTP_SEC_FETCH_DEST'] ?? '', ['iframe', 'frame'], true)) {
    exit('Update Crimson Core and reload Settings to use the integrated Login screen tab.');
}
$state = @parse_ini_file('/var/local/emhttp/var.ini', false, INI_SCANNER_RAW) ?: [];
$token = $state['csrf_token'] ?? '';

function restoreForm(string $token): void
{
    $token = htmlspecialchars($token, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    echo '<form method="post" action="/plugins/crimson-core-login/save.php">',
        '<input type="hidden" name="csrf_token" value="', $token, '">',
        '<input type="hidden" name="crimson_core_login_csrf" value="', $token, '">',
        '<input type="hidden" name="recovery" value="1">',
        '<button name="action" value="restore">Restore native login</button></form>';
}

// Old bookmarks continue to work without creating another Settings page.
// Native recovery remains available if either installation is damaged.
try {
    require_once __DIR__ . '/lib/Recovery.php';
    if (loadModule('Companion') && companionCoreInstalled()) {
        if (($_GET['recovery'] ?? '') !== '1') {
            header('Location: /Settings/CrimsonCore?section=login', true, 303);
            exit;
        }
        echo '<p><a href="/Settings/CrimsonCore?section=login">Open Crimson Core login settings</a></p>';
    } else {
        echo '<p>Crimson Core Login is inactive. Install or update Crimson Core to use the Login screen tab.</p>';
    }
} catch (\Throwable) {
    http_response_code(503);
    echo '<p role="alert">Login settings are unavailable. Reinstall Crimson Core Login from Plugins.</p>';
}
if (is_string($token) && $token !== '' && ($_GET['recovery'] ?? '') === '1') restoreForm($token);

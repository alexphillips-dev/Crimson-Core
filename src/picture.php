<?php
declare(strict_types=1);

namespace CrimsonCore;
require_once __DIR__.'/lib/Theme.php';
if (session_status() !== PHP_SESSION_ACTIVE) session_start(['read_and_close'=>true]);
header('Cache-Control: private, no-cache');
header('X-Content-Type-Options: nosniff');
header("Content-Security-Policy: default-src 'none'; sandbox");
$slot = $_GET['slot'] ?? null;
$image = !empty($_SESSION['unraid_user']) && is_string($slot) && function_exists(__NAMESPACE__ . '\\readImage')
    ? readImage($slot,DIRECTORY) : null;
if (!$image) {
    http_response_code(404);
    exit;
}
header('Content-Type: '.$image[0]);
echo $image[1];

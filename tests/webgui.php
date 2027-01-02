<?php
// This router only runs inside the disposable loopback PHP fixture created in browser.py.
declare(strict_types=1);
if (PHP_SAPI !== 'cli-server' || !is_file(__DIR__ . '/.test-fixture')) {
    http_response_code(404);
    exit;
}

$docroot = __DIR__;
$plugin = __DIR__ . '/plugins/crimson-core';
$var = parse_ini_file(__DIR__ . '/var.ini');
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
if (is_file(__DIR__ . '/banner-colors.json')) $bannerColors = json_decode(file_get_contents(__DIR__ . '/banner-colors.json'), true);
if (is_file(__DIR__.'/temperature-drives.json')) {
    $disks = json_decode(file_get_contents(__DIR__.'/temperature-drives.json'), true);
}
$display = ($bannerColors ?? []) + ['resize' => ($_GET['resize'] ?? '') === '1' ? '1' : '0'];
if (is_file(__DIR__ . '/cache-assets') && str_starts_with($path, '/plugins/crimson-core/')) {
    $types = ['js'=>'application/javascript','css'=>'text/css','svg'=>'image/svg+xml','woff'=>'font/woff','woff2'=>'font/woff2'];
    $asset = realpath(__DIR__ . $path);
    $type = $types[pathinfo($path, PATHINFO_EXTENSION)] ?? null;
    if ($type && $asset && str_starts_with($asset, $plugin . '/') && is_file($asset)) {
        header('Content-Type: ' . $type);
        header('Cache-Control: public, max-age=3600');
        readfile($asset);
        exit;
    }
}
session_name('crimsoncorefixture');
if (in_array($path, ['/plugins/crimson-core/save.php', '/plugins/crimson-core-login/save.php'], true)) {
    // Model the WebGUI auto-prepend hook including its consumption of csrf_token.
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        if (($_POST['csrf_token'] ?? null) !== $var['csrf_token']) {
            http_response_code(403);
            exit;
        }
        unset($_POST['csrf_token']);
    }
    require __DIR__ . $path;
    exit;
}
$menuPage = in_array($path, ['/Settings', '/Tools', '/Favorites'], true);
$containerPage = in_array($path, ['/Docker/AddContainer', '/Apps/AddContainer'], true);
$workloadPage = in_array($path, ['/Docker','/VMs','/Users','/Settings/AutoUpdateApps','/Settings/AutoUpdate','/Settings/dockerUpdateApps',
    '/Main','/Tools/SystemProfiler','/Tools/Diagnostics','/Tools/Syslog','/Tools/Vars','/Tools/Processes','/Settings/AppdataCleanupPlus','/Settings/Scheduler','/Compose','/Settings/Tailscale'], true);
if (!$workloadPage && !$menuPage && !$containerPage && !in_array($path, ['/Settings/CrimsonCore', '/Dashboard', '/Plugins', '/Apps', '/Apps/'], true)) {
    return false;
}
session_start();
$_SESSION['unraid_user'] = 'fixture';
$_SESSION['locale'] = is_file(__DIR__ . '/locale') ? trim(file_get_contents(__DIR__ . '/locale')) : '';
$_SESSION['unraid_login'] = time();
session_write_close();

function fixture_page(string $name): array
{
    global $plugin;
    [$header, $text] = explode("\n---\n", file_get_contents("$plugin/$name.page"), 2);
    return parse_ini_string($header) + ['name' => $name, 'text' => $text];
}
// Mirror dynamix/template.php's selected page during the Buttons hook.
$myPage = ['name' => basename($path)];
$pages = $path === '/Docker' && is_file(__DIR__ . '/compose-tab')
    ? ['2compose.manager' => ['name' => 'compose.manager']] : [];
$button = fixture_page('CrimsonCoreHook');
$page = fixture_page('CrimsonCore');
if (explode(':', $button['Menu'])[0] !== 'Buttons' || $button['Link'] !== 'crimson-core-head' ||
    $button['Title'] !== 'Crimson Core' || $page['Title'] !== 'Crimson Core (Theme)' ||
    $page['Icon'] !== 'crimson-core.png' || !is_file($plugin . '/' . $page['Icon']) ||
    $page['Menu'] !== 'Utilities' || $page['Markdown'] !== 'false') {
    throw new LogicException('Unexpected Unraid page metadata');
}
$base = $_GET['base'] ?? 'black';
if (!in_array($base, ['black', 'white', 'gray', 'azure'], true)) {
    $base = 'black';
}
$nav = in_array($base, ['black', 'white']) ? 'nav-top' : 'sidebar';
?>
<!doctype html>
<html lang="en" class="Theme--<?= $base ?> Theme--<?= $nav ?>"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Settings fixture</title>
<style>html{font-size:62.5%}body{font:14px system-ui;margin:0}#header{height:98px}#menu{display:flex;gap:16px}#displaybox{padding:12px} .nav-item a{display:block;padding:10px}</style>
<?php $banner = is_file(__DIR__ . '/banner.png'); ?>
<?php if ($banner): ?>
<style>
:root { --customer-header-background-image: url(/banner.png?v=42) }
<?php if (!is_file(__DIR__ . '/default-base.css')): ?>
#header.image { background-image:var(--customer-header-background-image); background-size:100% 100%; background-repeat:no-repeat }
<?php endif; ?>
</style>
<?php endif; ?>
<?php if ($menuPage && !file_exists(__DIR__ . '/default-base.css')): ?>
<style>
.Panels { display:grid; grid-template-columns:repeat(auto-fill,120px); gap:10px }
.Panel { text-align:center }
.Panel a { display:grid; padding:10px; gap:10px; align-items:start; justify-content:center }
.PanelIcon { font-size:32px; line-height:1 }
.PanelImg { height:33px; vertical-align:middle }
i.favo { display:none; position:absolute; margin-left:12px }
</style>
<?php endif; ?>
<?php foreach (['default-color-palette','default-base','default-dynamix',$base] as $sheet):
    if (file_exists(__DIR__ . "/$sheet.css")): ?>
<link rel="stylesheet" href="/<?= $sheet ?>.css">
<?php endif; endforeach; ?>
<script>var csrf_token = <?= json_encode($var['csrf_token']) ?>;</script>
<?php
// Both values come exclusively from local, trusted src/*.page files.
eval('?>' . $button['text']);
unset($button);
?>
</head>
<body>
<div id="header"<?= $banner ? ' class="image unraid-consolidated-header"' : '' ?>></div>
<div id="menu">
  <div class="nav-tile"><div class="nav-item"><a href="/Dashboard">Dashboard</a></div>
  <div class="nav-item active"><a href="/Settings/CrimsonCore">Settings</a></div></div>
</div>
<div id="displaybox">
<div class="content">
<?php if ($path === '/Settings/CrimsonCore'): ?>
<div class="title"><?= htmlspecialchars($page['Title']) ?></div>
<?php eval('?>' . $page['text']); ?>
<?php elseif ($containerPage): ?>
<?php require __DIR__ . '/container.html'; ?>
<?php elseif ($workloadPage): ?>
<?php // Read the current fixture on every visit, even when PHP opcode caching is enabled.
if (is_file(__DIR__ . '/workload.html')) readfile(__DIR__ . '/workload.html'); ?>
<?php elseif ($menuPage): ?>
<div class="Panels">
  <?php foreach (['NFS', 'Automatic Application Updates', $page['Title'], 'Disk Settings', 'VPN Manager'] as $label): ?>
    <div class="Panel">
      <a href="/Settings/CrimsonCore">
        <span>
          <?php if ($label === $page['Title']): ?>
            <img class="PanelImg" src="/plugins/crimson-core/crimson-core.png" alt="">
          <?php else: ?>
            <i class="PanelIcon">◇</i>
          <?php endif; ?>
          <i class="favo">♥</i>
        </span>
        <div class="PanelText"><?= htmlspecialchars($label) ?></div>
      </a>
    </div>
  <?php endforeach; ?>
</div>
<?php else: ?>
  <div id="fv-settings-root"></div>
  <table class="dashboard"><tbody>
    <tr><td><h3 class="tile-header-main">System</h3></td></tr>
    <tr><td><span class="green-text">Online</span> <span class="orange-text">Check</span>
    <span class="red-text">Error</span></td></tr>
  </tbody></table>
  <div class="usage-disk sys"><span style="width:45%"></span><span></span></div>
<?php endif; ?>
</div></div>
</body></html>

<?php
declare(strict_types=1);

namespace CrimsonCore;

// New controls are migrated as one schema so a partially written document still fails closed.
const NEW_INTEGRATIONS = [
    'linkab' => true, 'linkmover' => true, 'linkpreclear' => true, 'linksmb' => true,
    'linkrecycle' => true, 'linkvmbackup' => true, 'linkeasy' => true, 'linkdiskactivity' => true,
    'linkmoverdash' => true, 'linkintegrity' => true, 'linksv' => true, 'linkusb' => true,
    'linkipmi' => true, 'linkfan' => true, 'linknut' => true, 'linkdockerstats' => true,
    'linknetstats' => true, 'linkplex' => true, 'linkkuma' => true, 'linkclients' => true,
    'linkports' => true, 'linknetworks' => true, 'linkfvpro' => true, 'linkfolders' => true,
    'linktips' => true, 'linkcache' => true, 'linkparity' => true, 'linkviewer' => true,
];

// Only resolve plugin directories for a matching page. Never parse installer
// files or enumerate the entire plugin inventory on a Dashboard/list request.
const COMPANION_LOCATIONS = [
    'linkca' => ['community.applications' => '/Apps'],
    'linkmodern' => ['modern.appstore' => '/Settings/ModernAppStore'],
    'linkupdates' => ['ca.update.applications' => '/Settings/AutoUpdateApps'],
    'linkfcp' => ['fix.common.problems' => '/Settings/FixProblems'],
    'linkfv' => ['folderview.plus' => '/Settings/FolderViewPlus', 'folder.view3' => '/Settings/FolderView3', 'folder.view2' => '/Settings/FolderView2', 'folder.view' => '/Settings/FolderView'],
    'linkfvpro' => ['folderview.pro' => '/Settings/FolderViewPro'],
    'linkfolders' => ['unraid-docker-folders-modern' => '/Settings/DockerFolders'],
    'linkcompose' => ['compose.manager' => '/Settings/compose.manager.settings'],
    'linknetworks' => ['docker.networks' => '/Settings/docker.networks.settings'],
    'linkdockerstats' => ['docker-stats' => '/Settings/DockerStatsSettings'],
    'linkud' => ['unassigned.devices' => '/Main/UnassignedDevices'],
    'linkpreclear' => ['unassigned.devices.preclear' => '/Tools/Preclear'],
    'linkzfs' => ['zfs.master' => '/Settings/ZFSMasterSettings'],
    'linkdisklocation' => ['disklocation' => '/Tools/disklocation'],
    'linkdiskactivity' => ['disk.activity' => '/Main'],
    'linkdvm' => ['dvm' => '/Settings/DVMsettings'],
    'linkmover' => ['ca.mover.tuning' => '/Settings/Scheduler'],
    'linkmoverdash' => ['mover.dashboard' => '/Mover'],
    'linkrecycle' => ['recycle.bin' => '/Settings/RecycleBin'],
    'linkintegrity' => ['dynamix.file.integrity' => '/Settings/FileIntegrity'],
    'linkviewer' => ['filesviewer' => '/Settings/FilesViewerSettings'],
    'linkcache' => ['dynamix.cache.dirs' => '/Settings/FolderCachingSettings'],
    'linkab' => ['appdata.backup' => '/Settings/AB.Main', 'appdata.backup.beta' => '/Settings/AB.Beta.Main'],
    'linkacp' => ['appdata.cleanup.plus' => '/Settings/AppdataCleanupPlus'],
    'linkvmbackup' => ['vmbackup' => '/Settings/Vmbackup'],
    'linkeasy' => ['easybackup' => '/Settings/easybackup'],
    'linkpct' => ['parity.check.tuning.plus' => '/Settings/Scheduler'],
    'linkparity' => ['parity.check.tuning' => '/Settings/Scheduler'],
    'linktemps' => ['dynamix.system.temp' => '/Settings/TempSettings'],
    'linkinfo' => ['dynamix.system.info' => '/Tools/SystemProfiler'],
    'linkgpu' => ['gpustat' => '/Settings/GPUStatSettings'],
    'linknvidia' => ['nvidia-driver' => '/Settings/nvidia-driver'],
    'linkusb' => ['usb_manager' => '/USBManagerSettings'],
    'linkipmi' => ['ipmi' => '/Settings/IPMI'],
    'linkfan' => ['fanctrlplus2' => '/Settings/fanctrlplus2', 'fanctrlplus' => '/Settings/fanctrlplus'],
    'linknut' => ['nut3' => '/Settings/NUTsettings'],
    'linkts' => ['tailscale' => '/Settings/Tailscale'],
    'linksmb' => ['custom.smb.shares' => '/SMBShares'],
    'linkclients' => ['unraid-connections' => '/Tools/ConnectedClients'],
    'linkports' => ['ports' => '/Settings/Ports'],
    'linknetstats' => ['networkstats' => '/Settings/NetworkStats'],
    'linkig' => ['impactguard' => '/ImpactGuard'],
    'linksv' => ['streamviewer' => '/Settings/StreamViewerSettings'],
    'linkplex' => ['plexstreams' => '/Settings/PlexStreams'],
    'linkkuma' => ['uptime-kuma' => '/Settings/UptimeKumaSettings'],
    'linkstreams' => ['dynamix.active.streams' => '/Tools/ActiveStreams'],
    'linkscripts' => ['user.scripts.enhanced' => '/Settings/UserscriptsEnhanced', 'user.scripts' => '/Settings/Userscripts'],
    'linktips' => ['tips.and.tweaks' => '/Settings/TipsAndTweaks'],
    'linkconnect' => ['dynamix.unraid.net' => '/Connect'],
    'linkfiles' => ['dynamix.file.manager' => '/Browse'],
];
const EXTENDED_SHEETS = [
    'integration-storage.css' => [
        'linkab' => ['AB.Main', 'AB.Settings', 'AB.Restore', 'AB.Log', 'AB.Extra', 'AB.Beta.Main', 'AB.Beta.Settings', 'AB.Beta.Restore', 'AB.Beta.Log', 'AB.Beta.Extra'],
        'linkmover' => ['Scheduler', 'Mover.tuning', 'Share', 'Share.tuning', 'Main'],
        'linkpreclear' => ['Preclear'],
        'linksmb' => ['SMBShares', 'SMBSharesAdd', 'SMBSharesUpdate', 'SMBSharesSettings', 'SMBSharesUtilities'],
        'linkrecycle' => ['RecycleBin', 'RecycleBinSettings', 'RecycleBinLog', 'RecycleBinShares'],
        'linkvmbackup' => ['Vmbackup', 'Vmbackup1Settings', 'Vmbackup2UploadScripts', 'Vmbackup3OtherSettings', 'Vmbackup4DangerZone', 'Vmbackup5ManageConfigs'],
        'linkeasy' => ['easybackup', 'easybackup0Dashboard', 'easybackup1Snapshots', 'easybackup2VM', 'easybackup3Container', 'easybackup4Settings'],
        'linkdiskactivity' => ['Main', 'DiskActivitySettings'],
        'linkmoverdash' => ['Mover', 'MoverDashboard'],
        'linkintegrity' => ['FileIntegrity', 'FileIntegritySettings', 'Integrity', 'FileIntegrityControl'],
    ],
    'integration-monitor.css' => [
        'linksv' => ['Dashboard', 'StreamViewer', 'StreamViewerSettings', 'StreamViewerTool', 'ViewersSuite'],
        'linkusb' => ['USB', 'USBDevices', 'USBManagerSettings', 'Dashboard', 'USBDash', 'USBDashMovable'],
        'linkipmi' => ['IPMI', 'IPMITools', 'IPMIFans', 'IPMISettings', 'IPMISensors', 'IPMIEvents', 'IPMIArchive', 'Dashboard', 'IPMIDash', 'IPMIDashmovable'],
        'linkfan' => ['Dashboard', 'FanctrlPlus.Dashboard', 'FcpAirflow.Dashboard', 'fanctrlplus', 'FanctrlPlus2.Dashboard', 'FanctrlPlusHistory2.Dashboard', 'FcpAirflow2.Dashboard', 'fanctrlplus2'],
        'linknut' => ['NUTsettings', 'NUTdetails', 'NUTcommands', 'NUTStatistics', 'Dashboard', 'nutFooter'],
        'linkdockerstats' => ['Dashboard', 'DockerStats', 'DockerStatsSettings'],
        'linknetstats' => ['Stats', 'NetworkStats', 'NetworkStatsSettings', 'NetworkStatsStatus'],
        'linkplex' => ['Dashboard', 'NewDashboard', 'PlexStreams_dashboard', 'PlexStreams', 'PlexStreamsSettings', 'PlexStreamsTools', 'PlexStreamsToolsStreams', 'Plex_Streams', 'Streams'],
        'linkkuma' => ['Dashboard', 'UptimeKumaDashboard', 'UptimeKumaSettings'],
        'linkclients' => ['Dashboard', 'ConnectedClientsDash', 'ConnectedClients', 'ConnectedClientsSettings'],
        'linkports' => ['Ports'],
    ],
    'integration-companions.css' => [
        'linknetworks' => ['Docker', 'DockerNetworks', 'Networks', 'DockerNetworksDashboard', 'Dashboard', 'DockerNetworksTools', 'docker.networks.settings'],
        'linkfvpro' => ['FolderViewPro', 'Folder', 'Docker', 'VMs', 'Dashboard', 'folderview.pro.Dashboard', 'folderview.pro.Docker', 'folderview.pro.VMs'],
        'linkfolders' => ['DockerFolders', 'DockerFoldersDashboard', 'DockerFoldersInject', 'Folders', 'Docker', 'Dashboard'],
        'linktips' => ['TipsAndTweaks', 'Tips', 'Tweaks'],
        'linkcache' => ['FolderCachingSettings'],
        'linkparity' => ['Scheduler', 'Parity.check.tuning', 'Parity.check.problems'],
        'linkviewer' => ['FilesViewerTool', 'FilesViewerSettings', 'ViewersSuite'],
        'linkcompose' => ['Compose', 'compose.manager', 'compose.manager.settings', 'Dashboard', 'compose.manager.dashboard', 'compose.manager.docker-filter', 'Docker'],
        'linkzfs' => ['Main', 'ZFSMaster', 'ZFSMasterSettings'],
        'linkscripts' => ['Userscripts', 'UserscriptsEnhanced', 'UserscriptsEnhanced.Categories', 'UserscriptsEnhanced.Export', 'UserscriptsEnhanced.Info', 'UserscriptsEnhanced.Misc'],
    ],
];

const FOLDER_EDITIONS = ['folderview.plus'=>'Plus', 'folderview.pro'=>'Pro',
    'folder.view3'=>'3', 'folder.view2'=>'2', 'folder.view'=>'1'];

function mountedPage(string $file): bool
{
    return is_file($file) && is_readable($file) && @filesize($file) > 0;
}

function companionPage(string $plugins, string $slug, string $route): bool
{
    // Most launch routes end with the plugin's own page. For plugins that
    // launch a shared Unraid task, check their mounted page instead.
    $page = match ($slug) {
        'disk.activity' => 'DiskActivityColumn',
        'ca.mover.tuning' => 'Mover.tuning',
        'parity.check.tuning' => 'Parity.check.tuning',
        'parity.check.tuning.plus' => 'Parity.check.tuning.plus',
        'compose.manager' => 'Compose',
        default => basename($route),
    };
    // A partial FolderView install can leave either the launch page or the
    // Docker hook behind. Health and runtime must agree with the catalog.
    return mountedPage("$plugins/$slug/$page.page")
        && (!isset(FOLDER_EDITIONS[$slug]) || mountedPage("$plugins/$slug/$slug.Docker.page"));
}

function companionPresent(string $key, string $plugins): bool
{
    foreach (COMPANION_LOCATIONS[$key] as $slug => $route) {
        if (companionPage($plugins, $slug, $route)) return true;
    }
    return false;
}

// Unraid identifies the current task and its mounted subpages by .page name.
// Keep the global FolderView host contract separate from page-specific rules.
const COMPANION_SHEETS = [
    ...EXTENDED_SHEETS,
    'integration-updates.css' => ['linkupdates' => ['AutoUpdateApps', 'AutoUpdate', 'dockerUpdateApps']],
    'integration-compose.css' => ['linkcompose' => ['Compose', 'compose.manager']],
    'integration-dashboard.css' => [
        'linktemps' => ['Dashboard', 'DashStats'],
        'linkts' => ['Dashboard', 'Tailscale_dashboard'],
        'linkgpu' => ['Dashboard', 'gpustatus', 'gpustatusmovablemulti'],
        'linkdisklocation' => ['Dashboard', 'disklocation_dashboard'],
    ],
    'integration-tables.css' => [
        'linkzfs' => ['Main', 'ZFSMaster'],
        'linkud' => ['Main', 'UnassignedDevices'],
        'linkfiles' => ['Browse'],
        'linkstreams' => ['ActiveStreams'],
        'linkinfo' => ['SystemProfiler', 'Bios', 'CacheMemory', 'Ethernet', 'MemoryDevices', 'MemorySummary', 'Motherboard', 'Overview', 'Processor'],
        'linkts' => ['Tailscale', 'Tailscale-1-Settings', 'Tailscale-2-Status', 'Tailscale-3-Lock', 'Tailscale-4-Info'],
    ],
    'integration-utilities.css' => [
        'linkacp' => ['AppdataCleanupPlus'],
        'linkig' => ['ImpactGuard'],
        'linkdvm' => ['DVMsettings', 'DVMcontrol'],
        'linkpct' => ['Scheduler', 'Parity.check.tuning.plus', 'Parity.check.tuning.plus.problems', 'ParityCheckTuningPlusUtilities'],
        'linkfcp' => ['FixProblems'],
        'linktemps' => ['TempSettings'],
        'linkcompose' => ['compose.manager.settings'],
        'linknvidia' => ['nvidia-driver'],
        'linkscripts' => ['Userscripts'],
        'linkconnect' => ['Connect'],
    ],
];

// Keys map directly to the data-crimson-core-* attributes. These are visual
// preferences only. No plugin needs to be installed to configure its switch.
const INTEGRATION_DEFAULTS = [
    ...NEW_INTEGRATIONS,
    'contrast' => false, 'stripes' => false, 'widgeticons' => true, 'panelSearch' => true,
    'widgetgap' => 'auto', 'corners' => 'auto',
    'linkfv' => true, 'linkca' => true, 'linkmodern' => true,
    'linkacp' => true, 'linkig' => true, 'linkpct' => true, 'linkdvm' => true,
    'linkud' => true, 'linkfcp' => true, 'linkscripts' => true, 'linkupdates' => true,
    'linktemps' => true, 'linkinfo' => true, 'linkstreams' => true, 'linkfiles' => true,
    'linkgpu' => true, 'linknvidia' => true, 'linkcompose' => true, 'linkts' => true,
    'linkconnect' => true, 'linkzfs' => true, 'linkdisklocation' => false,
];
const INTEGRATION_CHOICES = [
    'widgetgap' => ['auto' => 'Match spacing', 'tight' => 'Compact', 'relaxed' => 'Roomy'],
    'corners' => ['auto' => 'Match surface', 'square' => 'Square', 'soft' => 'Soft', 'round' => 'Rounded'],
];

function viewControls(array $config): void
{
    toggle($config, 'contrast', 'High contrast', 'Use solid panels, brighter text and stronger borders and focus outlines.');
    toggle($config, 'stripes', 'Alternating rows', 'Make every other device, container, VM and plugin row stand out more.');
    toggle($config, 'widgeticons', 'Widget icons', 'Show decorative Dashboard icons. Status indicators and controls stay visible.');
    toggle($config, 'panelSearch', 'Search native panels', 'Filter Tools and Users locally. Press / to search and Escape to clear.');
    dropdown($config, 'widgetgap', 'Widget spacing');
    dropdown($config, 'corners', 'Panel corners');
}

function integrationControls(array $config): void
{
    if (!loadModule('Companions')) return;
    $catalog = integrationCatalog();
    $groups = [];
    $installed = $attention = 0;
    // Stable sort so detected entries lead each group without shuffling the catalog.
    uasort($catalog, static fn($a, $b) => $b['installed'] <=> $a['installed']);
    foreach ($catalog as $key => $plugin) {
        $groups[$plugin['group']][$key] = $plugin;
        $installed += (int)$plugin['installed'];
        $attention += (int)$plugin['attention'];
    }
    ?>
    <div class="cc-plugin-filters" role="group" aria-label="<?= esc(tr('Show integrations')) ?>">
      <?php foreach ([
          'installed' => [tr('Installed'), $installed],
          'all' => [tr('All supported'), count($catalog)],
          'attention' => [tr('Needs attention'), $attention],
      ] as $filter => [$label, $count]): ?>
        <button type="button" data-cc-filter="<?= $filter ?>" aria-pressed="<?= $filter === 'all' ? 'true' : 'false' ?>">
          <?= esc($label) ?> <span><?= $count ?></span>
        </button>
      <?php endforeach; ?>
    </div>
    <div class="cc-plugin-actions">
      <small role="status"><?= esc(tr('Enabled on this server')) ?> <b id="cc-plugins-enabled"></b> / <?= $installed ?></small>
      <button type="button" id="cc-enable-installed"><?= esc(tr('Enable installed')) ?></button>
      <button type="button" id="cc-reset-plugins"><?= esc(tr('Reset plugin defaults')) ?></button>
    </div>
    <small data-cc-empty="installed" hidden><?= esc(tr('No supported plugins detected. Choose All supported to set preferences in advance.')) ?></small>
    <small data-cc-empty="attention" hidden><?= esc(tr('No compatibility warnings.')) ?></small>
    <?php foreach ($groups as $name => $entries):
        $open = reset($entries)['installed'] || (!$installed && $name === array_key_first($groups));
        ?>
      <details data-cc-group="<?= esc($name) ?>"<?= $open ? ' open' : '' ?>>
        <summary<?= searchLabel($name) ?>><?= esc(tr($name)) ?> <span><?= count($entries) ?></span></summary>
        <?php foreach ($entries as $key => $plugin): ?>
          <div data-cc-plugin="<?= esc($key) ?>"<?= $plugin['installed'] ? ' data-cc-installed' : '' ?><?= $plugin['attention'] ? ' data-cc-attention' : '' ?>>
            <svg aria-hidden="true" viewBox="0 0 24 24"><path d="<?= integrationIcon($plugin['icon']) ?>"/></svg>
            <?php toggle($config, $key, $plugin['title'], $plugin['description']); ?>
            <div class="cc-plugin-meta">
              <span><?= esc(tr($plugin['status'])) ?></span>
              <?php if ($plugin['version'] !== ''): ?><bdi><?= esc($plugin['version']) ?></bdi><?php endif; ?>
              <?php if ($plugin['installed'] && preg_match('~^/[A-Za-z0-9_-][A-Za-z0-9_./-]*$~D', $plugin['url']) && !str_contains($plugin['url'], '..')): ?>
                <a target="_blank" rel="noopener noreferrer" href="<?= esc($plugin['url']) ?>"
                   aria-label="<?= esc(tr('Open {plugin} in a new tab', ['plugin' => $plugin['title']])) ?>"><?= esc(tr('Open')) ?> ↗</a>
              <?php endif; ?>
            </div>
          </div>
        <?php endforeach; ?>
      </details>
    <?php endforeach;
}

// Local line icons follow the current palette and never fetch vendor assets.
function integrationIcon(string $icon): string
{
    return match ($icon) {
        'apps' => 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
        'docker' => 'M12 2l10 5v10l-10 5-10-5V7zM2 7l10 5 10-5M12 12v10M7 4.5l10 5',
        'folder' => 'M2 5h7l3 3h10v12H2zM2 11h20',
        'drive' => 'M2 13l4-9h12l4 9v7H2zM2 13h20M6 16.5h.1M10 16.5h.1',
        'backup' => 'M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2',
        'chip' => 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
        'network' => 'M9 3h6v6H9zM2 15h6v6H2zM16 15h6v6h-6zM12 9v3M5 15v-3h14v3',
        'monitor' => 'M2 4h20v14H2zM8 21h8M12 18v3M5 12h3l2-4 4 7 2-4h3',
        'tools' => 'M3 6h6m4 0h8M3 12h12m4 0h2M3 18h3m4 0h11M9 4h4v4H9zM15 10h4v4h-4zM6 16h4v4H6z',
        'native' => 'M2 4h20v16H2zM2 9h20M9 9v11',
        'shield' => 'M12 2l8 3v6q0 7-8 11-8-4-8-11V5zM8 12l3 3 5-6',
        'fan' => 'M12 12C4 2 19-3 15 8zM12 12C22 4 27 19 16 15zM12 12C20 22 5 27 9 16zM12 12C2 20-3 5 8 9z',
        'video' => 'M2 5h14v14H2zM16 10l6-4v12l-6-4zM7 9l5 3-5 3z',
        'battery' => 'M2 6h17v12H2zM22 10v4M11 9l-3 3h5l-3 3',
        'database' => 'M4 6a8 3 0 1 1 16 0 8 3 0 1 1-16 0v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0',
        default => 'M8 8V3M16 8V3M5 8h14v2a7 7 0 0 1-14 0zM12 17v4',
    };
}

<?php
declare(strict_types=1);

namespace CrimsonCore;

// Unraid identifies the current task and its mounted subpages by .page name.
// Keep the global FolderView host contract separate from page-specific rules.
const COMPANION_SHEETS = [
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
    toggle($config, 'panelSearch', 'Search native panels', 'Filter Settings, Tools and Users locally. Press / to search and Escape to clear.');
    dropdown($config, 'widgetgap', 'Widget spacing');
    dropdown($config, 'corners', 'Panel corners');
}

function integrationControls(array $config): void
{
    $plugins = [
        'linkca'      => ['Community Applications', 'Stable and beta cards, badges, filters and details.'],
        'linkmodern'  => ['Modern App Store', 'Alternate cards, sorting and drawers.'],
        'linkfv'      => ['FolderView 1–3 and Plus', 'Theme legacy graph colors and use native FolderView Plus integration.'],
        'linkacp'     => ['Appdata Cleanup Plus', 'Review categories and confirmations.'],
        'linkig'      => ['ImpactGuard', 'Embedded panels, graph and status colors.'],
        'linkpct'     => ['Parity Check Tuning Plus', 'Schedule results and preview.'],
        'linkdvm'     => ['Data Volume Monitor', 'Threshold fields and keyboard focus.'],
        'linkud'      => ['Unassigned Devices', 'Local, remote and historical device tables.'],
        'linkfcp'     => ['Fix Common Problems', 'Scan progress and folder exclusions.'],
        'linkscripts' => ['User Scripts', 'Script editor frame and filename.'],
        'linkupdates' => ['Auto Update Applications', 'Plugin and container selection lists.'],
        'linktemps'   => ['Dynamix System Temperature', 'Temperature readings and sensor selector.'],
        'linkinfo'    => ['Dynamix System Information', 'Hardware summary tables.'],
        'linkstreams' => ['Dynamix Active Streams', 'Stream table headings and rows.'],
        'linkfiles'   => ['Dynamix File Manager', 'File list and upload progress.'],
        'linkgpu'     => ['GPU Statistics', 'GPU readings and usage labels.'],
        'linkdisklocation' => ['Disk Location', 'Adapt Dashboard tray labels to the bay colors and fit narrow drive maps.'],
        'linknvidia'  => ['NVIDIA Driver', 'Driver branch and update selectors.'],
        'linkcompose' => ['Docker Compose Manager', 'Stack menus and project path.'],
        'linkts'      => ['Tailscale', 'Connection, route and status tables.'],
        'linkconnect' => ['Unraid Connect', 'Flash backup status and errors.'],
        'linkzfs'     => ['ZFS Master', 'Dataset table and refresh controls.'],
    ];
    foreach ($plugins as $key => [$title, $description]) {
        toggle($config, $key, $title, $description);
    }
}

<?php
declare(strict_types=1);

namespace CrimsonCore;

// Loaded by Settings only. Never trust an installer for links or display text.
// Each key maps to a title, description, group and local icon.
const COMPANION_LABELS = [
    'linkca' => ['Community Applications', 'Stable and Next cards, badges, filters and details.', 'App management', 'apps'],
    'linkmodern' => ['Modern App Store', 'Alternate cards, sorting and drawers.', 'App management', 'apps'],
    'linkupdates' => ['Auto Update Applications', 'Plugin and container selection lists.', 'App management', 'apps'],
    'linkfcp' => ['Fix Common Problems', 'Scan progress and folder exclusions.', 'App management', 'shield'],
    'linkfv' => ['FolderView 1–3 and Plus', 'Legacy graph colors and native FolderView Plus support.', 'Docker and virtual machines', 'folder'],
    'linkfvpro' => ['FolderView Pro', 'Folder rows, menus and usage graphs.', 'Docker and virtual machines', 'folder'],
    'linkfolders' => ['Docker Folders', 'Container folders and resource displays.', 'Docker and virtual machines', 'folder'],
    'linkcompose' => ['Compose Manager Plus', 'Stack controls, Dashboard and editor dialogs. Includes legacy Compose.', 'Docker and virtual machines', 'docker'],
    'linknetworks' => ['Docker Networks', 'Network management and Dashboard panels.', 'Docker and virtual machines', 'network'],
    'linkdockerstats' => ['Docker Stats', 'Container resource readings on the Dashboard.', 'Docker and virtual machines', 'docker'],
    'linkud' => ['Unassigned Devices', 'Local, remote and historical device tables.', 'Storage and files', 'drive'],
    'linkpreclear' => ['Unassigned Devices Preclear', 'Disk operations and progress displays.', 'Storage and files', 'drive'],
    'linkzfs' => ['ZFS Master NG', 'Datasets, snapshots and settings. Includes legacy ZFS Master.', 'Storage and files', 'database'],
    'linkdisklocation' => ['Disk Location', 'Tray labels and narrow drive maps. Keep native bay colors.', 'Storage and files', 'drive'],
    'linkdiskactivity' => ['Disk Activity', 'Disk and pool activity on Main.', 'Storage and files', 'drive'],
    'linkdvm' => ['Data Volume Monitor', 'Threshold fields and keyboard focus.', 'Storage and files', 'drive'],
    'linkmover' => ['Mover Tuning', 'Scheduler options, share overrides and progress.', 'Storage and files', 'tools'],
    'linkmoverdash' => ['Mover Dashboard', 'Mover progress and activity panels.', 'Storage and files', 'monitor'],
    'linkrecycle' => ['Recycle Bin', 'Deleted files, share tables and logs.', 'Storage and files', 'folder'],
    'linkintegrity' => ['Dynamix File Integrity', 'Disk selection and verification controls.', 'Storage and files', 'shield'],
    'linkviewer' => ['Files Viewer', 'File browser, preview panels and toolbar.', 'Storage and files', 'folder'],
    'linkcache' => ['Dynamix Cache Directories v3', 'Folder caching controls.', 'Storage and files', 'folder'],
    'linkab' => ['Appdata Backup', 'Backup selection, restore controls and logs.', 'Backup and recovery', 'backup'],
    'linkacp' => ['Appdata Cleanup Plus', 'Review categories and confirmations.', 'Backup and recovery', 'backup'],
    'linkvmbackup' => ['VM Backup', 'Backup configuration and script panels.', 'Backup and recovery', 'backup'],
    'linkeasy' => ['EasyBackup', 'Snapshot lists and backup panels.', 'Backup and recovery', 'backup'],
    'linkpct' => ['Parity Check Tuning Plus', 'Schedule results and preview.', 'Backup and recovery', 'shield'],
    'linkparity' => ['Parity Check Tuning', 'Original scheduler and problem reports.', 'Backup and recovery', 'shield'],
    'linktemps' => ['Dynamix System Temperature', 'Temperature readings and sensor selector.', 'Hardware and sensors', 'chip'],
    'linkinfo' => ['Dynamix System Information', 'Hardware summary tables.', 'Hardware and sensors', 'chip'],
    'linkgpu' => ['GPU Statistics', 'GPU readings and usage labels.', 'Hardware and sensors', 'chip'],
    'linknvidia' => ['NVIDIA Driver', 'Driver branch and update selectors.', 'Hardware and sensors', 'chip'],
    'linkusb' => ['USB Manager', 'USB devices and Dashboard assignments.', 'Hardware and sensors', 'plug'],
    'linkipmi' => ['IPMI Tools', 'Sensor tables, fan controls and Dashboard readings.', 'Hardware and sensors', 'chip'],
    'linkfan' => ['FanCtrl Plus and Plus 2', 'Fan speeds, temperatures and airflow widgets.', 'Hardware and sensors', 'fan'],
    'linknut' => ['Network UPS Tools v3', 'UPS details, battery readings and statistics.', 'Hardware and sensors', 'battery'],
    'linkts' => ['Tailscale', 'Connection, route and status tables.', 'Network and remote access', 'network'],
    'linksmb' => ['Custom SMB Shares', 'Share settings and Samba status panels.', 'Network and remote access', 'network'],
    'linkclients' => ['Connected Clients', 'Connection lists and Dashboard widget.', 'Network and remote access', 'network'],
    'linkports' => ['Ports', 'Listener table, filters and protocol badges.', 'Network and remote access', 'network'],
    'linknetstats' => ['Network Stats', 'Interface selectors and statistics panels.', 'Network and remote access', 'network'],
    'linkig' => ['ImpactGuard', 'Embedded panels, graph and status colors.', 'Monitoring and Dashboard', 'shield'],
    'linksv' => ['Stream Viewer', 'Media streams, history and Dashboard controls.', 'Monitoring and Dashboard', 'video'],
    'linkplex' => ['Plex Streams', 'Stream cards and playback details.', 'Monitoring and Dashboard', 'video'],
    'linkkuma' => ['Uptime Kuma Dashboard Widget', 'Monitor cards and uptime indicators.', 'Monitoring and Dashboard', 'monitor'],
    'linkstreams' => ['Dynamix Active Streams', 'Stream table headings and rows.', 'Monitoring and Dashboard', 'video'],
    'linkscripts' => ['User Scripts and Enhanced', 'Script editor, categories and Enhanced controls.', 'Utilities and automation', 'tools'],
    'linktips' => ['Tips and Tweaks', 'Configuration groups and controls.', 'Utilities and automation', 'tools'],
    'linkconnect' => ['Unraid Connect', 'Flash backup status and errors.', 'Native Unraid features', 'native'],
    'linkfiles' => ['Unraid File Manager', 'File list and upload progress.', 'Native Unraid features', 'native'],
];

// Read just the bounded, local header of an active registration. No XML entity
// expansion, execution, flash writes or network requests.
function companionMetadata(string $file): array
{
    if (!is_file($file)) return ['', ''];
    $header = (string) @file_get_contents($file, false, null, 0, 4096);
    $fields = [];
    foreach (['version', 'author'] as $field) {
        $pattern = '~(?:<!ENTITY\s+' . $field . '\s+|<PLUGIN\b[^>]*?\b' . $field . '\s*=\s*)["\x27]([a-z0-9][a-z0-9 ._+\-]{0,47})["\x27]~i';
        $fields[] = preg_match($pattern, $header, $m) ? $m[1] : '';
    }
    return $fields;
}

function integrationCatalog(?string $plugins = null, string $registry = '/var/log/plugins'): array
{
    // Health and the settings editor render in the same request.
    static $snapshot;
    $local = $plugins === null;
    if ($local && isset($snapshot)) return $snapshot;
    $plugins ??= dirname(__DIR__, 2);
    $catalog = [];
    foreach (COMPANION_LABELS as $key => [$title, $description, $group, $icon]) {
        $installed = $key === 'linkfiles';
        $status = $installed ? 'Native' : 'Available';
        $url = $installed && (!$local || PHP_SAPI !== 'cli') ? '/Browse' : '';
        $version = '';
        $attention = false;
        // The offline demo must never collect information about its host.
        if (!$local || PHP_SAPI !== 'cli') {
            foreach (COMPANION_LOCATIONS[$key] as $slug => $route) {
                $id = ['disklocation'=>'disklocation-master', 'dynamix.cache.dirs'=>'dlandon.cache.dirs'][$slug] ?? $slug;
                $manifest = "$registry/$id.plg";
                if (!is_file($manifest) && (!is_dir("$plugins/$slug") || !glob("$plugins/$slug/*.page", GLOB_NOSORT))) continue;
                [$version, $author] = companionMetadata($manifest);
                // A stale registry entry or a partial installation cannot supply
                // a working link. Keep looking for a mounted alternate edition.
                if ($key !== 'linkfiles' && !companionPage($plugins, $slug, $route)) {
                    $status = 'Unverified';
                    $attention = true;
                    continue;
                }
                $installed = true;
                $url = $route;
                $status = $version === '' ? 'Unverified' : 'Installed';
                if ($slug === 'compose.manager' && strcasecmp($author, 'dcflachs') === 0) {
                    $status = 'Legacy';
                    $url = '/Settings/compose.manager';
                } elseif ($slug === 'zfs.master' && strcasecmp($author, 'IkerSaint') === 0) {
                    $status = 'Legacy';
                    $url = '/Main';
                } elseif (str_starts_with($slug, 'folder.view')) {
                    $status = 'Legacy';
                } elseif ($key === 'linkfiles') {
                    $status = 'Native';
                }
                // Compose inserts its own page but launches a separate settings
                // page, whose name differs between the original and Plus.
                if ($slug === 'compose.manager') {
                    $target = "$plugins/$slug/" . basename($url) . '.page';
                    if (!is_file($target) || !is_readable($target) || !@filesize($target)) {
                        $url = '';
                        $status = 'Unverified';
                    }
                }
                $attention = in_array($status, ['Legacy', 'Unverified'], true);
                break;
            }
        }
        $catalog[$key] = compact('title', 'description', 'group', 'icon', 'installed', 'version', 'status', 'url', 'attention');
    }
    if ($local) $snapshot = $catalog;
    return $catalog;
}

const COMPANIONS_READY = true;

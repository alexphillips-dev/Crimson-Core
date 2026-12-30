# Companion styling and compatibility

The Buttons hook chooses companion styles by Unraid page name and the subpages mounted under a task. FolderView Plus keeps the shared host colors and events. Dashboard, utility, table, Compose and Auto Update rules load separately. Compose can appear as a Docker subpage or a separate task. Auto Update styles only load on its own pages with the companion enabled.

The selector audit found that the nested header styling beneath a generic `table:has(...)` selector made Chrome revisit unrelated Docker and VM tables during switch initialization. Check the parent container before matching descendant switches. The other shared relational selectors target disk sections, parity controls, plugin status icons and table wrappers. Removing those checks in a temporary comparison gave no further speedup. Keep the [Docker regression test](PERFORMANCE.md#docker-and-folderview-plus-benchmarks) when changing shared rules.

Open **Settings → User Utilities → Crimson Core (Theme) → Integrations**. Leave **Plugin integration** on and choose the entries under **Companion plugins**. Save, then reload the affected plugin. The list includes every supported plugin regardless of what is installed. Each switch controls only the extra styling or host declaration for that entry. Unraid's shared controls can still inherit the palette.

## Managing the 50 switches

**Installed** includes built-in File Manager. **All supported** lets you prepare preferences before installing a plugin. **Needs attention** shows legacy providers and detected plugins without readable version information. A version label identifies the installed build. It does not certify every version of a plugin. Expand a group to see individual switches and local links. The browser remembers expanded groups.

**Enable installed** changes only detected entries. **Reset plugin defaults** restores all 50 styling preferences, including the default opt-out for Disk Location. Both actions support Undo, Discard and Save changes. Turning off the master switch preserves individual choices. Theme health reports the saved configuration. A counted switch only affects a page when the relevant plugin interface is present.

Settings reads the bounded header of a local plugin registration for version and provider details. It never runs installer code or follows installer-supplied links. On other pages each additional stylesheet needs an enabled switch and a relevant WebGUI page with its plugin present. A scheduled profile can preload styles for a later appearance change. No plugin discovery timers, remote images or background network lookups are used.

| New coverage | Integrations |
| --- | --- |
| Storage and files | Unassigned Devices Preclear, Recycle Bin, Disk Activity, Mover Tuning, Mover Dashboard, Dynamix File Integrity, Dynamix Cache Directories v3, Files Viewer |
| Backup and recovery | Appdata Backup, EasyBackup, VM Backup, original Parity Check Tuning |
| Docker and virtual machines | Docker Networks, FolderView Pro, Docker Folders, Docker Stats |
| Hardware and sensors | USB Manager, IPMI Tools, FanCtrl Plus and Plus 2 together, Network UPS Tools v3 |
| Networking and monitoring | Custom SMB Shares, Network Stats, Connected Clients, Ports, Stream Viewer, Plex Streams, Uptime Kuma Dashboard Widget |
| Utilities | Tips and Tweaks |

Compose Manager Plus and ZFS Master NG retain the existing switches for their older editions. User Scripts Enhanced shares the User Scripts preference. Unraid 7 includes File Manager and keeps the Browse preference. Community Applications stable and Next share one switch.

The following table records the earlier source revisions for the original 22 switches. See the [integration guide](INTEGRATION.md) for the CSS API and troubleshooting and the [compatibility wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) for conflicts with other WebGUI themes.

| Source revision reviewed | Visual checks |
| --- | --- |
| [Community Applications stable](https://github.com/unraid/community.applications/tree/8e8e110f1615b69a85f39d2de1b420444af8c7ec) and [Try Beta](https://github.com/unraid/community.applications/tree/cae89b51b90a81b544ede09f77af7fd659ef9d67) | [Try Beta in 2026.12.24](https://github.com/unraid/community.applications/blob/8e8e110f1615b69a85f39d2de1b420444af8c7ec/source/community.applications/usr/local/emhttp/plugins/community.applications/include/exec.php#L1921) uses the `next` channel, version 2026.12.24b. Check ribbons, stacked badges, search, sidebar actions and Dismiss. |
| [Modern App Store](https://github.com/ghzgod/unraid-modern-appstore/tree/e0aac8b2b92291890321091f761f58dd799db62e) | Classic cards, unavailable actions, sorting and drawers. Custom card designs retain the store's own backgrounds and button styling. |
| [FolderView Plus](https://github.com/alexphillips-dev/FolderView-Plus/tree/bac9f9adfb0564d93f162608576bdc4c9374d5d1) | Host identity and palette changes on an open page. The theme signals its own changes to the resolver and preserves explicit overrides. |
| [Appdata Cleanup Plus](https://github.com/alexphillips-dev/Appdata-Cleanup-Plus/tree/554fd9a67663a7328ec2aa7ababc800e94bf8e6f) | Review categories and confirmation dialogs outside the app root |
| [ImpactGuard](https://github.com/alexphillips-dev/ImpactGuard/tree/bdde62e2e61ef6ef5761555a088a2a6aa3762240) | Embedded application colors. The standalone page retains its own palette. |
| [Parity Check Tuning Plus](https://github.com/alexphillips-dev/Parity-Check-Tuning-Plus/tree/cac732287bad1ba25da11e494d5c5af1bc3bca09) | Schedule result, read-only support preview and disclosure focus |
| [Data Volume Monitor](https://github.com/alexphillips-dev/Data-Volume-Monitor/tree/5961c5972052170c8aff42ac8c8219f89a5b4382) | Numeric threshold fields and focus on the scrollable table |
| [Unassigned Devices](https://github.com/dlandon/unassigned.devices/tree/af90f0c66d4f9eb174e7380e14d9cd2d9961e130) | Local, remote and historical device rows |
| [Fix Common Problems](https://github.com/Squidly271/fix.common.problems/tree/afef68e64ffdfdcaf1a51f779715fa84d385a5f4) | Folder exclusions and current scan text |
| [User Scripts](https://github.com/Squidly271/user.scripts/tree/dd67cec2a2aacb6c681002a2f2b8b51712b36b66) | Script title and editor frame, including focus |
| [Auto Update Applications](https://github.com/Squidly271/ca.update.applications/tree/020dadc1a93f7273f7ea40a08f9502e7fd024b87) | Plugin and container selection lists |
| [Disk Location](https://github.com/olehj/disklocation/tree/5a30f507c433b53ef6e8eec30bb3379a8d615e80) | Optional Dashboard bay label contrast and horizontal overflow handling. Off by default. Original bay colors and numbering stay intact. |
| [Dynamix](https://github.com/unraid/dynamix/tree/275bd2194ec62c9a78c72c2b19df050ed5421c15/source) | System Temperature sensor selectors and readings, System Information tables, Active Streams rows, File Manager and upload progress |
| [GPU Statistics](https://github.com/b3rs3rk/gpustat-unraid/tree/ddaac43afb038a88e3688007b4746de09ed0fc64) | Numeric Dashboard readings |
| [NVIDIA Driver](https://github.com/ich777/unraid-nvidia-driver/tree/278f48af661e597da555acafad98356c599a6875) | Current driver branch and update selector |
| [Docker Compose Manager](https://github.com/dcflachs/compose_plugin/tree/074a9af3a29d14b346e5dae8a700a0649cda601c) | Project folder field and stack menu |
| [Tailscale](https://github.com/unraid/unraid-tailscale/tree/8b88179d964c4a7043769cf0f7d42d32bc915996) | Connection and status tables and Dashboard sections |
| [Unraid Connect](https://github.com/unraid/api/tree/c491fc70edd54947a8495a28134949a7ae07aba1) | Flash backup status and error messages |
| [ZFS Master](https://github.com/IkerSaint/zfs-master-unraid/tree/8cc0bb84e5f089461e34e99a755be77455747528) | Dataset and snapshot tables, refresh and settings controls |

## What the tests cover

Run `python3 -B tests/companions.py` for the additional switches, edition detection, grouped editor and route checks. The [storage](../tests/storage_fixtures.json), [monitoring](../tests/monitor_fixtures.json) and [additional plugin](../tests/companions_fixtures.json) fixtures link to their upstream source files.

Run `python3 -B tests/surfaces.py` with PHP and Playwright Chromium installed. The test loads the source stylesheets and integration script into small HTML fixtures. It compares computed styles with each of the 22 switches enabled, disabled and enabled again. It also checks the FolderView Plus declaration during native comparison, the public event, Compact cards, high contrast and plugin update controls at phone and tablet widths.

The WebGUI fixtures use identifiers and nesting checked against these Unraid sources.

| WebGUI tag | Version-specific hooks |
| --- | --- |
| [7.2.0](https://github.com/unraid/webgui/tree/1018244c1f0d525b3a9229b7ea597d315cc77120/emhttp/plugins) | Single CPU temperature field, loading plugin status with rank 0 |
| [7.2.9](https://github.com/unraid/webgui/tree/5d7da3ddb3f084a1ae84e10672e10b28deea5c9c/emhttp/plugins) | Single CPU temperature field and task progress inside the dialog title |
| [7.3.6](https://github.com/unraid/webgui/tree/1926760cbfc7fceffa71c2407a56703acec36440/emhttp/plugins) | Indexed CPU temperature field, loading plugin status with rank 0 |
| [7.4.1](https://github.com/unraid/webgui/tree/6ed056248a1ffa5d99f1bf4339aab43d50bddd68/emhttp/plugins) | Indexed CPU temperature field, loading plugin status with rank 3 and a task state strip |
| [7.4.2-rc.1.1](https://github.com/unraid/webgui/tree/9c1f69f51c7bbe28a061e00196c8b0233aea45b2/emhttp/plugins) | Prerelease check of the same indexed field and status strip |

The fixtures exercise Dashboard widgets, Main device lists, Shares tables, Users portraits, the shared Settings, Favorites and Tools panel renderer, Docker and VM rows, Plugins, Apps, inline notices, dialogs and keyboard focus. The [browser suite](../tests/browser.py) checks all eleven task links on Black, White, Azure and Gray. The [Apps tests](../tests/ca_store.py) exercise both channels and all four card styles.

During this review the WebGUI fixtures were also checked in Chromium with each tag's native base, Dynamix, Black, SweetAlert and Users styles. The Apps tests ran against the pinned Community Applications styles with WebGUI 7.4.1. The repository keeps small local fixtures so the normal test run works offline.

Live server verification remains separate. These checks cannot reproduce every vendor stylesheet, plugin rendering script, shadow DOM notification, server response or device configuration. On a server, compare a read-only view with its integration on and off. Check open menus, keyboard navigation, native status colors, error text, expanded rows and horizontal scrolling before reporting a compatibility issue.

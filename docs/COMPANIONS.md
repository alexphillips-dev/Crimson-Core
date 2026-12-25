# Additional companion styling on Dev

Open **Settings → User Utilities → Crimson Core (Theme) → Integrations**. Leave **Plugin integration** on and choose the entries under **Companion plugins**. Save, then reload the affected plugin. The list includes every supported plugin regardless of what is installed. Each switch controls only the extra styling or host declaration for that entry. Unraid's shared controls can still inherit the palette.

These are the additional Dev integrations. The [integration guide](INTEGRATION.md) covers the existing seven switches, the public CSS API and troubleshooting. The [compatibility wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) covers conflicts with other WebGUI themes.

| Source revision reviewed | Visual checks |
| --- | --- |
| [Unassigned Devices](https://github.com/dlandon/unassigned.devices/tree/af90f0c66d4f9eb174e7380e14d9cd2d9961e130) | Local, remote and historical device rows |
| [Fix Common Problems](https://github.com/Squidly271/fix.common.problems/tree/afef68e64ffdfdcaf1a51f779715fa84d385a5f4) | Folder exclusions and current scan text |
| [User Scripts](https://github.com/Squidly271/user.scripts/tree/dd67cec2a2aacb6c681002a2f2b8b51712b36b66) | Script title and editor frame, including focus |
| [Auto Update Applications](https://github.com/Squidly271/ca.update.applications/tree/020dadc1a93f7273f7ea40a08f9502e7fd024b87) | Plugin and container selection lists |
| [Dynamix](https://github.com/unraid/dynamix/tree/275bd2194ec62c9a78c72c2b19df050ed5421c15/source) | System Temperature sensor selectors and readings, System Information tables, Active Streams rows, File Manager and upload progress |
| [GPU Statistics](https://github.com/b3rs3rk/gpustat-unraid/tree/ddaac43afb038a88e3688007b4746de09ed0fc64) | Numeric Dashboard readings |
| [NVIDIA Driver](https://github.com/ich777/unraid-nvidia-driver/tree/278f48af661e597da555acafad98356c599a6875) | Current driver branch and update selector |
| [Docker Compose Manager](https://github.com/dcflachs/compose_plugin/tree/074a9af3a29d14b346e5dae8a700a0649cda601c) | Project folder field and stack menu |
| [Tailscale](https://github.com/unraid/unraid-tailscale/tree/8b88179d964c4a7043769cf0f7d42d32bc915996) | Connection and status tables and Dashboard sections |
| [Unraid Connect](https://github.com/unraid/api/tree/c491fc70edd54947a8495a28134949a7ae07aba1) | Flash backup status and error messages |
| [ZFS Master](https://github.com/IkerSaint/zfs-master-unraid/tree/8cc0bb84e5f089461e34e99a755be77455747528) | Dataset table, refresh and settings affordances |

## What the tests cover

Run `python3 -B tests/surfaces.py` with PHP and Playwright Chromium installed. The test loads the source stylesheets and integration script into small HTML fixtures. It compares computed styles with each of the 21 switches enabled, disabled and enabled again. It also checks the FolderView Plus declaration during native comparison, the public event, Compact cards, high contrast and plugin update controls at phone and tablet widths.

The WebGUI fixtures use identifiers and nesting checked against these Unraid sources.

| WebGUI tag | Version-specific hooks |
| --- | --- |
| [7.2.0](https://github.com/unraid/webgui/tree/1018244c1f0d525b3a9229b7ea597d315cc77120/emhttp/plugins) | Single CPU temperature field, loading plugin status with rank 0 |
| [7.3.6](https://github.com/unraid/webgui/tree/1926760cbfc7fceffa71c2407a56703acec36440/emhttp/plugins) | Indexed CPU temperature field, loading plugin status with rank 0 |
| [7.4.1](https://github.com/unraid/webgui/tree/6ed056248a1ffa5d99f1bf4339aab43d50bddd68/emhttp/plugins) | Indexed CPU temperature field, loading plugin status with rank 3 and a task state strip |

The fixtures also exercise common Dashboard, Main, Docker, VM and Plugins markup. They isolate Crimson Core rules. They cannot reproduce every vendor stylesheet, server response or device configuration. On a server, compare a read-only view with its integration on and off. Check any open menus, keyboard navigation, native status colors, error text, expanded rows and horizontal scrolling before reporting a compatibility issue.

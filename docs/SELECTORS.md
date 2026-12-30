# Native view coverage

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/WebGUI-Reference)

The selector baseline is the public [Unraid WebGUI 7.2.0 source](https://github.com/unraid/webgui/tree/7.2.0/emhttp/plugins). The principal page structures were also compared against the [7.2 branch](https://github.com/unraid/webgui/tree/7.2/emhttp/plugins). See the [validation record](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#live-server-checklist) for live testing and the [upgrade checklist](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#live-server-checklist) for changes in future versions.

## Navigation icons

The horizontal action bar (`#menu .nav-tile.right`) keeps native horizontal scrolling with its scrollbar hidden. Swipe, use a trackpad or press Tab to reach extra actions. The native top layout leaves at least half the desktop menu for task tabs. Crimson Core sidebar layouts use the space beside the drawer toggle. The native vertical sidebar retains its own scrolling behavior.

![All eleven Unraid tabs with Apps active](../screenshots/navigation.png)

The strip above uses the Unraid 7.4.1 navigation template rendered locally with all eleven tasks enabled. [Aurora's navigation](https://github.com/Tunefish92/Aurora-Theme/blob/main/unraid-tapeory.css#L6316-L6367) inspired the placement beside each label.

In [Unraid's navigation template](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout/Navigation/Main.php), task links have stable paths even when the titles are translated. `src/theme.css` matches those paths and six offline preview links. It excludes the utility area and leaves other routes alone. In the sidebar, the SVG occupies the existing font icon slot. Forced colors mode uses the available native glyphs. The optional compact sidebar also checks for missing icons when forced colors changes.

The optional [sidebar](../src/sidebar.js) reuses the original task tile inside `#menu` or `#nav-block`. It leaves the utility tile in the top bar and keeps the original links, click handlers and plugin icons. Text-only tasks use a letter as their icon. The [sidebar styles](../src/sidebar.css) apply only while Crimson Core and the browser preference are both active. Comparing with Unraid, pausing the theme or using the recovery URL restores native navigation.

Each row of [navigation.svg](../src/assets/navigation.svg) is a 24 by 24 icon. The link supplies the color through `currentColor`. Keep the row order, mask height and position intervals in sync with `check_navigation` in the browser tests.

## Native search and navigation feedback

**Layout → Search native panels** starts enabled. On the Tools and Users indexes, type words in any order. The native Settings index keeps its original layout. Crimson Core’s own editor still has a search field. Press `/` to focus the search field and Escape to clear it. Filtering works locally on existing tiles and preserves their links and favorites. Users keep custom portraits. The standard placeholder or a failed portrait shows initials. VM name links expose the associated detail row and its expanded state while Unraid controls opening and closing it.

For a same-tab menu navigation that takes longer than 250 ms, browsers with compatible navigation events show a temporary status message. The message clears on page changes, cancellation, Escape or a four-second timeout.

## Language selection

The installed theme uses the language Unraid sets for the current session. Spanish and Simplified Chinese cover the editor, live previews, health and recovery controls, timing screens and theme-specific hints. The editor accepts both local and English control names. Searches ignore accents, so typing `tipografia` finds **Tipografía**. Changing languages keeps profile names, saved identifiers and diagnostic fields intact.

English is the fallback for an unsupported locale, an unavailable catalog or a missing translation. Changelog entries, the portable HTML demo and documentation remain in English. Other plugins and Unraid retain control over their own labels and sign-in form.

## Docker port hints

Open **Show docker allocations** in the container editor to filter and sort the native list. Search by container, IP address, network, port or range. Port matches include overlapping ranges. Highlights indicate a possible overlap with an edited port. The list can include stopped containers and omit protocols. Check those details before assigning a new port. The filter makes no server requests and adds no values to the container configuration.

## Component colors

The design bundle derives space-separated HSL channels and CSS colors from the active preset, custom seed or holiday palette. The component mappings in `src/views.css` are scoped to `.unapi`. Apps-specific selectors in `scripts/apps.css` (compiled to `src/apps.css`) target Community Applications and Modern App Store, using the store markup. See [plugin integration](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility).

The Community Applications beta rules match `.caSearchRowMain` inside the active Apps integration. The store positions its own search bar, scroll area and drawer. The desktop search field uses a flexible spacer that shrinks to make room for other toolbar controls. Above 1024px, the beta menu starts alongside the search row. Its logo and issue link stay clickable through the empty toolbar gutter. Mobile search keeps CA's modal and launcher. The stable skin puts the status immediately before the card in a wrapper. The beta puts `.cardFlagStack` inside the card and `.sidebarFlagStack` in the drawer. Preserve CA's priority order, pointer behavior, fixed card footprint and scroll virtualization. The monthly `.homespotlightIconArea` is separate from `.spotlightCardBackground`, which means digitally signed.

CA shares markup between Running and Installed, and between Beta and Update. On Apps, `apps.js` matches those labels using the WebGUI translator. A one-millisecond CSS animation with no visible movement signals when CA inserts one of those badges. A single MutationObserver watches the text and children of these two badge types so reused elements and replaced labels get the correct icon. The handler records only the visual variant, without changing text, reading layout or polling the catalog. The initial pass covers cached results. Card hover movement is disabled in forced colors mode. Scoped CSS anchors place Spotlight below wrapped rows with a row-count fallback.

## How the styles attach

`src/views.css` requires `html[data-crimson-core]` and defers to the browser in forced colors mode. It changes the visual treatment of existing nodes. Unraid still creates, sorts and replaces them, handles clicks, computes usage thresholds and updates the graphs. The CSS does not require a mutation observer or a translated label to identify a panel.

The WebGUI hook checks the current task and its mounted subpages against `VIEW_SHEETS` in `src/lib/Theme.php`. Shared panel, dialog and meter styles remain available across the WebGUI. Dashboard widgets, Docker and VM lists, device and share tables, and Plugin Manager load their own `views-*.css` rules when present. The offline preview includes all four sheets because its tabs share one document. Companion styles also check their individual switches. A scheduled profile can turn a switch on later, so the current page keeps its matching companion styles available across schedule changes.

| View | Native hooks | Upstream reference |
| --- | --- | --- |
| Custom banner | Unraid adds `#header.image` when Show banner is enabled. Keep its native background and sizing. The preview uses `--customer-header-background-image` only when that class is present. | [DefaultPageLayout.php](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout.php) and [default-base.css](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/styles/default-base.css) |
| Dashboard | Each tile is a `table.dashboard > tbody`. The first row holds `.tile-header-main` and `.control`. Keep the `thead.stopgap` spacers between groups. | [DashStats.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/DashStats.page) and [DashStats.css](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/sheets/DashStats.css) |
| Dashboard apps | `span.outer.solid` with `.apps`, `.vms` or `.vmsuse` surrounds the icon target and state. | [DashboardApps.php](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DashboardApps.php) |
| Main | `.TableContainer` owns horizontal scrolling. `table.unraid.disk_status` uses `thead td`, data rows and a possible `.tr_last` total. The same structure covers array, pool, boot and unassigned devices. | [ArrayDevices.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/ArrayDevices.page), [CacheDevices.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/CacheDevices.page), [BootDevice.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/BootDevice.page) and [OpenDevices.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/OpenDevices.page) |
| Utilization | `.usage-disk` uses a fill span and a label span. The `.sys` and `.mm` variants are compact. `.greenbar`, `.orangebar` and `.redbar` select the status hue. | [device_list](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/nchan/device_list), [update_2](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/nchan/update_2) and [usage_color in Helpers.php](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/Helpers.php) |
| Docker | `#docker_containers` and `#docker_list` use sortable rows with `.ct-name`, `.appname` and `.state`. Sortable headers keep their native background images. | [DockerContainers.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.docker.manager/DockerContainers.page) and [row renderer](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.docker.manager/include/DockerContainers.php) |
| Virtual machines | `#kvm_table` contains `#kvm_list`. Each parent row has `.vm-name` and a separate expandable row can include `table.domdisk`. | [VMMachines.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.vm.manager/VMMachines.page) and [row renderer](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.vm.manager/include/VMMachines.php) |
| Settings, Tools and Favorites | `.Panels > .Panel > a` wraps an icon or image and `.PanelText`. Center both rows together inside the full-height link. Keep the native tile width, gap and favorite control. | [MainContent.php](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout/MainContent.php) and [Settings.page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/Settings.page) |
| Notices | `.upgrade_notice` uses `.done` and `.alert` for success and danger. The default banner is a warning. `p.notice` covers unavailable services. Only the font is requested on the `uui-toaster` host. | [MiscElementsBottom.php](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout/MiscElementsBottom.php), [HeadInlineJS.php](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout/HeadInlineJS.php) and [ToastSetup.php](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout/ToastSetup.php) |

## Rendering limits

- Unraid draws chart lines, grid and labels inside `#cpuchart` and `#netchart`. The theme styles the canvas surface and frame. White and Azure keep a light plotting area for their dark labels. Dynamic pie fills and usage percentages remain under WebGUI control.
- Web components can isolate their internals. Native toast colors, actions, timing and placement remain under Unraid's control. Standalone windows and embedded applications that omit the standard layout keep their own styling.
- Optional login styling scopes `src/login.css` to a body containing the native `section#login > .content > .form > form[action="/login"]`. The settings preview renders a separate inert sample in a shadow root. See [login styling](https://github.com/alexphillips-dev/Crimson-Core/wiki/Login-Screen).
- The table styles retain native scrolling, column sizes and visibility rules. A narrow screen may require horizontal scrolling. FolderView controls its own folder state and storage cells. See the [FolderView integration notes](FOLDERVIEW.md) for the legacy and Plus selectors. Optional alternating row rules live in `stripes.css`. Settings and scheduled themes can change them without a reload.
- Shared properties follow [default-base.css](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/styles/default-base.css), [default-dynamix.css](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/styles/default-dynamix.css) and the [native theme styles](https://github.com/unraid/webgui/tree/7.2.0/emhttp/plugins/dynamix/styles/themes).

## Recheck after upgrading Unraid

1. On a test host, try a top navigation theme and a sidebar theme. Include a light base if you use one.
2. Collapse and reopen a dashboard tile, toggle the CPU graph, and wait for a refresh. Confirm the labels and bars update and are readable.
3. Open Main, scroll the table, and compare disk identities, temperature warnings, thresholds and totals with the theme bypassed. Use simulated warning data for any state missing from the test host.
4. Sort Docker, switch advanced mode, open an icon menu and dismiss it. Expand and close a VM row. Verify autostart values stay unchanged.
5. Check that the icon and label stay centered together for short and wrapped labels. Verify keyboard focus, native favorites and banner dismissal. Check the same screens with forced colors active.
6. Remove the theme using its restore control. Reload and verify the native layout returns.

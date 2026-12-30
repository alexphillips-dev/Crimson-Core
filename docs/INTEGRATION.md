# Companion plugins

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility)

Crimson Core works without companion plugins. With the theme enabled, turn on plugin integration in **Settings → User Utilities → Crimson Core (Theme)** and reload open tabs. This loads `integration.css` and `integration.js`. Only **Apps** loads the store stylesheet and the `apps.js` badge and menu effects. Settings checks that both are installed. The files do not change another plugin's settings or stored data. Turning the option off removes the extra rules and declaration on reload. Plugins using native WebGUI colors can still inherit the theme.

On the **Integrations** tab, **Companion plugins** lets you isolate a problem by turning off just one plugin's styling. Save and reload that plugin's page. Community Applications stable and beta share a switch. Modern App Store has its own switch. See [additional companions and WebGUI version checks](COMPANIONS.md) for the grouped catalog, local detection and all 50 switches.

In the Community Applications beta sidebar, the Crimson Core eye follows your palette. It glances around, blinks, rotates its outer ring and occasionally turns black and red. The logo still reloads the page for administrators. Turn off **Interactive effects** under **Effects** for a still eye. Reduced motion and the Lightweight preset also keep it still. Motion pauses when the eye scrolls out of view, the tab is hidden or the idle timer expires.

| Plugin | What changes | What to verify |
| --- | --- | --- |
| [Community Applications stable][ca] | Styles cards, existing status flags, search, category links, suggestions, details, pagination and multi-install controls. | Check long names, status text, Docker Hub results, pinned apps, filters and the narrow layout. |
| [Community Applications beta][beta] | Styles inline and mobile search, stacked badges, pinned apps, detail drawers, settings, gauges and change comparisons. | Check keyboard selection, long badge stacks, disabled actions and confirmation text at desktop and phone widths. |
| [Modern App Store][mas] | Matches the alternate card grid, sort controls and drawers to the active palette. | Switch both ways and check the detail drawer, badge visibility, zoom and keyboard focus. |
| [FolderView Plus][fv] | Declares Crimson Core and supplies host colors. | In **Settings → FolderView Plus → Advanced → Themes**, check host identity and adaptation. |
| [Appdata Cleanup Plus][acp] | Adapts the app and its confirmation dialogs, including category colors on a light base theme. | Read a review notice and cancel a dialog. Check safe, review and blocked states. |
| [ImpactGuard][ig] | Maps the embedded app's panel, graph, text, control and severity colors. | Inspect the legend and selected nodes without changing any services. |
| [Parity Check Tuning Plus][pct] | Uses native controls with additional support preview, schedule result and focus styling. | Tab to the disclosure and check long lines in the read-only preview. |
| [Data Volume Monitor][dvm] | Styles threshold inputs and the scroll region's keyboard focus. | Check horizontal scrolling and the existing traffic indicators. Leave alarm settings unchanged. |

Links point to the upstream revisions used for development. Plugin-specific selectors and private CSS properties can change between releases. Disable the integration and reload to isolate a conflict. Use **Restore native theme** to remove all Crimson Core colors.

If a plugin still looks wrong, compare the affected page with [Crimson Core bypassed](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery). Include both plugin versions, the affected page and any difference between those two checks in a [compatibility report](https://github.com/alexphillips-dev/Crimson-Core/issues/new?template=plugin_compatibility.yml). For Apps, include the stable or beta channel and the **App Store cards** setting. Remove names, addresses and other private details from examples.

## Conflicting WebGUI themes

[Plugin Manager](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/scripts/plugin) registers successful installs under `/var/log/plugins/`. Crimson Core checks live registration links once per PHP request. It ignores leftover settings, broken registrations, staged installers and unregistered files. It does not poll, run another plugin’s code or download a catalog.

The [identifier list](../src/lib/Conflicts.php) covers whole-WebGUI themes and styling engines, including [Aurora](https://github.com/Tunefish92/Aurora-Theme), [Glass Theme](https://github.com/kendoes-projects/Unraid-Glass-Theme), [Theme Engine](https://github.com/Skitals/unraid-theme-engine), [Unraid Themer](https://github.com/benjaminmue/unraid-themer), [ThemeUI](https://github.com/onyxhq-dev/ThemeUI) and [Neoraid](https://github.com/veaceslavmafteiaevoluta/neoraid). A registered theme can override the same global styles even when its own controls are off, so installation is the trigger.

For unfamiliar identifiers, the checker looks for an explicit WebGUI theme description in the first 512 bytes of the runtime plugin folder’s `README.md`. For example, “A dark theme for the Unraid WebGUI” qualifies. “A widget matching the Unraid theme” and “A theme for the Unraid login page only” leave activation available. Unrecognized wording or a missing description can escape detection. A plugin advertising itself as a global theme can trigger the warning even when its current settings make no visible change. If detection misses a theme or flags an unrelated plugin, report the installer filename and public plugin link.

## Docker port hints

On the native AddContainer page, including the Apps route, the Buttons hook supplies an editor-only snapshot of TCP listeners and unconnected UDP bindings from the local IPv4 and IPv6 socket tables. Only protocol and port numbers reach the browser. There is no new endpoint, polling, port probing or Docker API call. Unreadable or oversized tables yield an incomplete check.

The editor compares port ranges as you type, including advanced settings and the configuration dialog. Bridge networks (including user-defined bridges) and host mode share the server check. Other networks get format and duplicate checks only. Unraid’s allocation list omits protocols and can include stopped containers, so a mapping alone warrants review. The original container identity comes from Unraid’s hidden edit field. Changing the name of a new container cannot exempt another container’s mapping.

When editing a container, an active listener on one of its original ports gets an amber warning on both bridge and host networks. Neither a saved mapping nor the socket table establishes which process owns that listener. Check the listener before making a change. A confirmed conflict elsewhere in the same range takes priority and appears in red.

To verify, edit an existing mapping, enter a duplicate, switch TCP to UDP and remove the duplicate. Check a new Apps template, an advanced port and the Edit dialog. Compare a custom bridge with an isolated network. Refresh to collect a new snapshot. The indicators never change fields or block Apply.

## Apps

Plugin Manager and Community Applications share Unraid's task dialog. Crimson Core centers **Dismiss** below the log when a task finishes or fails. The native dialog styling also applies when plugin integration is off. Tasks that Community Applications closes automatically still close on their own.

The [Apps stylesheet source](../scripts/apps.css) is an original implementation inspired by the visual treatment of [Aurora's Apps tab](https://github.com/Tunefish92/Aurora-Theme/blob/f6ef19a0d3a25b381d2190613f8dd923d78279eb/unraid-tapeory.css#L1174). It uses the same palette, surface, motion and font variables as the rest of Crimson Core. Run `python scripts/scenes.py` to rebuild the installed stylesheet. Glass uses translucent gradients on scrolling cards and reserves live blur for menus and drawers. The host plugins supply all status text, icons, search results and actions. Crimson Core does not require another plugin, a GitHub token or changes to the catalog.

### Choosing an App Store card style

Use **App Store cards** in Settings to preview sample cards. The offline preview also has a **Card style** selector on the Apps tab. Preview actions only show sample details.

| Style | Appearance |
| --- | --- |
| Enhanced (default) | Framed icon, title and repository grouped in the header, a three-line summary and a separate action bar. |
| Compact | Smaller icons and tighter type within the same scrolling layout. |
| Glass | Translucent highlights and tinted badges. |
| Minimal | Flat panels with fewer accents. |
| Terminal | Sharp corners, monospace text and brackets around the icon. |
| Native | CA's original layout with theme colors. Previous Classic card selections use this style. |

CA retains its own buttons, checkboxes and menu actions. The available controls depend on the app and store version. Crowded rows prioritize action labels over decorative icons. Modern App Store keeps its native grid and custom card designs. To turn off styling for either store, use its own switch in **Integrations**.

Enhanced and Glass animate briefly on pointer interaction. Turn off **Interactive effects**, choose **Lightweight** or enable reduced motion to disable those animations.

### Card badges

**Compact** tightens labels, titles and summary text. Community Applications keeps its measured card sizes for scrolling. Modern App Store descriptions use two lines in the grid. Open the details view to read more. **High contrast** gives both stores solid backgrounds even when Glass is selected.

Crimson Core styles the labels supplied by Community Applications. A check marks an installation and a play or stop icon shows a container's reported state. The blue and orange shields distinguish Docker and Unraid publishers. A purple flask marks beta software, an amber arrow indicates an update and a red triangle highlights warnings. The lock marks a digitally signed container. Only a monthly Spotlight gets a gold star and date.

Badges follow the active palette and holiday colors. Status colors stay distinct. The type icon keeps its original tooltip, even when the short label needs to be hidden to fit extra actions.

Stable supplies a single corner ribbon. The beta can show multiple statuses on the same card and repeats them in the details drawer. Long labels can shorten on a crowded card. Open the beta drawer for the full text. A status that Crimson Core cannot identify keeps its original wording and a generic tag icon.

When you switch to **Try Beta** in Community Applications, reload **Apps**. With **Plugin integration** enabled, Crimson Core recognizes the new search row automatically. Your card style, font choices and active palette carry over, including holiday colors. Community Applications still handles search, badge placement, drawer sizing and all install and update actions. In CA beta, hovering over the menu, catalog or details drawer targets that pane for keyboard scrolling without outlining the entire pane. Tab still highlights controls inside it.

[beta]: https://github.com/unraid/community.applications/tree/cae89b51b90a81b544ede09f77af7fd659ef9d67
[ca]: https://github.com/unraid/community.applications/tree/8e8e110f1615b69a85f39d2de1b420444af8c7ec/source/community.applications/usr/local/emhttp/plugins/community.applications
[mas]: https://github.com/ghzgod/unraid-modern-appstore/blob/e0aac8b2b92291890321091f761f58dd799db62e/src/usr/local/emhttp/plugins/modern.appstore/inject.css

## FolderView Plus

The [theme API contract 1.2.0][fv] separates identity from color adaptation. Use **Auto** or **Host** to inherit the palette. In **Appearance**, choose **Inherited** for any accent you want supplied by Crimson Core. Saved overrides and per-folder statuses keep precedence. **Safe** and **High Contrast** can keep their own recovery colors even while the host name is visible. The operating system's forced-color mode takes precedence.

On a page with a recognized FolderView Plus asset, Settings root, resolver or Docker compatibility signal, the script declares `data-fvplus-theme-name="Crimson Core"` on the active HTML root. It leaves existing declarations intact. It sends `folderviewplus:theme-change` when adding or removing its declaration. The stylesheet supplies the page and card colors together with their foregrounds, links and form colors. FolderView Plus retains its runtime tokens, rendering, nested folders, stored members, order, click handling and refresh callbacks. There is no required CSS import in FolderView Plus.

Run `node --test tests/integration.test.cjs` from the source root to check load order, disabled pages, ownership, asset recognition, cleanup and palette mappings. On a test server, expand and collapse a nested folder on Docker and VMs. Open an action menu and dismiss it. Refresh and verify Dashboard quick actions and the saved ordering. After disabling integration, reload the tabs and confirm that Crimson Core's explicit host declaration is gone.

## Other plugin authors

Version 1 of the public CSS API exposes `--crimson-core-api-version` on `html[data-crimson-core]`. Use `--crimson-core-surface-color` for a solid fill, `--crimson-core-foreground` for text and `--crimson-core-focus` for keyboard outlines. These aliases remain available when plugin integration is off. Keep native fallbacks for disabled or bypassed pages and respect system forced colors.

CSS updates automatically. If your plugin draws a canvas, read computed colors on startup and listen on `window` for `crimson-core:theme-change` when **Plugin integration** is enabled. The event signals that the integration started or an appearance or calendar update ran. On Docker and VMs, the initial canvas notification waits for the native list and optional folder creation with a bounded timeout. The FolderView Plus identity remains available during row construction. It carries no configuration data and can repeat. Read the current tokens before redrawing.

Use the theme's custom properties with native fallbacks. Avoid relying on its private settings file or artwork. A component can use the following pattern.

```css
.my-plugin-panel {
  color: var(--crimson-core-text, var(--text-color, inherit));
  background-color: var(--crimson-core-panel, var(--table-background-color, Canvas));
  border: 1px solid var(--crimson-core-border, var(--table-border-color, currentColor));
}
.my-plugin-panel a {
  color: var(--crimson-core-soft, var(--link-text-color, LinkText));
}
```

See [tokens.css](../src/tokens.css) for the nine presets and [design.js](../scripts/design.js) for custom colors and contrast correction. Preserve text and icon labels alongside success, warning and error colors.

[fv]: https://github.com/alexphillips-dev/FolderView-Plus/blob/bac9f9adfb0564d93f162608576bdc4c9374d5d1/docs/THEME_API_CONTRACT.md
[acp]: https://github.com/alexphillips-dev/Appdata-Cleanup-Plus/blob/554fd9a67663a7328ec2aa7ababc800e94bf8e6f/source/appdata.cleanup.plus/usr/local/emhttp/plugins/appdata.cleanup.plus/styles/appdata.cleanup.plus.css
[ig]: https://github.com/alexphillips-dev/ImpactGuard/blob/bdde62e2e61ef6ef5761555a088a2a6aa3762240/internal/server/static/styles.css
[pct]: https://github.com/alexphillips-dev/Parity-Check-Tuning-Plus/tree/cac732287bad1ba25da11e494d5c5af1bc3bca09
[dvm]: https://github.com/alexphillips-dev/Data-Volume-Monitor/blob/5961c5972052170c8aff42ac8c8219f89a5b4382/source/usr/local/emhttp/plugins/dvm/DVMcontrol.page

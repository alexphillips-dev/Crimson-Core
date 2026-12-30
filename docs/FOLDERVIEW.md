# FolderView compatibility

[Compatibility guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) · [Page timing](PERFORMANCE.md)

In **Integrations**, enable **Plugin integration** and **FolderView 1–3 and Plus**. Keep the edition you already use. Crimson Core reads the active page and leaves folder creation, expansion, autostart switches, row ordering and custom folder settings to the installed plugin.

**FolderView Pro** and **Docker Folders** have independent switches. Crimson Core checks same-origin plugin assets and gives Plus priority, followed by Pro and then the newest detected legacy edition. Pro gets its own graph colors and menus. Only Plus receives the Plus host identity and events. Docker Folders uses its own theme forwarding for frames.

## Source contracts

| Edition | Inspected sources | Theme behavior |
| --- | --- | --- |
| FolderView | [scolcipitato/folder.view](https://github.com/scolcipitato/folder.view/tree/1959f72b3ed1b9ecd16325dcc93dc6a7d2338029/src/folder.view/usr/local/emhttp/plugins/folder.view) | Supplies the `--folder-view-graph-cpu` and `--folder-view-graph-mem` colors. |
| FolderView 2 | [VladoPortos/folder.view2](https://github.com/VladoPortos/folder.view2/tree/a8893f2ddaf7e16a50bd4ec29dfe68c1817c932a/src/folder.view2/usr/local/emhttp/plugins/folder.view2) | Supplies the equivalent `--folder-view2-graph-*` colors. |
| FolderView 3 | [chodeus/folder.view3](https://github.com/chodeus/folder.view3/tree/e89cac60503c60ee51bf08985081667fba24cca7/src/folder.view3/usr/local/emhttp/plugins/folder.view3) | Supplies `--folder-view3-graph-*` colors and the accent, popup link and hover defaults in `styles/folder-common.css`. |
| FolderView Plus | [Native theme resolver](https://github.com/alexphillips-dev/FolderView-Plus/blob/1ee178d7c7a96e4f95a0ca72ef2793e44a356484/src/folderview.plus/usr/local/emhttp/plugins/folderview.plus/scripts/folderviewplus.theme-integration.js) | Declares `data-fvplus-theme-name`, supplies WebGUI host colors and signals changes through `folderviewplus:theme-change`. Existing theme declarations take precedence. |

The integration recognizes same-origin plugin resources under `/plugins/folder.view/`, `/plugins/folder.view2/`, `/plugins/folder.view3/` and `/plugins/folderview.plus/`. Plus also publishes a theme resolver and a Docker compatibility signal. A legacy script alone never triggers a Plus declaration. Graph colors take effect when the plugin reads them. A legacy canvas that reads colors only at creation can require a page reload.

## Timing and regression checks

All four editions expose `folderEvents` through `scripts/include/customEvents.js`. FolderView 3 uses a window property. The others use a top-level lexical binding. The list startup and optional timing scripts listen for `docker-` or `vm-` folder creation milestones and ignore event payloads. Stored members live under `.folder-storage`. Expanded members can lose `.sortable` and retain `.folder-element`. The diagnostic counts the native name cells and excludes preview copies, nested detail tables and VM detail rows.

Run `node --test tests/integration.test.cjs` for identity, notification and opt-out behavior. Run `python3 -B tests/page_timing.py` for browser fixtures covering the three legacy editions, native lists and Plus. The [FolderView Plus benchmark](PERFORMANCE.md#docker-and-folderview-plus-benchmarks) uses the adjacent Plus checkout with simulated services. The legacy tests reproduce the upstream markup, naming and event contracts. A live installation remains the check for local themes, custom scripts and plugin version differences.

For an additional check, put trusted local checkouts named `folder.view`, `folder.view2` and `folder.view3` in one directory. Run `python3 -B tests/page_timing.py --legacy-sources /path/to/directory`. Chromium, Firefox and WebKit load each edition's own `customEvents.js` and list styles into an isolated fixture. The test moves rows into and out of storage, verifies the graph colors and opt-out, and checks the timing export. Folder settings and the Unraid list response are simulated.

## Paired interaction checks

Run `python3 -B tests/folderview_matrix.py` for the offline Chromium matrix. Each Docker and VM fixture runs twice with the same delayed list, once with Crimson Core bypassed and once enabled. The test checks pointer targets, clipping, keyboard focus, expansion, autostart state across reloads, duplicate requests and theme notifications. Only the disposable fixture stores state. A printed sample reports insertion and frame time, long tasks, long animation frames and the forced layout time attributed to scripts in those frames.

Run `python3 -B tests/folderview_matrix.py --edition folderview.plus --idle-seconds 5` to add equal foreground and simulated hidden-tab windows with the animated header enabled. The fixture exercises the visibility handler while the browser remains foregrounded. GPU process CPU time measures CPU work in that process. Hardware utilization and actual tab throttling require live measurements. Use repeated runs and the larger [performance benchmarks](PERFORMANCE.md#docker-and-vm-regression-checks) before drawing conclusions from timings.

## Upstream compatibility

The [scheduled compatibility workflow](../.github/workflows/folderview-compat.yml) runs weekly on the default branch and supports manual dispatch. Each edition has an independent job. The first step checks the pinned revision above. The second checks the upstream default branch and records its exact commit. When only the second step fails, compare the two revisions and distinguish a fetch failure from a changed contract before updating a pin.

For local reproduction use `python3 -B tests/folderview_matrix.py --edition folder.view3 --repo /path/to/folder.view3`. Supply `--revision` with a full commit SHA to test another revision available in that repository. Valid editions are `folder.view`, `folder.view2`, `folder.view3` and `folderview.plus`.

The workflow reads upstream Git blobs and checks event names, membership classes and theme inputs. It applies the upstream list styles to the simulated host with external requests blocked. Upstream scripts remain inert. The optional local Plus benchmark runs the actual trusted Plus scripts, checks nested folders and native switches, and reports forced layout and the longest animation frame during startup.

# Performance checks

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance)

## Measure Docker and VMs (Dev)

Go to **Settings → User Utilities → Crimson Core (Theme) → Advanced**. Save any pending edits. Under **Page load timing**, choose **Measure Docker** or **Measure VMs**. Keep the tab visible until the result appears above the list. Use **Return to Crimson Core** to review it in Advanced.

Use **List frame at** for elapsed time from navigation to the second animation frame after native rows appear in the DOM. This estimates when the list is visible. A browser can still be painting, loading icons or arranging folders. Times marked **at** share the navigation clock. Avoid adding overlapping timings.

| Measurement | How to read it |
| --- | --- |
| DNS, connect, TLS, page requested at | Connection preparation. TLS is included in connect. A reused connection can show zero. |
| Page wait, page first byte at, HTML download | Wait from sending the request to the first byte includes both server and network time. Download ends at the last HTML byte. |
| Interactive at, DOMContentLoaded at | Document parsing and readiness milestones. Scripts can still be running. |
| List requested at, list request setup, list wait | Start of the native fetch, time until it is sent (including browser queueing), then time to the first byte. Some browsers hide the send time. |
| Download, processing, frame wait | Receiving the list, time from its last byte to observed row insertion, then the interval to the measured frame. Native code, plugins and scheduling can all contribute. |
| Listing height, rows, folders | Unraid's mode and the observed counts. Detail and folder rows are excluded from the container or VM count. |
| Folders created at | First FolderView Plus post-creation signal when available. The report can wait up to 1.5 seconds for this signal without extending the frame time. |
| Long tasks and blocking | Where supported, tasks over 50 ms, the longest duration and the total time beyond the first 50 ms of each. These cover the page as a whole. |
| Resources | Counts, transfer bytes and slowest duration by source through the measured frame. Likely cache hits use browser delivery and size hints. A zero or missing value may reflect browser restrictions. |

If processing dominates with **Fixed** enabled, compare the same list using **Settings → Display Settings → Listing height → Automatic**. Unraid measures individual cells in Fixed mode. Crimson Core only reads this preference. Keep the container count and other plugins the same, then repeat the measurement to compare a first visit with a cached one.

The tool observes the existing request once. It stops in a hidden tab or after 30 seconds. Ordinary visits skip the timing script. With session storage available, **Copy diagnostics** and **Download diagnostics** include the latest results for Docker and VMs in that tab. **Clear timings** removes both. Only approved numeric measurements are exported from timing storage. Row names, request URLs, response contents and event payloads stay out of the report.

### Docker and FolderView Plus benchmarks

- The static header appears immediately. On Docker and VMs, animation waits for native rows and two animation frames, with a three-second fallback for empty or unavailable lists. Narrow screens and reduced motion keep the static image.
- CSS and JavaScript URLs use content hashes. The animation loader reuses cached illustrations and verifies their integrity before mounting them. A browser with caching disabled can transfer both the static and animated copies.
- Local Chromium tests exercise 25, 50, 100 and 200 rows with Automatic and Fixed height, cold and warm caches. They compare startup, switch creation, column sizing, processing and rendering against the same fixture with the theme bypassed. The cache-enabled test checks for duplicate transfers and requires zero theme transfers on repeat navigation.
- The optional FolderView Plus test compares Docker and VM navigation, style recalculation, folder membership and expand/collapse using the production scripts and simulated APIs. In five paired Chrome 159 runs with 100 entries, style work above bypass fell from 180 to 79 ms on Docker and 120 to 56 ms on VMs compared with Dev 2026.12.26.04. Docker readiness above bypass stayed near 115 ms. These figures describe the fixture. A live server can behave differently.

### Earlier baseline and reproduction commands

On a local Chrome 159 fixture at 1920 × 911, the median time to build 100 Docker rows and controls went from 2,195 ms with the previous integration CSS to 226 ms with the scoped rules. Style recalculation fell from 2,001 ms to 77 ms. The comparison used Unraid 7.4.1 row markup, native autostart switches and readmore, Obsidian, the Relay header and grid. Five timed runs followed a warmup. This excludes the server request.

The separate FolderView Plus test ran the runtime from `1ee178d7c` with simulated APIs, 100 entries, 10 folders including two nested folders and native switch widgets. The median of five navigation-to-ready samples fell from 2,302 to 799 ms on Docker and from 1,738 to 552 ms on VMs compared with Crimson Core `291cb70`. Each run also checks membership and expand/collapse. Times depend on the host, browser and workload.

- Run `python3 -B tests/docker_performance.py` for the offline regression test. It times per-row switch layout against the same browser with Crimson Core bypassed. For the native widget mode supply trusted local files with `--plugins /path/to/emhttp/plugins --jquery /path/to/jquery.js --jquery-ui /path/to/jquery-ui.js`.
- Run `python3 -B tests/page_timing.py` for the page routing, measurement and diagnostic privacy checks.
- With an adjacent trusted FolderView Plus checkout and its Playwright dependencies installed, run `node tests/folderview_perf.mjs "../FolderView Plus"`. Set `CC_BROWSER_CHANNEL=chrome` to use installed Chrome. This optional test runs both production scripts with simulated services.

## Theme performance and effects

Choose **Lightweight** under **Performance** to turn off animated illustrations, particles, background movement, login movement and interactive effects. **Balanced** uses Subtle intensity and **Maximum** uses Dynamic intensity. The switches remain editable. The operating system's motion preference still applies. For a single browser, enable **Static** under **This browser only** and select **Apply locally**.

The automated Dashboard check limits decoded JavaScript to **64 KiB**. In an earlier local Chromium comparison with build `39e6e39`, decoded script size dropped from 96,788 to 56,575 bytes. The cold plugin resource transfer rose from 154,465 to 161,243 bytes, including styles and art. These are different measures. The default Dashboard skips optional stylesheets, and animated panoramas load on demand.

Run `python3 -B tests/workloads.py` to record cold and repeat loads, first theme, frame intervals, settings edits, task time and listener and DOM counts after four cycles of adding and removing 500 synthetic Docker rows. Use `--gpu` to leave backend selection to Chromium. Timing samples from the local PHP fixture do not measure physical GPU performance, network latency or live Unraid responsiveness.

### Regression limits

Run `python3 -B tests/workloads.py --cycles 8` for a longer comparison. Chromium measures uncached plugin transfers including response overhead, decoded CSS and JavaScript, and whole-page nodes and listeners after garbage collection.

| Route | Transfer | CSS | JavaScript | Nodes | Listeners |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dashboard | 176 KiB | 80 KiB | 64 KiB | 2,600 | 40 |
| Apps | 208 KiB | 112 KiB | 64 KiB | 2,600 | 40 |
| Settings | 296 KiB | 136 KiB | 120 KiB | 8,500 | 380 |

After warm-up, each workload allows growth of up to 120 nodes, three listeners, one document and 384 KiB of JavaScript heap. An eight-round local run covered 24 navigations, 80 preset changes, 128 scene switches and 2,400 catalog cards. Listener and document counts finished at their warm values. A longer session on a real server can behave differently.

The 16 header scenes share layers and reuse repeated SVG scenery. The suite limits their combined unique layer downloads to 160 KiB. It also checks the generated CSS for each of 38 login scenes and the rendered size and animation count for 22 holiday headers. Switching scenes clears the old animations before removing their host.

## Pre-release baseline

The browser suite runs [performance checks](../tests/performance.py) on every CI validation. The limits below count work in the installed plugin fixture. They apply independently of the runner’s CPU speed. A change to a limit should include a new measurement and explain the extra work.

| Scenario | Before | Historical result | Limit at the time |
| --- | ---: | ---: | ---: |
| Dashboard bypass, plugin resource requests | 0 | 0 | 0 |
| Animated Dashboard, plugin scripts | 3 | 3 | 3 |
| Animated Dashboard, decoded JavaScript | 96,533 bytes | 96,788 bytes | 104 KiB |
| 30 separate header brightness edits, login preview style reads | 30 | 0 | 0 |
| Same edits, login preview style writes | 240 | 0 | 0 |
| Same edits, login status replacements | 30 | 0 | 0 |
| 180 cached Apps badges, initial classifications | 360 | 180 | 180 |
| Same badges, observer registrations | 360 | 180 | 180 |
| 1,800 badge text changes in one task, observer callbacks | 1 | 1 | 1 |

The login preview skips unrelated edits before reading the current accent. Its background still updates after a dimming change or a tab visibility cycle. Apps reuses a single observer and a weak reference to each registered wrapper. A badge that leaves the page and changes while detached is checked again on insertion. The tests also verify the resulting status and the number of classifications after the text changes.

### Measurement details

The comparison used the two scripts from Dev commit `65f3877` and their replacements in the same local PHP fixture, Chromium 151.0.7922.34 with GPU acceleration disabled, Playwright 1.62.0 and a 1440 × 900 viewport. Three alternating pairs of runs changed brightness from 60 to 89 once per frame with the login preview open. Median cumulative synchronous event dispatch time fell from 103.9 ms to 9.1 ms. This measures the handler work only. Frame presentation, server latency and GPU work were outside the measurement.

In a separate Chromium check, replacing all 180 Apps cards ten times left the same 2,233 DOM nodes and 19 event listeners after forced garbage collection at the initial, fifth and tenth samples. Used JavaScript heap varied from 1.50 to 1.55 MB. These short fixture runs cannot establish long-term memory use on a live server.

## Historical comparison for 2026.12.24.17

Crimson Core now leaves meter width animation to Unraid. You can keep **Interactive effects** on. Glass cards use translucent gradients, with live blur reserved for menus, drawers and dialogs. The moving highlights in the headers use transforms. Floating particles move on a separate layer that ignores clicks.

### Local comparison

These are measurements of the plugin in a local browser fixture. The same host, Chromium version and inputs were used for each comparison. Smaller values indicate less delay or work.

| Test | .16 | .17 |
| --- | ---: | ---: |
| 16 Dashboard meters, time to settle | 735 ms | 413 ms |
| 32 meters, mean longest frame gap | 84 ms | 27 ms |
| 300-row page, style recalculation | 52 ms | 17 ms |
| Same page on Christmas Eve, style recalculation | 118 ms | 17 ms |
| 30 brightness inputs, renderer task time | 652 ms | 122 ms |
| CA beta with Glass surfaces and Glass cards, frame interval | 62 ms | 17 ms |
| CA beta with default surfaces and cards, frame interval | 17 ms | 17 ms |
| Idle Signal tower, renderer task time over 1.55 seconds | 68 ms | 2 ms |
| Idle Signal tower with Floating particles, same interval | 518 ms | 2 ms |
| Idle Red horizon, same interval | 61 ms | 2 ms |

The same 16-meter test took 412 ms on .13 and about 413 ms with Crimson Core disabled. Under .17 the fills followed native intermediate values and settled within a frame of Unraid. Replacing 400 rows in full was more variable. Two ten-run batches took median 45–48 ms on .17 and 53–62 ms on .16. Updating the numeric text in place took about 5–6 ms on either version. There was no growth in retained listener or DOM node counts after the .17 replacement runs.

### Method and limitations

The tests ran in headless Chromium 151 on Ubuntu 24.04 under WSL, at 1920 × 1080 with the Black theme. The PHP fixture used the Unraid 7.4.1 styles, jQuery 3.7.1 and the Dashboard's `alive()` helper for the meter tests. It did not access a running server. The store test used the styles shipped with CA 2026.12.24b and sample markup. Timing will vary with hardware, browser, GPU acceleration, installed plugins and page contents. Renderer task time excludes GPU work.

- The meter test alternated between 10% and 90% four times and measured median time to within 0.25 percentage points of the final reading. The stress test recorded two 90-frame runs with two bursts of 32 updates per run.
- Navigation used seven interleaved loads per configuration. Style work is the Chromium performance counter sampled 210 ms after load. The versioned local appearance script runs before the body, so a cold request can still affect navigation. These figures do not predict the network delay or the time to first visible content on a server.
- Settings and store tests used two runs of 30 animation frames each. The store scrolled 1,160 pixels across 180 cards. Idle tests used two 1.55-second samples after warmup. The Red horizon test was repeated after removing the grid's non-scaling stroke.

## Regression checks

Run `python3 scripts/check.py` as described in [the build instructions](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow). [Browser checks](../tests/performance.py) exercise the actual CSS transitions, artwork keyframes, preview scheduling and resource selection. They avoid timing thresholds that fluctuate with CI load. The [store checks](../tests/ca_store.py) cover stable and beta layouts. See [validation](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing) for optional local stylesheets and the live server checklist.

After editing CSS or JavaScript, run `python3 scripts/scenes.py` to refresh the content versions, both startup variants and the local animations. The startup variants share the preset table from `src/tokens.css` and the same controller. Keep the palette and artwork resolved before the body is parsed, including on a holiday. Avoid reading computed page styles or reinstalling the design stylesheet in input handlers.

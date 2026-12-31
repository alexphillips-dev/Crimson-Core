# Performance checks

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance)

## Measure Docker and VMs (Dev)

Go to **Settings → User Utilities → Crimson Core (Theme) → Advanced**. Save any pending edits. Under **Page load timing**, choose **Measure Docker** or **Measure VMs**. Keep the tab visible until the result appears above the list. Use **Return to Crimson Core** to review it in Advanced.

Measurements follow the active schedule, browser appearance and device overrides. Keep those settings unchanged during a comparison. Changing them can interrupt a run or mark previous samples as historical. Diagnostic downloads exclude historical samples. Repeat the measurement with the current settings if a result is missing.

### Compare native and themed visits

Choose **Compare Docker** or **Compare VMs** in Advanced. Save or discard pending edits first. Keep this tab visible for six visits to the chosen page. Crimson Core runs three pairs in the order Native/Themed, Themed/Native, Native/Themed. Each Native visit omits Crimson Core styling, artwork and integrations. The measuring scripts and other installed plugins stay active. No preference changes are made.

For a repeatable server comparison, run the same comparison three times. Download each result before starting the next one. This gives nine pairs. Keep the tab in front, the same folders open, and the same listing height and Basic or Advanced view throughout. Compare different layouts in separate batches. Save a fresh diagnostics download after the last run.

The result opens automatically in Advanced. Each column shows the median of three visits. Change is the themed median minus the native median in milliseconds and as a percentage of the native median. A negative change means less time with the theme. A dash indicates missing data or an undefined percentage when the native time was zero. Normal browser caching stays enabled. Avoid other activity in the tab during the comparison.

The grade uses the percentage change in **List frame at**. These thresholds help prioritize investigation. Three pairs can still be affected by other activity on the server or browser.

| Grade | Change from native |
| --- | --- |
| Good | Faster, unchanged or up to 5% slower |
| Review | More than 5% and up to 10% slower |
| High overhead | More than 10% slower |
| Ungraded | Zero native list frame time, missing row or folder counts, or changes in the reported workload, Docker orphan image count or listing height. Repeat with the same list and folders open. |

**Largest increase** compares four separate intervals from navigation to the measured list frame. These cover time before the list request, the request through download completion, processing, and frame wait. Each interval is measured per visit before taking medians. Independent medians can differ from the total when summed. Folder creation, long tasks and forced layout can overlap those intervals, so they appear separately for context. The grade and phase summary are calculated locally from the samples. The report distinguishes orphan images from container rows.

**Download Docker results** or **Download VMs results** exports only that comparison with its six samples, medians, versions and browser family. **Download diagnostics** includes both comparisons, the single measurements and the usual health report. Each visit records its capture time, diagnostic format, plugin channel and version, Unraid version and a limited set of performance options. Results from a different setup stay in this tab’s session storage as historical data and are excluded from current grades and downloads. Run a new comparison after changing versions or performance settings. **Clear timings** removes both types. Cancel, switch tabs or leave a measurement page to stop. An interrupted comparison preserves the last complete result. If the page hook or required theme files need repair, the measurement controls stay hidden until the installation is usable again.

### Read a single measurement

Use **List frame at** for elapsed time from navigation to the second animation frame after native rows appear in the DOM. This estimates when the list is visible. A browser can still be painting, loading icons or arranging folders. Times marked **at** share the navigation clock. Avoid adding overlapping timings.

| Measurement | How to read it |
| --- | --- |
| DNS, connect, TLS, page requested at | Connection preparation. TLS is included in connect. A reused connection can show zero. |
| Page wait, page first byte at, HTML download | Wait from sending the request to the first byte includes both server and network time. Download ends at the last HTML byte. |
| HTML bytes | Transfer size includes response overhead. Encoded and decoded sizes refer to the HTML body before and after decompression. |
| Interactive at, DOMContentLoaded at | Document readiness milestones. HTML to interactive measures time between document download completion and DOM interactive. |
| First paint, first contentful paint | When supported, the browser's first paint and first contentful paint anywhere on the page. |
| List requested at, list request setup, list wait | Start of the native fetch, time until it is sent (including browser queueing), then time to the first byte. Some browsers hide the send time. |
| Download, processing, frame wait | Receiving the list, time from its last byte to observed row insertion, then the interval to the measured frame. Loading placeholders do not count as results. The header and timing controller share the same checks for native rows, empty lists and Docker lists containing only orphan images. Native code, plugins and scheduling can all contribute. |
| Listing height, rows, folders | Counts include members in collapsed folders and distinguish nested folders, visible rows and collapsed rows. Other hidden or filtered rows may be in neither subset. Folder headers, preview copies and VM detail rows are excluded from the member total. |
| Folder creation | The interval between FolderView pre- and post-creation events, when available. The next two animation frames estimate the wait after creation. Nested work can continue after the event. |
| Long tasks and blocking | Tasks over 50 ms and total time beyond 50 ms per task. Up to 32 individual tasks show their start and duration. Phase 0 starts before list download completion, 1 during processing, 2 after observed row insertion. These timings span the whole page and cannot identify the responsible plugin. |
| PHP theme hook | Time spent inside the Crimson Core page hook. Configuration, conflict scan, asset checks and appearance are parts of that time. Both comparison modes run the safety checks. Native skips the appearance step. |
| Initial appearance and companion setup | Browser time to apply the initial design and initialize integrations. Calendar work is included in initial appearance. Fields ending in `Us` in the export use microseconds. The panel displays milliseconds. |
| Long animation frames | When supported, the browser reports script time grouped by source and phase, including forced style and layout. These samples cover only work the browser can attribute within long frames. They can overlap long tasks. A missing field means the measurement is unavailable. |
| Resources | Counts, transferred bytes and slowest duration by plugin group and type, sorted by slowest type first. FolderView Pro and Docker Folders appear as separate providers when detected. Cache hits use delivery and size hints. Browser restrictions may hide sizes or timings. |
| Live header at | Time to the first animated header mount when eligible. A static banner can appear earlier. |

The list frame time stays fixed while the observer waits up to 1.5 seconds for a folder frame. A single run can wait up to 500 ms longer for an eligible animation. Comparisons allow an equal 500 ms after the list or folder measurement in both modes. The report records when observation ended. These extra intervals affect resource and task counts, and do not extend the recorded list frame time.

If processing dominates with **Fixed** enabled, compare the same list using **Settings → Display Settings → Listing height → Automatic**. Unraid measures individual cells in Fixed mode. Crimson Core only reads this preference. Keep the container count and other plugins the same, then repeat the measurement to compare a first visit with a cached one.

Each visit observes the existing list request once and stops if the tab is hidden or after 30 seconds. Ordinary visits skip both measuring scripts. Timing exports keep numeric measurements and predefined labels for pages, groups and resource types. Row names, request URLs, response contents and event payloads stay out of the report.

### Docker and FolderView Plus benchmarks

- The WebGUI loads shared styles and the styles for the active page. With Holidays enabled, ordinary days use the small startup script. The full calendar loads on holiday dates, the day before, in Settings and for scheduled themes. A tab left open can load it at the next server midnight. The WebGUI preloads the holiday panoramas when a scene is scheduled today or tomorrow. Otherwise, opening the Holidays editor or reaching a holiday in an open tab requests the artwork on demand.
- The static header appears immediately. On Docker and VMs the animation and optional companion notification wait for the folder event or up to 1.2 seconds after native rows, then two frames. A three-second fallback covers an unavailable list or missing event. Narrow screens and reduced motion keep the static image.
- The build compacts the editor stylesheet from `scripts/settings.css` with `scripts/scenes.py`. Uploaded fonts and page backgrounds load through authenticated requests when used. Only Settings lists the font library. Gallery previews request custom fonts as cards approach the visible area. Other pages include font declarations only for the selected and scheduled looks.
- CSS and JavaScript URLs use content hashes. The animation loader reuses cached illustrations and verifies their integrity before mounting them. A browser with caching disabled can transfer both the static and animated copies.
- The Dashboard loads a deferred adapter for the native CPU and network charts, fan readings and optional Disk Location bay colors. Unraid retains sampling and redraw control. The adapter restores original chart options on deactivation. Docker and VM lists load neither this script nor the editor and system log styles.
- The startup script budgets are 18 KiB for the small controller and 40 KiB for the full controller. Deferred scenes have a separate 15 KiB limit. Chromium traces style, layout and paint for 100 Docker rows with reduced motion, the technical grid, topography and high-contrast circuits.
- Local Chromium tests exercise 25, 50, 100 and 200 rows with Automatic and Fixed height, cold and warm caches. They compare startup, switch creation, column sizing, processing and rendering against the same fixture with the theme bypassed. The cache-enabled test checks for duplicate transfers and requires zero theme transfers on repeat navigation.
- In five paired Chrome 159 runs using FolderView Plus production scripts with simulated APIs, 100 members and 24 folders including six nested, median style recalculation dropped from 196.8 to 156.6 ms for Docker and 131.0 to 105.3 ms for VMs against Dev 2026.12.26.05. The checks cover navigation, folder membership, post-insertion time, long tasks and style work during expansion. Results vary with the host.

### Docker and VM regression checks

Set `CC_FV_CYCLES=5` for five expand and collapse cycles per visit. Each cycle opens a parent and nested folder and closes them in reverse order. The benchmark measures the synchronous event handler separately from the interval through the second browser frame. Style and layout totals include a further 100 ms for delayed column updates. The benchmark also verifies that Plus can measure the selected font, existing switches survive the toggles and disabling the integration releases the label styling. A load comparison alone does not exercise these interactions.

The Plus benchmark includes 51 members in 24 collapsed folders with seven nested folders. It also runs 100 members in 24 folders with six nested. The smaller workload uses Automatic listing height, Obsidian, Relay, Monospace, Terminal, Technical grid and Holidays on an ordinary date. The benchmark uses simulated host services and the production Plus scripts. It exercises nested expansion and collapse, membership, native switch state and a single theme notification. The [FolderView compatibility guide](FOLDERVIEW.md) covers legacy tests.

Use these optional controls with the commands below.

- Run `python3 -B tests/list_benchmark.py --matrix` for nine pairs per combination of collapsed, mixed and expanded folders on Basic Docker, Advanced Docker and VMs. The synthetic fixture uses 53 members in 24 folders with seven nested. It checks member counts and timing boundaries. Read the response-to-frame target separately from navigation time, since one extra frame can exceed 5% on a short fixture.
- Set `CC_FV_MOVES=1` for a separate Plus run with timing probes in the temporary browser responses. It measures moving native members into storage and applying the hierarchy. Docker applies nesting after its creation event. VMs order nested folders before theirs. These probes depend on the provider source and deliberately fail if the expected operations change. Leave the flag unset for the main timing comparison.
- Set `CC_FV_SCENARIO=51`, `53` or `100` to select a workload. Set `CC_FV_BASELINE` to the previous trusted build’s extracted `src` directory for byte comparisons of collapsed and expanded table screenshots.
- Set `CC_FV_PROFILE=1` for a separate Chromium selector trace and rotated tests that omit one stylesheet at a time. `Archives/Reports/styles-<page>-<members>.json` holds aggregate selector statistics and per-visit measurements. Trace overhead affects selector timings. Use the untraced runs for page comparisons.
- Add `--profile-widgets 9` to the native Docker command with all three local paths. It compares normal refreshes against delaying list colors and shadows or removing the horizontal scroll cue. It checks row geometry, tooltip and switch creation, and expanding and collapsing the native mapping text. These experiments run only on loopback.
- The native widget test accepts `--focus` for 51 rows or `--stress` to add 60,000 unrelated hidden elements. The stress workload tests whether each widget mutation triggers expensive whole-document checks. Its duration does not predict a live server’s page time.
- The Settings dialog selectors belong in the editor stylesheet. Alternating-row selectors are only needed when stripes are enabled or can be toggled without navigation. Native controls and folder placement stay with Unraid and the installed folder plugin.

### Earlier baseline and reproduction commands

On a local Chrome 159 fixture at 1920 × 911, the median time to build 100 Docker rows and controls went from 2,195 ms with the previous integration CSS to 226 ms with the scoped rules. Style recalculation fell from 2,001 ms to 77 ms. The comparison used Unraid 7.4.1 row markup, native autostart switches and readmore, Obsidian, the Relay header and grid. Five timed runs followed a warmup. This excludes the server request.

The separate FolderView Plus test ran the runtime from `1ee178d7c` with simulated APIs, 100 entries, 10 folders including two nested folders and native switch widgets. The median of five navigation-to-ready samples fell from 2,302 to 799 ms on Docker and from 1,738 to 552 ms on VMs compared with Crimson Core `291cb70`. Each run also checks membership and expand/collapse. Times depend on the host, browser and workload.

- Run `python3 -B tests/docker_performance.py` for the offline regression test. It times per-row switch layout against the same browser with Crimson Core bypassed. For the native widget mode supply trusted local files with `--plugins /path/to/emhttp/plugins --jquery /path/to/jquery.js --jquery-ui /path/to/jquery-ui.js`.
- Run `python3 -B tests/page_timing.py` and `python3 -B tests/comparison.py` for page routing, timing, paired navigation, cancellation, median and privacy checks.
- With an adjacent trusted FolderView Plus checkout and its Playwright dependencies installed, run `node tests/folderview_perf.mjs "../FolderView Plus"`. Set `CC_BROWSER_CHANNEL=chrome` to use installed Chrome. This optional test runs both production scripts with simulated services.

## Dev stabilization measurements

We compared Main 2026.12.26.01 with Dev 2026.12.27.07 in headless Chromium 161 on WSL. Both ran against the local PHP fixture at 1440 × 900 with holiday overrides off. Docker and VMs each had 100 sample rows. These results cover the browser workload. Server response time, actual folder creation and hardware power draw need separate live checks.

| View | Active browser CPU, Main → Dev | Active GPU process CPU, Main → Dev | Idle browser CPU, Dev |
| --- | ---: | ---: | ---: |
| Dashboard | 21.93% → 13.29% | 18.61% → 9.97% | 0.00% |
| Sign-in | 417.98% → 6.64% | 25.92% → 4.65% | 0.66% |
| Docker | 21.26% → 14.61% | 17.94% → 11.96% | 0.00% |
| VMs | 19.95% → 17.27% | 17.28% → 13.95% | 0.00% |

Each cell uses the median of three 1.5-second samples. Browser CPU includes all Chromium processes. One fully busy logical core counts as 100%. Chromium used SwiftShader software rendering, so the GPU process column measures CPU time and cannot establish physical GPU utilization. The login scene showed the largest change, with about 54 style recalculations per second on Main and zero in the Dev active sample.

Dev used Adaptive motion and the default 60-second timeout for Dashboard and sign-in. The Docker and VM checks used a 30-second timeout. After pausing, all four views had zero running document animations, median GPU process CPU of 0% and no measured layouts or style recalculations. Main lacks this idle setting.

| Warm view | First paint, Main → Dev | DOMContentLoaded end, Main → Dev | Theme resources, Main → Dev | Decoded bytes, Main → Dev |
| --- | ---: | ---: | ---: | ---: |
| Dashboard | 32 → 36 ms | 12.6 → 17.9 ms | 10 → 13 | 160,732 → 152,184 |
| Docker | 36 → 32 ms | 14.2 → 15.2 ms | 10 → 11 | 160,732 → 139,557 |
| VMs | 36 → 36 ms | 12.6 → 14.7 ms | 10 → 12 | 160,732 → 141,406 |

Startup values are medians of seven visits after one warm-up per view. All sampled warm medians showed zero theme bytes transferred. Dev loaded more individual resources and fewer decoded bytes. DOMContentLoaded took 1.0 to 5.3 ms longer. Paint results were mixed, and other tests ran concurrently. Use the six-visit comparison on the target server before drawing conclusions about real list loading.

## Theme performance and effects

Choose **Lightweight** under **Performance** to turn off animated illustrations, particles, background movement, login movement and interactive effects. **Balanced** uses Subtle intensity and **Maximum** uses Dynamic intensity. The switches remain editable. The operating system's motion preference still applies. For a single browser, enable **Static** under **This browser only** and select **Apply locally**.

### Artwork frame rate (Dev)

Choose **Performance → Artwork frame rate** to adjust decorative motion independently of animation speed and the idle timeout. This setting leaves list refreshes, charts, native controls and other plugins alone.

| Effects preset | Frame rate | What changes |
| --- | --- | --- |
| Balanced | Adaptive | Subtle motion. Targets 30 fps for the header, or 15 fps on large or high-density displays. |
| Lightweight | 15 fps if re-enabled | Turns off motion, particles and interactive effects. Individual options can be switched back on. |
| Maximum | Display rate | Dynamic motion and uncapped header timelines. |

Adaptive switches to 15 fps at a viewport width of 2560 CSS pixels, a height of 1440 CSS pixels or a pixel ratio of 2 or higher. This includes many high-density laptops. It adjusts when the window moves or resizes. Ambient effects, uploaded header movement and header particles target 15 fps in Adaptive. At 15 fps some repeated particle layers become static or use a single pass. The illustrations stay at full resolution.

Choose **15 fps** or **30 fps** for a fixed target. Browsers decide when to present frames, so actual rates vary. **Login screen → Login frame rate** controls sign-in motion separately. Upgrades start on **Follow WebGUI**. New installations use Adaptive.

| Login setting | Motion on built-in and holiday artwork |
|---|---|
| Still | All motion stops. |
| Subtle | Environmental details and particles only, capped at 15 fps. |
| Cinematic | Normal scene timing with lights, reflections and occasional events. |
| Dynamic and Maximum | Faster animation cycles, including more frequent events. |

The 15 fps option omits extra reflections and occasional events. Phones up to 780 CSS pixels wide also skip those two layers. Switch off any layer separately. Display rate adds the illustration’s internal timelines unless intensity is Still or Subtle. The layer switches control the additional effects. Uploaded images keep their own pan option. The device’s reduced motion preference, **Reduce motion**, and turning off **Animate background** override both regular and holiday effects.

New installations and existing Balanced settings use Adaptive. Older Maximum and Custom settings keep Display rate. Changing the rate directly switches the preset label to Custom and preserves other controls. Saved looks, shared profiles and schedules carry the rate. Reload other open pages after saving.

### Measuring resource use

With animation active, the following measurements compare Dev 2026.12.26.13 with Adaptive in Dev 2026.12.27.01. These percentages measure the Windows 3D engine for Chrome's GPU process. Each value is the median of three three-second samples after warmup, using Chrome 159 on an RTX 3090 and local sample pages. The control and candidate ran in separate batches. GPU clocks, other plugins and live data can change the results. These readings do not measure electrical power or the server's GPU.

| Surface | Viewport | Previous | Adaptive |
| --- | --- | ---: | ---: |
| Dashboard | 1440 × 900 | 10.10% | 1.78% |
| Login | 1440 × 900 | 12.79% | 2.21% |
| Login preview | 1440 × 900 | 11.12% | 3.88% |
| Deep Orbit header | 3440 × 1440 | 8.06% | 1.05% |
| Dashboard | 3840 × 2160 | 7.98% | 1.03% |
| Login | 3840 × 2160 | 21.67% | 1.29% |

The automated Dashboard check limits decoded JavaScript to **64 KiB**. In an earlier local Chromium comparison with build `39e6e39`, decoded script size dropped from 96,788 to 56,575 bytes. The cold plugin resource transfer rose from 154,465 to 161,243 bytes, including styles and art. These are different measures. The default Dashboard skips optional stylesheets, and animated panoramas load on demand.

Run `python3 -B tests/workloads.py` to record cold and repeat loads, first theme, frame intervals, settings edits, task time and listener and DOM counts after four cycles of adding and removing 500 synthetic Docker rows. Use `--gpu` to leave backend selection to Chromium. Timing samples from the local PHP fixture do not measure physical GPU performance, network latency or live Unraid responsiveness.

### Foreground idle measurements

Run `python3 -B tests/idle.py --channel chrome --seconds 5 --repeats 3` from the repository root with the browser test dependencies installed. Omit the channel to use Playwright Chromium. Use `--cases native static dashboard relay rain dust` to compare header and background costs or `--cases apps settings gallery login-preview login-gallery login login-static` to inspect other pages. The local login fixture loads the compiled stylesheet and a sample form. It never submits credentials.

The test reports medians after a one-second warmup per visit. CPU percentages use one logical core as 100%. Browser CPU includes the GPU process. GPU process CPU measures driver and browser work on the processor. To measure graphics hardware separately, sample the graphics engine for the browser GPU process with an operating system performance counter. The renderer busy percentage covers main-thread tasks only. Layout and style counts are per second. Post-collection JavaScript heap, node and listener changes describe the sampled interval. Use the repeated workload checks for retention across navigations.

Compare active artwork with `--motion-rate auto` and `--motion-rate full`, then try `--viewport 3840 2160` to exercise the large-screen threshold. Repeat with `--warmup 65 --repeats 1 --cases dashboard rain login-preview` to sample after the default WebGUI pause. Use `--warmup 305 --repeats 1 --cases login` for the default login delay. Each case opens a new page and waits the full warmup. Keep input away from that window. For a hardware comparison, use the same GPU, browser, viewport, power mode and sample length.

**Performance → Pause motion when idle** controls the visible header, background effects and login preview. The default is one minute, including for existing installations. Select 30 seconds, 5 minutes, 15 minutes or Never to change it. A single timer checks elapsed time since keyboard, pointer, touch or wheel input. List refreshes and scheduled updates do not count as activity. Returning to the tab restarts the delay. Hidden tabs, reduced motion and open galleries keep their independent motion limits. Presets, shared profiles and schedules leave the delay unchanged.

**Login screen → Pause login motion when idle** uses a CSS delay from page load. Fresh installations use five minutes. Upgrades follow the WebGUI delay until changed. A click or tap restarts the delay. The illustration switches to its still variant, particles disappear and uploaded images stop panning. No input handlers or extra scripts run on the sign-in page. The login preview also switches to still artwork when the gallery covers it.

### Regression limits

Run `python3 -B tests/workloads.py --cycles 8` for a longer comparison. Chromium measures uncached plugin transfers including response overhead, decoded CSS and JavaScript, and whole-page nodes and listeners after garbage collection.

| Route | Transfer | CSS | JavaScript | Nodes | Listeners |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dashboard | 176 KiB | 80 KiB | 64 KiB | 2,600 | 40 |
| Apps | 208 KiB | 112 KiB | 64 KiB | 2,600 | 40 |
| Settings | 296 KiB | 136 KiB | 120 KiB | 8,500 | 380 |

After warm-up, each workload allows growth of up to 120 nodes, three listeners, one document and 384 KiB of JavaScript heap. An eight-round local run covered 24 navigations, 80 preset changes, 128 scene switches and 2,400 catalog cards. Listener and document counts finished at their warm values. A longer session on a real server can behave differently.

The 16 header scenes share layers and reuse repeated SVG scenery. The suite limits their combined unique layer downloads to 160 KiB. It also checks the generated CSS for each of 73 login scenes and the rendered size and animation count for 57 holiday headers. Switching scenes clears the old animations before removing their host.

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

Edit `scripts/settings.js` for the Settings editor and `scripts/profiles.js` for profiles and uploads. The build strips indentation and standalone comments for the installed script and offline preview. After editing CSS or JavaScript, run `python3 scripts/scenes.py` to refresh the content versions, both startup variants and the local animations. The startup variants share the preset table from `src/tokens.css` and the same controller. Keep the palette and artwork resolved before the body is parsed, including on a holiday. Avoid reading computed page styles or reinstalling the design stylesheet in input handlers.

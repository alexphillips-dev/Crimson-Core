// Optional, local-only test. Run with PHP and the FolderView Plus checkout's Playwright installation:
// node tests/folderview_perf.mjs "../FolderView Plus" [Crimson Core source directory] [measured runs]
// CC_FV_SCENARIO=51, 53 or 100 selects one workload. Set CC_FV_BASELINE to an
// earlier trusted src directory to compare the collapsed and expanded table images.
// CC_FV_STRICT=1 enforces the local forced-layout and blocking budgets.
// CC_FV_MOVES=1 instruments storage and nesting in the disposable Plus responses.
// Use a separate run because the probes themselves add timing overhead.
// CC_FV_CYCLES=5 repeats the parent and nested toggles within each visit.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const project = fileURLToPath(new URL('..', import.meta.url));
const fv = path.resolve(process.argv[2] || path.join(project, '../FolderView Plus'));
const source = path.resolve(process.argv[3] || path.join(project, 'src'));
const runs = Number(process.argv[4] || 5);
assert(Number.isInteger(runs) && runs > 0);
const profileMoves = process.env.CC_FV_MOVES === '1';
const cycles = Number(process.env.CC_FV_CYCLES || 1);
assert(Number.isSafeInteger(cycles) && cycles > 0, 'CC_FV_CYCLES must be a positive integer');
const { chromium } = createRequire(path.join(fv, 'package.json'))('playwright');
const load = name => import(pathToFileURL(path.join(fv, name)));
const { createProductionPerfFixture, runtimeFixtureReady, readRuntimeFixture, exerciseRuntimeFixture } =
    await load('scripts/lib/production-perf-fixture.mjs');
const { checkDockerMembership, median } = await load('scripts/lib/production-perf-metrics.mjs');
const { nativeSwitchHost, nativeSwitchSource, nativeSwitchCss } = await load('tests/browser/helpers/docker-native-switch.mjs');
const scenarios = [
    { folders: 24, nestedFolders: 7, members: 51 },
    { folders: 24, nestedFolders: 7, members: 53 },
    { folders: 24, nestedFolders: 6, members: 100 }
].filter(s => !process.env.CC_FV_SCENARIO || String(s.members) === process.env.CC_FV_SCENARIO);
assert(scenarios.length, 'Expected CC_FV_SCENARIO=51, 53 or 100');
// The production fixture already uses the real FolderView scripts. Run the
// installed counter on its actual DOM, outside the timed part of each sample.
const counter = fs.readFileSync(path.join(project, 'src/timing.js'), 'utf8')
    .match(/^  function listResult\([\s\S]*?^  function countRows\(list, docker\) \{[\s\S]*?^  \}/m)?.[0];
assert(counter, 'Expected the installed row counter');
const reports = path.join(project, 'Archives/Reports');
fs.mkdirSync(reports, { recursive: true });
const root = fs.mkdtempSync(path.join(reports, 'fv-theme-'));
const prefix = '/plugins/crimson-core/';

function prepare(name, sourceDir) {
    const docroot = path.join(root, name);
    const plugin = path.resolve(docroot, prefix.slice(1));
    fs.cpSync(sourceDir, plugin, { recursive: true });
    const theme = path.join(plugin, 'lib/Theme.php');
    const raw = fs.readFileSync(theme, 'utf8');
    const config = docroot.replaceAll('\\', '/').replaceAll("'", "\\'");
    // Freeze the server date in this disposable plugin. The holiday feature
    // is enabled, but a seasonal override must not change the reference art.
    const marker = '$now ??= new \\DateTimeImmutable();';
    // The recovery module owns DIRECTORY in recent builds. Continue to
    // support previous Theme.php-only baselines without touching either source.
    const directory = "'/boot/config/plugins/crimson-core'";
    const owner = raw.includes(directory) ? theme : path.join(plugin, 'lib/Recovery.php');
    const code = fs.readFileSync(owner, 'utf8');
    assert(code.includes(directory) && raw.includes(marker));
    fs.writeFileSync(owner, code.replace(directory, () => "'" + config + "'"));
    fs.writeFileSync(theme, fs.readFileSync(theme, 'utf8').replace(marker, "$now ??= new \\DateTimeImmutable('2026-12-26 12:00:00');"));
    return { docroot, plugin };
}

// Use the actual Buttons hook with a disposable configuration and no live Unraid data.
function head(surface, mode, docroot, scenario) {
    const code = String.raw`
        $docroot = $argv[1];
        $plugin = $docroot . '/plugins/crimson-core';
        require_once $plugin . '/lib/Theme.php';
        $myPage = ['name' => $argv[2]];
        if ($argv[3] === 'bypass') $_GET['crimson-core'] = 'off';
        $button = ['name' => 'CrimsonCoreHook'];
        $settings = array_replace(\CrimsonCore\DEFAULTS, [
            'palette' => 'obsidian', 'art' => $argv[4] === '53' ? 'ghost' : 'relay', 'ambient' => 'grid',
            'integration' => true, 'linkfv' => true, 'holidays' => $argv[4] !== '100',
            'surface' => $argv[4] !== '100' ? 'terminal' : 'classic', 'font' => 'mono',
            'animated' => true, 'particles' => true, 'stripes' => false, 'contrast' => false,
            'compact' => false, 'reduce' => false, 'loginArt' => 'relay'
        ]);
        file_put_contents($docroot . '/settings.json', json_encode($settings));
        eval('?>' . preg_split('/\R---\R/', file_get_contents($plugin . '/CrimsonCoreHook.page'), 2)[1]);
    `;
    const html = execFileSync('php', ['-r', code, docroot, surface === 'docker' ? 'Docker' : 'VMs',
        mode, String(scenario.members)], { encoding: 'utf8' });
    if (mode === 'bypass') assert.equal(html.trim(), '');
    else assert.match(html, /integration\.css/);
    assert.doesNotMatch(html, /(?:ports\.js|apps\.css)/);
    return html.trim();
}

// Keep selector instrumentation out of the normal benchmark. Chromium's
// matcher timings include instrumentation cost. Retain only selector totals.
async function traceSelectors(cdp) {
    const selectors = new Map();
    cdp.on('Tracing.dataCollected', ({ value }) => {
        for (const event of value) {
            if (event.name !== 'SelectorStats') continue;
            for (const row of event.args.selector_stats?.selector_timings || []) {
                if (row.style_sheet_id === 'ua-style-sheet') continue;
                const entry = selectors.get(row.selector) || { us: 0, attempts: 0, hits: 0 };
                entry.us += row['elapsed (us)'];
                entry.attempts += row.match_attempts;
                entry.hits += row.match_count;
                selectors.set(row.selector, entry);
            }
        }
    });
    await cdp.send('Tracing.start', {
        categories: 'blink,devtools.timeline,disabled-by-default-blink.debug,selector_stats',
        transferMode: 'ReportEvents'
    });
    return async () => {
        const end = new Promise(resolve => cdp.once('Tracing.tracingComplete', resolve));
        await cdp.send('Tracing.end');
        await end;
        assert(selectors.size, 'Chromium did not return selector timings');
        return [...selectors.entries()].sort((a, b) => b[1].us - a[1].us);
    };
}

async function sample(browser, origin, surface, html, plugin, scenario, fixture, snapshots, probe) {
    const context = await browser.newContext({ viewport: { width: 1920, height: 911 }, serviceWorkers: 'block' });
    try {
        const page = await context.newPage();
        const errors = [];
        const themeAssets = new Set();
        page.on('pageerror', error => errors.push(error.message));
        page.on('response', res => { if (!res.ok()) errors.push(res.status() + ' ' + new URL(res.url()).pathname); });
        await page.route('**/*', async route => {
            const url = new URL(route.request().url());
            if (url.origin !== origin) {
                errors.push('Unexpected external request');
                return route.abort();
            }
            if (url.pathname.startsWith(prefix)) {
                if (!html) errors.push('Unexpected theme request in bypass mode');
                const resource = route.request().resourceType() + ' ' + url.pathname;
                if (themeAssets.has(resource)) errors.push('Duplicate theme request ' + resource);
                themeAssets.add(resource);
                const file = path.resolve(plugin, url.pathname.slice(prefix.length));
                assert(file.startsWith(plugin + path.sep));
                if (probe?.omit === path.basename(file)) {
                    probe.skipped = true;
                    return route.fulfill({ contentType: 'text/css', body: '' });
                }
                return route.fulfill({ path: file });
            }
            const host = url.pathname;
            const events = host === '/plugins/folderview.plus/scripts/include/customEvents.js';
            const moves = profileMoves && host === '/plugins/folderview.plus/scripts/' + surface + '.js';
            if (!moves && !events && !['/' + surface, '/fixture-host.js', '/production-runtime-host.js'].includes(host)) return route.continue();
            const response = await route.fetch();
            let body = await response.text();
            if (moves) {
                const docker = surface === 'docker';
                const storage = docker ? /\$storage\.append\(\s*\$containerTR\.addClass[^;]+;/ :
                    /storage\.appendChild\(vmRowNode\);\s*detailRows\.forEach\([\s\S]*?\n\s*\}\);/;
                const nesting = docker ? /dockerFolderHierarchy = buildFolderHierarchy\(globalFolders\);\s*applyNestedFolderHierarchy\(\);/ :
                    /orderVmNestedFolderRows\(foldersDone\);/;
                for (const [name, pattern] of [['storage', storage], ['nesting', nesting]]) {
                    assert.match(body, pattern, 'Update the Plus fixture probe for ' + name);
                    body = body.replace(pattern, `{const t = performance.now(); $& window.fixtureMoves.${name} += performance.now() - t; window.fixtureMoves.${name}Count++;}`);
                }
            } else if (events) {
                for (const edge of ['pre', 'post']) {
                    body += `\nfolderEvents.addEventListener('${surface}-${edge}-folders-creation', () => performance.mark('fixture-${edge}'), {once:true});`;
                }
                body += `\nfolderEvents.addEventListener('${surface}-post-folders-creation', () =>
                    requestAnimationFrame(() => requestAnimationFrame(() => performance.mark('fixture-folder-frame'))), {once:true});`;
            } else if (host === '/' + surface) {
                if (scenario.members !== 100) body = body.replace('"unraidVersion":"7.2.0"', '"unraidVersion":"7.4.1"');
                body = body.replace('</head>', '<style>' + nativeSwitchCss + '</style>' + html + '</head>');
            } else if (host === '/fixture-host.js') {
                body = surface === 'docker' ? nativeSwitchHost(body)
                    .replace("jQuery('#docker_list').html(nativeRows);",
                        "performance.mark('fixture-start'); $& performance.mark('fixture-inserted');")
                    .replace("jQuery('.autostart').switchButton({ labels_placement: 'right' });",
                        "$& performance.mark('fixture-switches');") : body + '\n' + nativeSwitchSource;
            } else {
                body = body.replace(/^.*innerHTML = rows;/m,
                    "performance.mark('fixture-start'); $& performance.mark('fixture-inserted'); " +
                    "jQuery('#kvm_list .autostart').switchButton({labels_placement:'right'}); performance.mark('fixture-switches');");
            }
            return route.fulfill({ response, body });
        });
        const cdp = await context.newCDPSession(page);
        await cdp.send('Performance.enable');
        await page.addInitScript(() => {
            window.fixtureLongTasks = [];
            window.fixtureLongFrames = [];
            window.fixtureThemeChanges = 0;
            window.fixtureMoves = { storage: 0, nesting: 0, storageCount: 0, nestingCount: 0 };
            window.addEventListener('folderviewplus:theme-change', () => window.fixtureThemeChanges++);
            new PerformanceObserver(batch => window.fixtureLongTasks.push(...batch.getEntries()))
                .observe({type: 'longtask', buffered: true});
            new PerformanceObserver(batch => window.fixtureLongFrames.push(...batch.getEntries()))
                .observe({type: 'long-animation-frame', buffered: true});
        });
        const stopTrace = probe?.trace && await traceSelectors(cdp);
        await page.goto(origin + '/' + surface);
        const vm = surface === 'vm';
        if (vm) await page.waitForFunction(runtimeFixtureReady, fixture.expected.vm);
        else await page.waitForFunction(count => window.FolderViewPlusI18n?.snapshot().initialized &&
            document.querySelectorAll('#docker_list tr.folder').length === count, scenario.folders);
        const timing = await page.evaluate(async () => {
            const ready = performance.now();
            const nav = performance.getEntriesByType('navigation')[0];
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            const frame = performance.now();
            const mark = key => performance.getEntriesByName('fixture-' + key)[0]?.startTime;
            const inserted = mark('inserted');
            return { dom: nav.domContentLoadedEventEnd, ready, frame, inserted, insertRows: inserted - mark('start'),
                switches: mark('switches') - inserted, folderBuild: mark('post') - mark('pre'), postInsertion: frame - inserted };
        });
        assert(timing.inserted > 0 && timing.inserted <= timing.ready, 'Missing native row insertion');
        assert(timing.insertRows >= 0 && timing.switches > 0 && timing.folderBuild > 0, JSON.stringify(timing));
        await page.waitForTimeout(500);
        const { metrics } = await cdp.send('Performance.getMetrics');
        const duration = key => metrics.find(m => m.name === key).value * 1000;
        // Allow the observer to flush, but exclude tasks after the ready frame.
        const busy = await page.evaluate(frame => {
            const tasks = window.fixtureLongTasks.filter(t => t.startTime < frame)
                .map(t => Math.min(t.duration, frame - t.startTime));
            const frames = window.fixtureLongFrames.filter(entry => entry.startTime < frame);
            // Count full script attributions only when they end before our cutoff.
            const forcedLayout = frames.flatMap(entry => entry.scripts)
                .filter(script => script.startTime + script.duration <= frame)
                .reduce((sum, script) => sum + script.forcedStyleAndLayoutDuration, 0);
            return { longest: Math.max(0, ...tasks), blocking: tasks.reduce((n, ms) => n + Math.max(0, ms - 50), 0),
                forcedLayout, longestFrame: Math.max(0, ...frames.map(entry => Math.min(entry.duration, frame - entry.startTime))) };
        }, timing.frame);
        const stats = { ...timing, ...busy, style: duration('RecalcStyleDuration'), layout: duration('LayoutDuration') };
        stats.folderFrame = await page.evaluate(() => performance.getEntriesByName('fixture-folder-frame')[0].startTime
            - performance.getEntriesByName('fixture-post')[0].startTime);
        if (profileMoves) {
            const moves = await page.evaluate(() => window.fixtureMoves);
            assert.equal(moves.storageCount, scenario.members, 'Missed a folder storage operation');
            assert.equal(moves.nestingCount, 1, 'Expected one hierarchy pass');
            Object.assign(stats, moves);
        }
        if (probe) {
            if (probe.omit) assert(probe.skipped, 'Expected stylesheet ' + probe.omit);
            assert.deepEqual(errors, []);
            if (stopTrace) return await stopTrace();
            return stats;
        }
        assert.equal(await page.locator('html').getAttribute('data-fvplus-theme-name'), html ? 'Crimson Core' : null);
        assert.equal(await page.locator('html').getAttribute('data-crimson-core'), html ? 'obsidian' : null);
        if (scenario.members !== 100) {
            const context = await page.locator('meta[name="fvplus-runtime-context"]').getAttribute('content');
            assert.equal(JSON.parse(context).unraidVersion, '7.4.1');
            if (html) {
                const flags = await page.evaluate(() => {
                    const d = document.documentElement.dataset;
                    return [d.crimsonCoreArt, d.crimsonCoreSurface, d.crimsonCoreFont, d.crimsonCoreAmbient,
                        d.crimsonCoreHolidays, d.crimsonCoreAnimated, d.crimsonCoreParticles];
                });
                assert.deepEqual(flags, [scenario.members === 53 ? 'ghost' : 'relay', 'terminal', 'mono', 'grid', 'on', 'on', 'on']);
            }
        }
        if (html) {
            assert(await page.evaluate(() => {
                const root = getComputedStyle(document.documentElement);
                const token = name => root.getPropertyValue(name).trim();
                const table = document.querySelector('#docker_containers, #kvm_table');
                const selection = element => getComputedStyle(element, '::selection').backgroundColor;
                return token('--crimson-core-text') && token('--input-text-color') === token('--crimson-core-text')
                    && getComputedStyle(table).fontVariantNumeric === 'tabular-nums'
                    && selection(table) !== 'rgba(0, 0, 0, 0)' && selection(table) === selection(document.documentElement);
            }), 'Missing FolderView palette, table styling or selection colors');
            // Match Plus runtime.column-layout.js. Invalid font shorthands
            // silently leave the canvas at 10px sans-serif and force a resize.
            assert(await page.evaluate(() => ['.folder-appname', '.folder-state'].every(selector => {
                const style = getComputedStyle(document.querySelector('tr.folder ' + selector));
                const ctx = document.createElement('canvas').getContext('2d');
                ctx.font = [style.fontStyle, style.fontVariant, style.fontWeight,
                    style.fontSize, '/', style.lineHeight, style.fontFamily].join(' ');
                return ctx.font.includes(style.fontSize) && style.fontVariantNumeric === 'normal';
            })), 'Plus must measure folder labels in their rendered font');
        }
        const initialSwitches = await page.evaluate(() => window.fixtureSwitchCreates);
        assert(initialSwitches >= scenario.members);
        const membership = async () => {
            if (vm) return (await page.evaluate(readRuntimeFixture, fixture.expected.vm)).valid;
            const rows = await page.evaluate(() => [...document.querySelectorAll('#docker_containers tr[id^="ct-"]')]
                .map(row => ({ name: row.dataset.name, folderId: row.closest('tr.folder')?.dataset.fvFolderId })));
            return checkDockerMembership(rows, fixture.folders, fixture.names);
        };
        assert(await membership(), 'Incorrect folder membership');
        await page.addScriptTag({content: counter});
        const work = async () => {
            const { metrics } = await cdp.send('Performance.getMetrics');
            const ms = key => metrics.find(m => m.name === key).value * 1000;
            return { toggleStyle: ms('RecalcStyleDuration'), toggleLayout: ms('LayoutDuration') };
        };
        const list = page.locator(vm ? '#kvm_list' : '#docker_list');
        const capture = async name => {
            if (!snapshots) return;
            await page.evaluate(() => document.fonts.ready);
            snapshots[name] = await list.screenshot({ animations: 'disabled', timeout: 5000 });
        };
        const measurements = {};
        const record = (key, value) => (measurements[key] ??= []).push(value);
        const counts = async (visible, index, metric) => {
            const startWork = metric && await work();
            const observed = await page.evaluate(async ({vm, index}) => {
                const start = performance.now();
                let handler;
                if (index !== undefined) {
                    window.dropDownButton((vm ? 'fixture-vm-folder-' : 'fixture-folder-') + index, false);
                    handler = performance.now() - start;
                    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
                }
                return { elapsed: performance.now() - start, handler,
                    counts: window.countRows(document.getElementById(vm ? 'kvm_list' : 'docker_list'), !vm) };
            }, {vm, index});
            if (metric) {
                record(metric, observed.elapsed);
                record(metric + 'Handler', observed.handler);
                const endWork = await work();
                record(metric + 'Style', endWork.toggleStyle - startWork.toggleStyle);
                record(metric + 'Layout', endWork.toggleLayout - startWork.toggleLayout);
            }
            assert.deepEqual(observed.counts, { rowCount: scenario.members, visibleRowCount: visible,
                collapsedRowCount: scenario.members - visible, folderCount: scenario.folders,
                nestedFolderCount: scenario.nestedFolders, ...(!vm && {orphanCount: 0}) });
        };
        // Members are distributed in round-robin order. The last folder is
        // nested under the first, and starts collapsed independently.
        const first = Math.ceil(scenario.members / scenario.folders);
        const child = scenario.folders - 1;
        await counts(0);
        await capture('collapsed');
        // Width reflow is debounced by 24 ms on Docker and 32 ms on VMs.
        // Include its style/layout work without adding that wait to input timings.
        for (let cycle = 0; cycle < (snapshots ? 1 : cycles); cycle++) {
            const before = await work();
            await counts(first, 0, 'expand');
            await counts(first + Math.floor(scenario.members / scenario.folders), child, 'expandNested');
            await capture('expanded');
            await counts(first, child, 'collapseNested');
            await counts(0, 0, 'collapse');
            await page.waitForTimeout(100);
            for (const [key, time] of Object.entries(await work())) record(key, time - before[key]);
        }
        for (const [key, values] of Object.entries(measurements)) stats[key] = median(values);
        assert.equal(await page.evaluate(() => window.fixtureSwitchCreates), initialSwitches,
            'Folder toggles must reuse native switches');
        // Only the simulated server receives these interactions. Use the
        // real widget's pointer handler, then verify the underlying input.
        await counts(first, 0);
        const control = page.locator((vm ? '#kvm_list' : '#docker_list') + ' > tr:not(.folder) input.autostart').first();
        const track = control.locator('..').locator('.switch-button-background');
        const checked = await control.isChecked({ timeout: 1500 });
        for (const expected of [!checked, checked]) {
            await track.click({ timeout: 3000 });
            assert.equal(await control.isChecked(), expected);
            assert.equal(await track.evaluate(el => el.classList.contains('checked')), expected);
        }
        await counts(0, 0);
        const toggled = vm ? await page.evaluate(exerciseRuntimeFixture, fixture.expected.vm) : await page.evaluate(() => {
            const button = document.querySelector('.dropDown-fixture-folder-0');
            window.dropDownButton('fixture-folder-0', false);
            const expanded = button.getAttribute('active') === 'true';
            window.dropDownButton('fixture-folder-0', false);
            return expanded && button.getAttribute('active') === 'false';
        });
        assert(toggled && await membership(), 'Expand/collapse changed folder membership');
        assert.equal(await page.evaluate(() => window.fixtureThemeChanges), html ? 1 : 0,
            'Folder creation, switch clicks and toggling must not announce a new theme');
        if (html) {
            // Opting out should return the labels to the host table style.
            assert(await page.evaluate(async () => {
                const root = document.documentElement;
                root.setAttribute('data-crimson-core-linkfv', 'false');
                await Promise.resolve();
                return !root.hasAttribute('data-fvplus-theme-name') &&
                    ['.folder-appname', '.folder-state'].every(selector =>
                        getComputedStyle(document.querySelector('tr.folder ' + selector)).fontVariantNumeric === 'tabular-nums');
            }), 'FolderView opt-out must release the host identity and folder label override');
        }
        assert.deepEqual(errors, []);
        return stats;
    } finally {
        await context.close();
    }
}

async function measure(browser, scenario, fixture, candidate, baseline) {
    await new Promise(resolve => fixture.server.listen(0, '127.0.0.1', resolve));
    const origin = 'http://127.0.0.1:' + fixture.server.address().port;
    console.log('FolderView Plus with simulated Unraid APIs and native switches', scenario, browser.version());
    for (const surface of ['docker', 'vm']) {
        const heads = { bypass: head(surface, 'bypass', candidate.docroot, scenario),
            theme: head(surface, 'theme', candidate.docroot, scenario) };
        if (process.env.CC_FV_PROFILE === '1') {
            const run = probe => sample(browser, origin, surface, heads.theme, candidate.plugin, scenario, fixture, null, probe);
            const selectors = await run({ trace: true });
            const sheets = [...heads.theme.matchAll(/href="[^"]*\/([\w.-]+\.css)\?/g)].map(m => m[1]);
            assert(sheets.includes('views-lists.css') && sheets.includes('artwork.css'));
            const variants = ['full', ...sheets];
            const results = Object.fromEntries(variants.map(key => [key, []]));
            for (let i = 0; i <= runs; i++) {
                const offset = i % variants.length;
                for (const key of [...variants.slice(offset), ...variants.slice(0, offset)]) {
                    const stats = await run(key === 'full' ? {} : { omit: key });
                    if (i) results[key].push(stats);
                }
            }
            const file = path.join(reports, 'styles-' + surface + '-' + scenario.members + '.json');
            fs.writeFileSync(file, JSON.stringify({ selectors, results }, null, 2));
            console.log('Local CSS profile', file);
        }
        if (baseline) {
            const images = [{}, {}];
            await sample(browser, origin, surface, head(surface, 'theme', baseline.docroot, scenario),
                baseline.plugin, scenario, fixture, images[0]);
            await sample(browser, origin, surface, heads.theme, candidate.plugin, scenario, fixture, images[1]);
            for (const state of ['collapsed', 'expanded']) {
                assert(images[0][state].equals(images[1][state]), surface + ' ' + state + ' screenshot changed');
            }
            console.log(surface, 'collapsed and expanded screenshots match baseline');
        }
        const samples = { bypass: [], theme: [] };
        // One warmup per mode. Reverse each subsequent pair to limit ordering bias.
        for (let i = 0; i <= runs; i++) {
            for (const mode of i % 2 ? ['theme', 'bypass'] : ['bypass', 'theme']) {
                const stats = await sample(browser, origin, surface, heads[mode], candidate.plugin, scenario, fixture);
                if (i) samples[mode].push(stats);
            }
        }
        const summarize = rows => Object.fromEntries(Object.keys(rows[0]).map(key =>
            [key, Number(median(rows.map(row => row[key])).toFixed(1))]));
        const bypass = summarize(samples.bypass);
        const theme = summarize(samples.theme);
        const overBudget = Object.entries({ forcedLayout: 30, blocking: 50 })
            .filter(([key, slack]) => theme[key] > bypass[key] + slack)
            .map(([key]) => key);
        console.log(surface, JSON.stringify({ medianMs: { bypass, theme }, cycles, samples, overBudget }));
        if (process.env.CC_FV_STRICT === '1') {
            assert.deepEqual(overBudget, [], surface + ' exceeded local targets ' + overBudget.join(', '));
        }
        // Compare the same host, runtime and switch widget. Allow fixed startup work
        // plus headroom for noise, but reject second-scale style invalidation.
        assert(theme.dom <= 1.5 * bypass.dom + 100, surface + ' DOM startup regression');
        assert(theme.ready <= 1.5 * bypass.ready + 150, surface + ' navigation-to-ready regression');
        assert(theme.style <= 3 * bypass.style + 65, surface + ' style recalculation regression');
        assert(theme.switches <= 2 * bypass.switches + 60, surface + ' native switch regression');
        assert(theme.folderBuild <= 2 * bypass.folderBuild + 80, surface + ' folder creation regression');
        assert(theme.folderFrame <= 2 * bypass.folderFrame + 100, surface + ' frame after folder creation regression');
        assert(theme.forcedLayout <= 2 * bypass.forcedLayout + 80, surface + ' forced layout regression');
        assert(theme.layout <= 2 * bypass.layout + 80, surface + ' list layout regression');
        assert(theme.toggleStyle <= 3 * bypass.toggleStyle + 20, surface + ' expand/collapse style regression');
        assert(theme.toggleLayout <= 3 * bypass.toggleLayout + 20, surface + ' expand/collapse layout regression');
        for (const metric of ['expand', 'collapse', 'expandNested', 'collapseNested']) {
            assert(theme[metric] <= 2 * bypass[metric] + 50, surface + ' ' + metric + ' regression');
            const handler = metric + 'Handler';
            assert(theme[handler] <= 2 * bypass[handler] + 20, surface + ' ' + handler + ' regression');
        }
        assert(theme.postInsertion <= 1.5 * bypass.postInsertion + 100, surface + ' post-insertion regression');
        assert(theme.longest <= 2 * bypass.longest + 100, surface + ' longest task regression');
        assert(theme.blocking <= 2 * bypass.blocking + 150, surface + ' blocking regression');
    }
}

let browser;
try {
    const candidate = prepare('candidate', source);
    const baseline = process.env.CC_FV_BASELINE && prepare('baseline', path.resolve(process.env.CC_FV_BASELINE));
    browser = await chromium.launch({ channel: process.env.CC_BROWSER_CHANNEL || undefined });
    for (const scenario of scenarios) {
        const fixture = createProductionPerfFixture(fv, scenario);
        try {
            await measure(browser, scenario, fixture, candidate, baseline);
        } finally {
            fixture.server.close();
        }
    }
} finally {
    await browser?.close();
    fs.rmSync(root, { recursive: true, force: true });
}

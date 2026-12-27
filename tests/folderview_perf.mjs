// Optional, local-only test. Run with PHP and the FolderView Plus checkout's Playwright installation:
// node tests/folderview_perf.mjs "../FolderView Plus" [Crimson Core source directory] [measured runs]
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
const { chromium } = createRequire(path.join(fv, 'package.json'))('playwright');
const load = name => import(pathToFileURL(path.join(fv, name)));
const { createProductionPerfFixture, runtimeFixtureReady, readRuntimeFixture, exerciseRuntimeFixture } =
    await load('scripts/lib/production-perf-fixture.mjs');
const { checkDockerMembership, median } = await load('scripts/lib/production-perf-metrics.mjs');
const { nativeSwitchHost, nativeSwitchSource, nativeSwitchCss } = await load('tests/browser/helpers/docker-native-switch.mjs');
const scenario = { folders: 10, nestedFolders: 2, members: 100 };
const fixture = createProductionPerfFixture(fv, scenario);
const reports = path.join(project, 'Archives/Reports');
fs.mkdirSync(reports, { recursive: true });
const root = fs.mkdtempSync(path.join(reports, 'fv-theme-'));
const prefix = '/plugins/crimson-core/';
const plugin = path.resolve(root, prefix.slice(1));

// Use the actual Buttons hook with a disposable configuration and no live Unraid data.
function head(surface, mode) {
    const code = String.raw`
        $docroot = $argv[1];
        $plugin = $docroot . '/plugins/crimson-core';
        require_once $plugin . '/lib/Theme.php';
        $myPage = ['name' => $argv[2]];
        if ($argv[3] === 'bypass') $_GET['crimson-core'] = 'off';
        $button = ['name' => 'CrimsonCoreHook'];
        $settings = array_replace(\CrimsonCore\DEFAULTS, [
            'palette' => 'obsidian', 'art' => 'relay', 'ambient' => 'grid',
            'integration' => true, 'linkfv' => true, 'holidays' => false
        ]);
        file_put_contents($docroot . '/settings.json', json_encode($settings));
        eval('?>' . preg_split('/\R---\R/', file_get_contents($plugin . '/CrimsonCoreHook.page'), 2)[1]);
    `;
    const html = execFileSync('php', ['-r', code, root, surface === 'docker' ? 'Docker' : 'VMs', mode], { encoding: 'utf8' });
    if (mode === 'bypass') assert.equal(html.trim(), '');
    else assert.match(html, /integration\.css/);
    assert.doesNotMatch(html, /(?:ports\.js|apps\.css)/);
    return html.trim();
}

async function sample(browser, origin, surface, html) {
    const context = await browser.newContext({ viewport: { width: 1920, height: 911 }, serviceWorkers: 'block' });
    try {
        const page = await context.newPage();
        const errors = [];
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
                const file = path.resolve(plugin, url.pathname.slice(prefix.length));
                assert(file.startsWith(plugin + path.sep));
                return route.fulfill({ path: file });
            }
            const host = url.pathname;
            if (!['/' + surface, '/fixture-host.js', '/production-runtime-host.js'].includes(host)) return route.continue();
            const response = await route.fetch();
            let body = await response.text();
            if (host === '/' + surface) {
                body = body.replace('</head>', '<style>' + nativeSwitchCss + '</style>' + html + '</head>');
            } else if (host === '/fixture-host.js') {
                body = surface === 'docker' ? nativeSwitchHost(body) : body + '\n' + nativeSwitchSource;
            } else {
                body = body.replace('innerHTML = rows;', "innerHTML = rows; jQuery('#kvm_list .autostart').switchButton({labels_placement:'right'});");
            }
            return route.fulfill({ response, body });
        });
        const cdp = await context.newCDPSession(page);
        await cdp.send('Performance.enable');
        await page.goto(origin + '/' + surface);
        const vm = surface === 'vm';
        if (vm) await page.waitForFunction(runtimeFixtureReady, fixture.expected.vm);
        else await page.waitForFunction(count => window.FolderViewPlusI18n?.snapshot().initialized &&
            document.querySelectorAll('#docker_list tr.folder').length === count, scenario.folders);
        const timing = await page.evaluate(async () => {
            const ready = performance.now();
            const nav = performance.getEntriesByType('navigation')[0];
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            return { dom: nav.domContentLoadedEventEnd, ready, frame: performance.now() };
        });
        await page.waitForTimeout(500);
        const { metrics } = await cdp.send('Performance.getMetrics');
        const duration = key => metrics.find(m => m.name === key).value * 1000;
        const stats = { ...timing, style: duration('RecalcStyleDuration'), layout: duration('LayoutDuration') };
        assert.equal(await page.locator('html').getAttribute('data-fvplus-theme-name'), html ? 'Crimson Core' : null);
        assert.equal(await page.locator('html').getAttribute('data-crimson-core'), html ? 'obsidian' : null);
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
        }
        assert(await page.evaluate(() => window.fixtureSwitchCreates) >= scenario.members);
        const membership = async () => {
            if (vm) return (await page.evaluate(readRuntimeFixture, fixture.expected.vm)).valid;
            const rows = await page.evaluate(() => [...document.querySelectorAll('#docker_containers tr[id^="ct-"]')]
                .map(row => ({ name: row.dataset.name, folderId: row.closest('tr.folder')?.dataset.fvFolderId })));
            return checkDockerMembership(rows, fixture.folders, fixture.names);
        };
        assert(await membership(), 'Incorrect folder membership');
        const toggled = vm ? await page.evaluate(exerciseRuntimeFixture, fixture.expected.vm) : await page.evaluate(() => {
            const button = document.querySelector('.dropDown-fixture-folder-0');
            window.dropDownButton('fixture-folder-0', false);
            const expanded = button.getAttribute('active') === 'true';
            window.dropDownButton('fixture-folder-0', false);
            return expanded && button.getAttribute('active') === 'false';
        });
        assert(toggled && await membership(), 'Expand/collapse changed folder membership');
        assert.deepEqual(errors, []);
        return stats;
    } finally {
        await context.close();
    }
}

let browser;
try {
    fs.cpSync(source, plugin, { recursive: true });
    const theme = path.join(plugin, 'lib/Theme.php');
    const raw = fs.readFileSync(theme, 'utf8');
    assert(raw.includes("'/boot/config/plugins/crimson-core'"));
    const config = root.replaceAll('\\', '/').replaceAll("'", "\\'");
    fs.writeFileSync(theme, raw.replace("'/boot/config/plugins/crimson-core'", () => "'" + config + "'"));
    await new Promise(resolve => fixture.server.listen(0, '127.0.0.1', resolve));
    const origin = 'http://127.0.0.1:' + fixture.server.address().port;
    browser = await chromium.launch({ channel: process.env.CC_BROWSER_CHANNEL || undefined });
    console.log('FolderView Plus with simulated Unraid APIs and native switches', scenario, browser.version());
    for (const surface of ['docker', 'vm']) {
        const heads = { bypass: head(surface, 'bypass'), theme: head(surface, 'theme') };
        const samples = { bypass: [], theme: [] };
        // One warmup per mode. Reverse each subsequent pair to limit ordering bias.
        for (let i = 0; i <= runs; i++) {
            for (const mode of i % 2 ? ['theme', 'bypass'] : ['bypass', 'theme']) {
                const stats = await sample(browser, origin, surface, heads[mode]);
                if (i) samples[mode].push(stats);
            }
        }
        const summarize = rows => Object.fromEntries(Object.keys(rows[0]).map(key =>
            [key, Number(median(rows.map(row => row[key])).toFixed(1))]));
        const bypass = summarize(samples.bypass);
        const theme = summarize(samples.theme);
        console.log(surface, JSON.stringify({ medianMs: { bypass, theme }, samples }));
        // Compare the same host, runtime and switch widget. Allow fixed startup work
        // plus headroom for noise, but reject second-scale style invalidation.
        assert(theme.ready <= 2 * bypass.ready + 250, surface + ' navigation-to-ready regression');
        assert(theme.style <= 4 * bypass.style + 120, surface + ' style recalculation regression');
    }
} finally {
    await browser?.close();
    fixture.server.close();
    fs.rmSync(root, { recursive: true, force: true });
}

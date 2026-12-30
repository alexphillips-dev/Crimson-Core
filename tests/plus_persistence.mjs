// Invoked by host_persistence.py with a trusted FolderView Plus checkout
// as cwd. Its browser helpers run against their own disposable loopback hosts.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const origin = new URL(process.argv[2]);
assert(origin.hostname === '127.0.0.1' && origin.protocol === 'http:');
const root = process.cwd();
const { chromium } = createRequire(path.join(root, 'package.json'))('playwright');
const load = file => import(pathToFileURL(path.join(root, file)));
const { exerciseDockerRuntimeAutostart } = await load('tests/browser/helpers/docker-runtime-autostart.mjs');
const { exerciseDockerPageStartOrder } = await load('tests/browser/helpers/docker-page-start-order.mjs');
const { createProductionPerfFixture, readRuntimeFixture, exerciseRuntimeFixture, runtimeFixtureReady } =
    await load('scripts/lib/production-perf-fixture.mjs');

async function nestedVMs({ page }) {
    const fixture = createProductionPerfFixture(root, { folders: 4, nestedFolders: 1, members: 12 });
    await new Promise(resolve => fixture.server.listen(0, '127.0.0.1', resolve));
    try {
        const url = 'http://127.0.0.1:' + fixture.server.address().port + '/vm';
        for (let visit = 0; visit < 2; visit++) {
            await page.goto(url);
            await page.waitForFunction(runtimeFixtureReady, fixture.expected.vm);
            assert((await page.evaluate(readRuntimeFixture, fixture.expected.vm)).valid);
            assert(await page.evaluate(exerciseRuntimeFixture, fixture.expected.vm));
            assert((await page.evaluate(readRuntimeFixture, fixture.expected.vm)).valid);
        }
    } finally {
        fixture.server.closeAllConnections();
        await new Promise(resolve => fixture.server.close(resolve));
    }
}

async function check(browser, surface, scenario, themed) {
    const page = await browser.newPage({ viewport: { width: 1650, height: 900 }, serviceWorkers: 'block' });
    page.setDefaultTimeout(12000);
    const errors = [], writes = [], visits = [];
    try {
        // Use the actual PHP-rendered Buttons hook, excluding the synthetic
        // router's default styles. Keep all URLs relative to the Plus host.
        const html = await (await fetch(new URL('/' + surface + (themed ? '' : '?crimson-core=off'), origin))).text();
        const hook = html.match(/<script>var csrf_token = .*?<\/script>([\s\S]*?)<\/head>/)?.[1];
        assert(hook !== undefined && hook.includes('crimson-core-start') === themed);
        await page.exposeFunction('recordTheme', mode => visits.push(mode));
        await page.addInitScript(() => {
            window.addEventListener('load', () => {
                if (!['/vm', '/docker'].includes(location.pathname)) return;
                const root = document.documentElement;
                window.recordTheme([root.hasAttribute('data-crimson-core'), root.getAttribute('data-fvplus-theme-name')]);
            });
        });
        page.on('pageerror', error => errors.push(error.message));
        page.on('request', request => {
            if (request.method() !== 'POST') return;
            const endpoint = new URL(request.url()).pathname;
            if (!/\/(docker_start_order|UpdateConfig|UserPrefs|VMajax)\.php$/.test(endpoint)) return;
            const params = new URLSearchParams(request.postData());
            writes.push([endpoint, params.get('action'), params.get('scope'), params.get('folderId'),
                params.get('enabled'), params.get('targets')]);
        });
        await page.context().route('**/*', async route => {
            const url = new URL(route.request().url());
            if (url.hostname !== '127.0.0.1' || url.protocol !== 'http:') {
                errors.push('Unexpected external request');
                return route.abort();
            }
            if (url.pathname.startsWith('/plugins/crimson-core/')) {
                assert(themed && route.request().method() === 'GET');
                const response = await route.fetch({ url: new URL(url.pathname + url.search, origin).href });
                assert(response.ok(), url.pathname);
                return route.fulfill({ response });
            }
            if (url.pathname === '/docker' || url.pathname === '/vm') {
                const response = await route.fetch();
                const body = (await response.text()).replace('</head>', () => hook + '</head>');
                return route.fulfill({ response, body });
            }
            return route.continue();
        });
        await scenario({ page });
        assert.deepEqual(errors, []);
        assert(visits.length >= 2, 'Expected an initial load and a second visit');
        for (const visit of visits) assert.deepEqual(visit, [themed, themed ? 'Crimson Core' : null]);
        if (scenario === exerciseDockerRuntimeAutostart) assert.equal(writes.length, 3);
        return { visits: visits.length, writes };
    } finally {
        await page.context().close();
    }
}

const browser = await chromium.launch();
try {
    for (const scenario of [exerciseDockerPageStartOrder, exerciseDockerRuntimeAutostart, nestedVMs]) {
        const surface = scenario === nestedVMs ? 'VMs' : 'Docker';
        const baseline = await check(browser, surface, scenario, false);
        const active = await check(browser, surface, scenario, true);
        assert.deepEqual(active, baseline);
        console.log('PASS FolderView Plus', scenario.name, 'with and without Crimson Core');
    }
} finally {
    await browser.close();
}

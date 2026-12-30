"""Measure the actual login stylesheet and installed browser scene inventory."""
import json
import subprocess

from browser import ROOT, replace_server_clock


def inventory():
    # Protect the parser-blocking paths independently of the deferred scripts.
    for script, kib in [('appearance-base.js', 18), ('appearance.js', 40), ('scenes.js', 15)]:
        size = (ROOT / 'src' / script).stat().st_size
        assert size <= kib * 1024, (script, size, kib)
    # Ask the runtime for real calendar dates, including the Father's Day overlap.
    result = json.loads(subprocess.check_output(['php', '-r', r"""
        namespace CrimsonCore;
        require 'src/lib/Login.php';
        function measureScene($config, $date) {
            $adaptive = loginCss($config, $date);
            $full = loginCss(['motionRate'=>'full'] + $config, $date);
            if (!$adaptive || strlen($adaptive) >= strlen($full)
                || substr_count($adaptive, 'data:image/svg+xml;base64,') !== 1
                || substr_count($full, 'data:image/svg+xml;base64,') !== 2) {
                throw new \RuntimeException('Unexpected login artwork payload');
            }
            return strlen($full);
        }
        $day = new \DateTimeImmutable('2026-01-01', new \DateTimeZone('UTC'));
        foreach (CHOICES['loginArt'] as $key => $_) {
            if ($key === 'upload') continue;
            $styles[$key] = measureScene(['loginArt'=>$key,'holidays'=>false] + DEFAULTS, $day);
        }
        $overlap = new \DateTimeImmutable('2033-06-19',new \DateTimeZone('UTC'));
        foreach ([...new \DatePeriod($day,new \DateInterval('P1D'),364),$overlap] as $date) {
            foreach (array_keys(HOLIDAY_REGIONS) as $region) {
                $cfg = ['region'=>$region,'holidays'=>true] + DEFAULTS;
                $key = loginHoliday($date,$cfg);
                if (!$key || isset($dates[$key])) continue;
                $dates[$key] = [$region, $date->getTimestamp()*1000];
                $styles['holiday-'.$key] = measureScene($cfg, $date);
            }
        }
        echo json_encode(['dates'=>$dates,'styles'=>$styles,
            'headers'=>array_keys(array_diff_key(CHOICES['art'],['none'=>0,'upload'=>0]))]);
    """], cwd=ROOT))
    dates, styles, headers = result['dates'], result['styles'], result['headers']
    assert len(headers) == 16 and len(dates) == 41, (headers, dates)
    assert set(dates) == {f.stem for f in (ROOT/'src/assets/login-holidays').glob('*.svg')}
    assert set(styles) == set(headers) | {'holiday-' + key for key in dates}
    assert min(styles.values()) > 0 and max(styles.values()) <= 160 * 1024, styles
    print('Login motion + reduced motion CSS bytes, maximum of 57', max(styles.items(), key=lambda v: v[1]))
    return headers, dates


def check_seasons(page, origin, file, cfg, dates):
    # Alter the fixture clock only, and let installed appearance.js select its art.
    def set_clock(route):
        response = route.fetch(headers={'X-Fixture-Date': '@' + str(stamp // 1000)})
        body = replace_server_clock(response.text(), stamp)
        route.fulfill(response=response, body=body)

    page.route('**/Dashboard', set_clock)
    sizes = {}
    try:
        for key, (region, stamp) in dates.items():
            file.write_text(json.dumps(cfg | dict(holidays=True, region=region)))
            page.goto(origin + '/Dashboard')
            page.locator('#header [data-scene="holiday-' + key + '"]').wait_for()
            sizes[key] = page.evaluate("""() => {
              const scene=document.querySelector('#header .crimson-core-live').shadowRoot;
              const actions=scene.getAnimations().filter(a =>
                !['drift','shimmer','fall','float'].includes(a.animationName) &&
                !a.effect.target.querySelector('#stars, [fill="url(#stars)"]'));
              // Seek several phases of each subject independently of timer throttling.
              const dynamic = actions.some(animation => {
                animation.pause();
                const {duration,delay} = animation.effect.getTiming();
                const frames = [0,.22,.46,.68,.87].map(f => {
                  animation.currentTime = delay + duration * f;
                  const style = getComputedStyle(animation.effect.target);
                  return style.transform + '/' + style.opacity;
                });
                return new Set(frames).size > 1;
              });
              if (!dynamic) throw Error('No subject motion in ' + scene.host.dataset.scene);
              return [new Blob([document.querySelector('#crimson-core-season').scene]).size,
                scene.querySelectorAll('*').length, scene.getAnimations().length];
            }""")
            size, nodes, animations = sizes[key]
            assert 0 < size <= 32768 and 0 < nodes <= 600 and 0 < animations <= 16, (key, sizes[key])
    finally:
        page.unroute('**/Dashboard', set_clock)
        file.write_text(json.dumps(cfg))
    print('Seasonal header peak SVG bytes, elements, animations', [max(s) for s in zip(*sizes.values())])

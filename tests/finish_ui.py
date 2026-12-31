"""Check the effective, computed settings and page styles together."""
from profiles_ui import host, seed, SETTINGS, open_section, sync_playwright, expect


def run(browser, origin, tmp):
    seed(tmp)
    page = browser.new_page(viewport={"width": 1500, "height": 920})
    page.goto(origin+SETTINGS)
    open_section(page, "layout")
    page.evaluate("""() => {
        window.panel = document.getElementById('crimson-core-settings');
        window.change = patch => panel.crimsonCoreEditor.apply(patch);
        window.token = (k, el=document.documentElement) => getComputedStyle(el).getPropertyValue('--crimson-core-'+k).trim();
        change({holidays:false, scheme:'dark', surface:'oled', tint:0, chroma:0, edge:0, shadow:'strong',
          compact:false, corners:'large', density:'comfortable', colors:'{"success":"#000001"}'});
    }""")
    page.wait_for_function("token('bg')==='#000000' && token('line')===token('panel')")
    assert page.evaluate("""token('pad')==='14px' && token('radius')==='20px' && token('depth').includes('22px')
        && token('success')!=='#000001' && token('success',panel)===token('success')
        && token('accent').slice(1,3)===token('accent').slice(3,5)""")
    gallery = page.locator('.cc-row:has([name=surface]) .cc-gallery-button')
    samples = page.locator('[data-gallery=surface] .cc-card-image')
    gallery.click()
    expect(samples).to_have_count(10)
    assert samples.evaluate_all("""cards => cards.every(card => {
      const [title,row,meter] = card.children;
      const fill = parseFloat(getComputedStyle(meter,'::before').width);
      return card.getAttribute('aria-hidden')==='true' && row.textContent.includes('60%')
        && title.clientWidth > 120 && meter.clientHeight === 5
        && Math.abs(fill - meter.clientWidth * .6) < 1;
    })""")
    expect(page.locator('[data-choice=oled][aria-pressed=true]')).to_be_focused()
    page.keyboard.press('Escape')
    expect(samples).to_have_count(0)
    expect(page.locator('[name=surface]')).to_have_value('oled')
    page.evaluate("change({shadow:'none',compact:true,surface:'midnight',chroma:150,tint:150,edge:150})")
    page.wait_for_function("token('bg')!=='#000000' && token('pad')==='6px' && token('depth')==='none'")
    page.evaluate("""change({scheme:'light',colors:'{"danger":"#ffffff"}'})""")
    page.wait_for_function("document.documentElement.dataset.crimsonCoreLight==='on'")
    assert page.evaluate("token('danger')!=='#ffffff' && token('danger')===token('danger',panel)")
    gallery.click()
    preview = page.locator('[data-choice=carbon] .cc-card-image')
    swatch = preview.evaluate("el => token('panel',el)")
    preview.click()
    page.wait_for_function("color=>token('panel')===color", arg=swatch)
    expect(page.locator('[name=surface]')).to_have_value('carbon')
    page.locator('[name=cpuWarm]').fill("99")
    page.keyboard.press('Tab')
    expect(page.locator('[name=cpuWarm]')).to_have_value('89')
    page.evaluate("change({ramHot:50})")
    expect(page.locator('[name=ramWarm]')).to_have_value('49')
    page.evaluate("change({widgetAlerts:false})")
    expect(page.locator('[name=cpuWarm]')).to_be_disabled()
    page.evaluate("change({widgetAlerts:true})")
    expect(page.locator('[name=cpuWarm]')).to_be_enabled()
    expect(page.locator('[name=ramWarm]')).to_have_value('49')
    page.close()


if __name__ == '__main__':
    with sync_playwright() as p, host() as (origin,tmp):
        run(p.chromium.launch(), origin, tmp)
    print("PASS finish controls, light/dark semantic safeguards, compact priority and thresholds")

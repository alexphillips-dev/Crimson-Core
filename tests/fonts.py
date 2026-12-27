"""Check real font selection and transfer paths on an isolated themed page."""
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from browser import host


PAGE = """<!doctype html>
<html data-crimson-core="crimson" data-crimson-core-font="mono" lang="zh-CN">
<meta charset="UTF-8">
<link rel="stylesheet" href="/plugins/crimson-core/tokens.css">
<link rel="stylesheet" href="/plugins/crimson-core/extras.css">
<link rel="stylesheet" href="/plugins/crimson-core/theme.css">
<link rel="stylesheet" href="/plugins/crimson-core/views.css">
<style>.fa { font-family: "FontAwesome"; }</style>
<body><div id="displaybox"><span id="proof">设置主题</span><i class="fa"></i></div></body>
</html>"""


def check(browser, origin):
    page = browser.new_page()
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    page.goto(origin + "/font-test.html")

    def fonts():
        page.evaluate("""async () => {
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            await document.fonts.ready;
        }""")
        assert all(url.startswith(origin + "/") for url in requests), requests
        return {Path(urlsplit(url).path).stem for url in requests if ".woff2" in url}

    # The default stack uses installed fonts only. When a webfont is
    # selected, browsers may load its Latin file for line metrics.
    assert not fonts(), requests
    assert "Microsoft YaHei" in page.locator("#proof").evaluate("el => getComputedStyle(el).fontFamily")
    assert "FontAwesome" in page.locator(".fa").evaluate("el => getComputedStyle(el).fontFamily")
    client = None
    if browser.browser_type.name == "chromium":
        client = page.context.new_cdp_session(page)
        client.send("DOM.enable")
        client.send("CSS.enable")
        root = client.send("DOM.getDocument")["root"]["nodeId"]
        node = client.send("DOM.querySelector", {"nodeId":root, "selector":"#proof"})

    def selected():
        return client.send("CSS.getPlatformFontsForNode", node)["fonts"]

    if client:
        assert selected() and all(not f["isCustomFont"] for f in selected())

    expected = set()

    def render(face, text, lang, suffix=""):
        italic = "italic" in suffix
        page.evaluate("""([face, text, lang, italic]) => {
          const root = document.documentElement;
          root.dataset.crimsonCoreFont = face;
          root.lang = lang;
          const proof = document.getElementById('proof');
          proof.style.fontStyle = italic ? 'italic' : 'normal';
          proof.textContent = text;
        }""", [face, text, lang, italic])
        expected.add(face + suffix)
        actual = fonts()
        assert actual == expected, (face, suffix, actual, expected)
        if client:
            glyphs = selected()
            assert glyphs and all(f["isCustomFont"] for f in glyphs), (face, text, glyphs)
            if italic:
                assert all("italic" in f["postScriptName"].lower() for f in glyphs), glyphs

    for face in ("oxanium", "space-grotesk", "jetbrains-mono", "inter"):
        render(face, "¿Contraseña? ¡Configuración y diseño!", "es")
        render(face, "ČřŁž", "cs", "-ext")
        if face in ("inter", "jetbrains-mono"):
            render(face, "Configuración", "es", "-italic")
            render(face, "ČřŁž", "cs", "-ext-italic")
    page.close()


if __name__ == "__main__":
    with host() as (origin, tmp), sync_playwright() as pw:
        (tmp / "font-test.html").write_text(PAGE, encoding="utf-8")
        for engine in (pw.chromium, pw.firefox, pw.webkit):
            browser = engine.launch()
            try:
                check(browser, origin)
                print("PASS", engine.name, "Latin subsets, italics, local CJK and icon isolation")
            finally:
                browser.close()

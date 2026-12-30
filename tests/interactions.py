"""Installed WebGUI interactions that span the editor, timer, artwork and login."""
from base64 import b64decode, b64encode
from datetime import datetime
import hashlib
import json
import struct
import subprocess
import zlib

from playwright.sync_api import expect, sync_playwright
from browser import BASIC, ROOT, SAVE, SETTINGS, host, open_section, replace_server_clock
from profiles_ui import seed

PICTURE = '/plugins/crimson-core/picture.php?slot='
PRIVATE = b'test-camera-location'


def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data))


def check_uploads(browser, origin, tmp):
    path, default = seed(tmp)
    page = browser.new_page()
    assert page.request.get(origin+PICTURE+'login').status == 404
    page.goto(origin+SETTINGS)
    open_section(page, 'header')
    page.locator('[name=wordmark]').evaluate('el=>el.click()')
    save_button = page.locator('button[value=save]')
    discard = page.locator('#crimson-core-settings button[type=reset]')
    expect(save_button).to_be_enabled()
    group = page.locator('.cc-upload[data-slot=header]')
    group.locator('summary').click()
    group.locator('input[type=file]').set_input_files(ROOT/'src/crimson-core.png')
    held = []
    page.route(origin+SAVE, lambda route: held.append(route))
    with page.expect_request(origin+SAVE):
        group.locator('[data-upload]').click()
    expect(save_button).to_be_disabled()
    expect(discard).to_be_disabled()
    assert len(held) == 1
    held[0].abort()
    expect(save_button).to_be_enabled()
    expect(discard).to_be_enabled()
    page.unroute(origin+SAVE)
    # Simulate a smaller storage budget. A rejected draft must still be discardable.
    tools = page.locator('#cc-profile-tools')
    assert tools.get_attribute('data-limit') == '32768'
    tools.evaluate("el=>el.dataset.limit='100'")
    page.locator('[name=wordmark]').evaluate('el=>{el.click();el.click()}')
    expect(save_button).to_be_disabled()
    expect(page.locator('#crimson-core-feedback')).to_contain_text('storage limit')
    expect(discard).to_be_enabled()
    tools.evaluate("el=>el.dataset.limit='32768'")
    discard.click()
    expect(page.locator('#crimson-core-feedback')).to_have_text('No changes')
    expect(discard).to_be_disabled()
    page.reload()

    def send(data, slot='header', rev=''):
        return page.request.post(origin+SAVE, multipart=BASIC | dict(action='upload', slot=slot,
            imageRevision=rev, image=dict(name='test', mimeType='application/octet-stream', buffer=data)))
    def clear(slot, rev):
        return page.request.post(origin+SAVE, form=BASIC | dict(action='upload', slot=slot,
                                                            imageRevision=rev, clear='yes'))
    def save(cfg):
        page.reload()
        rev = page.locator('#crimson-core-settings').get_attribute('data-revision')
        images = json.loads(page.locator('#cc-profile-tools').get_attribute('data-images'))
        return page.request.post(origin+SAVE, form=BASIC | dict(settings=json.dumps(cfg), revision=rev)
                                 | {f'images[{slot}]': value for slot, value in images.items()})
    def canvas(kind):
        image = page.evaluate("""type=>{
          const canvas=document.createElement('canvas');canvas.width=canvas.height=19;
          canvas.getContext('2d').fillRect(0,0,10,10);
          return canvas.toDataURL(type).split(',')[1];
        }""", kind)
        return b64decode(image)

    png = (ROOT/'src/crimson-core.png').read_bytes()
    jpeg, webp = canvas('image/jpeg'), canvas('image/webp')
    assert webp[8:12] == b'WEBP' and jpeg.startswith(b'\xff\xd8')
    assert webp[12:16] == b'VP8X'
    wrong_canvas = webp[:24]+bytes([7])+webp[25:]
    def web_chunk(tag, payload):
        body = webp[8:] + tag + struct.pack('<I',len(payload)) + payload + b'\0'*(len(payload)%2)
        return b'RIFF'+struct.pack('<I',len(body))+body
    marked = png[:33]+chunk(b'tEXt',b'Comment\0'+PRIVATE)+png[33:]
    original = path.read_bytes()
    assert save(default|dict(art='upload')).status == 422
    for bad in [png[:-1], png[:33]+png[-12:], png+b'trailer', png[:36]+b'!'+png[37:],
                png[:33]+chunk(b'acTL',b'\0'*8)+png[33:], b'123'*(512*1024+1),
                jpeg[:-2], webp[:-1], wrong_canvas, web_chunk(b'ANIM',b'\0'*6),
                png[:8]+chunk(b'IHDR',struct.pack('>II',8193,1)+png[24:29])+png[33:],
                png[:8]+chunk(b'IHDR',struct.pack('>II',4097,4096)+png[24:29])+png[33:]]:
        assert send(bad).status == 422
    assert not (tmp/'config/header.image').exists() and path.read_bytes()==original
    rev = ''
    for data, mime in [(jpeg[:2]+b'\xff\xe1'+struct.pack('>H',len(PRIVATE)+2)+PRIVATE+jpeg[2:], 'jpeg'),
                       (web_chunk(b'XMP ',PRIVATE),'webp'), (marked,'png')]:
        response = send(data, rev=rev)
        assert response.status==200, response.text()
        rev=response.json()['imageRevision']
        picture=page.request.get(origin+PICTURE+'header')
        stored=(tmp/'config/header.image').read_bytes()
        assert picture.status==200 and picture.headers['content-type']=='image/'+mime
        assert picture.body()==stored and PRIVATE not in stored and hashlib.sha256(stored).hexdigest()==rev
        assert page.evaluate("""async url=>{const im=new Image(); im.src=url; await im.decode();
                                              return im.naturalWidth > 0}""",origin+PICTURE+'header&v='+rev)
    assert send(jpeg).status==409 and clear('header','').status==409
    assert (tmp/'config/header.image').read_bytes()==png
    login=send(marked, 'login').json()['imageRevision']
    # Second tab replaces the login upload after the first tab has previewed it.
    page.reload()
    open_section(page, 'login')
    page.locator('[name=loginArt]').select_option('upload')
    replaced = send(jpeg, 'login', login).json()['imageRevision']
    with page.expect_response(origin + SAVE) as response:
        page.locator('[value=save]').click()
    assert response.value.status == 409 and path.read_bytes() == original
    expect(page.locator('#crimson-core-feedback')).to_contain_text('image changed')
    assert b64encode(jpeg) not in (tmp/'plugins/dynamix/styles/default-cases.css').read_bytes()
    login=send(marked, 'login', replaced).json()['imageRevision']
    cfg=default|dict(art='upload',loginArt='upload')
    assert save(cfg).status==200
    css=(tmp/'plugins/dynamix/styles/default-cases.css').read_bytes()
    assert b64encode(png) in css and b64encode(marked) not in css
    assert clear('header',rev).status==clear('login',login).status==409
    # Even when the other slot is on screen, a scheduled look may need that file later.
    row=dict(id='a'*16,name='Photo',values={'art':'upload'})
    timer=default|dict(profiles=json.dumps([row]),nightProfile=row['id'],schedule='time')
    assert save(default).status==200
    page.reload()
    stale = page.request.post(origin+SAVE, form=BASIC | dict(settings=json.dumps(timer),
        revision=page.locator('#crimson-core-settings').get_attribute('data-revision')) | {'images[header]':'a'*64})
    assert stale.status == 409
    assert save(timer).status==200 and clear('header',rev).status==409
    assert save(default).status==200
    assert clear('header',rev).status==clear('login',login).status==200
    assert not list((tmp/'config').glob('*.image*'))
    assert page.request.get(origin+PICTURE+'header').status==404
    oversized = save(default | dict(colors=' '*32768 + '{}'))
    assert oversized.status == 422 and 'storage limit' in oversized.json()['message']
    assert b64encode(png) not in (tmp/'plugins/dynamix/styles/default-cases.css').read_bytes()
    page.close()
    print('PASS  Image metadata, limits, corrupt and animated files, stale replacement, active references and removal')


def check_overrides(browser, origin, tmp):
    path, defaults = seed(tmp)
    png=(ROOT/'src/crimson-core.png').read_bytes()
    for slot in ('login','header'):
        (tmp/f'config/{slot}.image').write_bytes(png)
    row=dict(id='b'*16,name='Late',values=dict(art='upload',loginArt='upload',palette='violet'))
    normal=defaults|dict(holidays=True, schedule='time',clockNight='18:00',clockDay='07:00',
                         nightProfile=row['id'], profiles=json.dumps([row]), contrast=True,reduce=True)
    for rotation in ['off','quarter']:
        cfg=normal|dict(rotation=rotation,rotationList='forest,storm',rotateLogin=True)
        path.write_text(json.dumps(cfg))
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        stamp=int(datetime.fromisoformat('2026-10-31T23:59:55+00:00').timestamp()*1000)
        def clock(route):
            reply=route.fetch()
            body=replace_server_clock(reply.text(),stamp)
            route.fulfill(response=reply,body=body)
        page.route('**/Dashboard',clock)
        page.clock.install()
        page.add_init_script("""localStorage.setItem('crimson-core-device-1', JSON.stringify({palette:'teal'}))""")
        page.goto(origin+'/Dashboard')
        root=page.locator('html')
        for key in ('','-art'):
            expect(root).to_have_attribute('data-crimson-core'+key,'holiday-halloween')
        page.clock.fast_forward(6500)
        expect(root).to_have_attribute('data-crimson-core','teal')
        for key in ('reduce','contrast'):
            expect(root).to_have_attribute('data-crimson-core-'+key,'true')
        assert root.get_attribute('data-crimson-core-art') in (['upload'] if rotation=='off' else ['forest','storm'])
        if rotation=='off':
            assert 'picture.php' in page.locator('#header').evaluate("el=>getComputedStyle(el,'::before').backgroundImage")
        expect(page.locator('#header .crimson-core-live')).to_have_count(0)
        page.evaluate("""localStorage.removeItem('crimson-core-device-1');
            dispatchEvent(new StorageEvent('storage',{key:'crimson-core-device-1'}))""")
        expect(root).to_have_attribute('data-crimson-core','violet')
        assert not errors and json.loads(path.read_text())==cfg
        page.close()
        subprocess.run(['php','-r',r"""
            namespace CrimsonCore;
            require 'src/lib/Login.php';
            [$base,$invalid]=readConfig($argv[1]);
            if ($invalid) exit(1);
            $date=new \DateTimeImmutable('2026-10-31 23:59:55 UTC');
            $night=effectiveTheme($base,$argv[1],$date);
            $next=$date->modify('+10 seconds');
            $after=effectiveTheme($base,$argv[1],$next);
            $css=loginCss($night,$date,$argv[1]);
            if ($css!==loginCss(['holidays'=>true,'reduce'=>true]+DEFAULTS,$date,$argv[1])
                || loginCss(['login'=>false]+$night,$date,$argv[1])!==''
                || !$after['reduce'] || !$after['contrast']
                || $after['loginArt']!==$after['art']
                || str_contains(loginCss($after,$next,$argv[1]),'data:image/png')!==($base['rotation']==='off')) exit(2);
        """,str(tmp/'config')],cwd=ROOT,check=True)
    page=browser.new_page()
    path.write_text(json.dumps(defaults|dict(reduce=True,contrast=True)))
    page.goto(origin+SETTINGS)
    open_section(page,'profiles')
    page.locator('[data-preset=cobalt]').click()
    for key in ['reduce','contrast']:
        expect(page.locator('[name='+key+']')).to_be_checked()
    page.close()
    print('PASS  Server and browser midnight, upload and rotation recovery, device palette, accessibility and login opt-out')


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for test in (check_uploads,check_overrides):
            with host() as (origin,tmp):
                test(browser,origin,tmp)
        browser.close()

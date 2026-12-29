"""Check local documentation, SVG references, and appearance catalogs offline."""
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
ASSETS = SRC / 'assets'


def headings(path):
    names = set()
    for title in re.findall(r'^#{1,6} +(.+)', path.read_text(encoding='utf-8'), re.M):
        slug = re.sub(r'[^\w -]', '', title.lower().strip()).replace(' ', '-')
        name = slug
        i = 1
        while name in names:
            name = f'{slug}-{i}'
            i += 1
        names.add(name)
    return names


def check_links():
    pages = [ROOT / 'README.md', ROOT / 'CONTRIBUTING.md', ROOT / 'CHANGELOG.md', SRC / 'README.md',
             *(ROOT / 'docs').rglob('*.md'), *(ROOT / '.github').rglob('*.md')]
    errors = []
    checked = 0
    for page in pages:
        text = page.read_text(encoding='utf-8')
        text = re.sub(r'^\x60{3}.*?^\x60{3}', '', text, flags=re.S | re.M)
        links = re.findall(r'\]\(([^)\s]+)', text)
        links += re.findall(r"""<(?:a|img)\s+[^>]*?(?:href|src)=["']([^"']+)""", text)
        for link in links:
            url = urlsplit(link)
            local = re.match(r'https://github\.com/alexphillips-dev/Crimson-Core/(?:blob|tree)/(?:main|dev)/(.+)', link)
            if local:
                url = urlsplit(local[1])
                base = ROOT
            elif url.scheme or url.netloc:
                continue
            else:
                base = ROOT if url.path.startswith('/') else page.parent
            path = (base / unquote(url.path).lstrip('/')).resolve() if url.path else page
            checked += 1
            if not path.is_relative_to(ROOT) or not path.exists():
                errors.append(f'{page.relative_to(ROOT)} links to missing file {link}')
            elif path.suffix == '.md' and url.fragment and unquote(url.fragment) not in headings(path):
                errors.append(f'{page.relative_to(ROOT)} links to missing heading {link}')
    if errors:
        raise ValueError('\n'.join(errors))
    print(f'PASS  {checked} local links in {len(pages)} documents')


def check_artwork():
    for path in ASSETS.rglob('*.svg'):
        text = path.read_text(encoding='utf-8')
        svg = ElementTree.fromstring(text)
        ids = [node.attrib['id'] for node in svg.iter() if 'id' in node.attrib]
        assert len(ids) == len(set(ids)), f'Duplicate SVG id in {path}'
        refs = set(re.findall(r'''url\(["']?#([^"')]+)''', text))
        refs.update(value[1:] for node in svg.iter() for key, value in node.attrib.items()
                    if key.endswith('href') and value.startswith('#'))
        assert not refs.difference(ids), f'Missing SVG targets in {path}: {refs.difference(ids)}'

    settings, choices = json.loads(subprocess.check_output(['php', '-r', r'''
        namespace CrimsonCore;
        require 'src/lib/Theme.php';
        echo json_encode([DEFAULTS, CHOICES], JSON_THROW_ON_ERROR);
    '''], cwd=ROOT))
    preview = (ROOT / 'Crimson-Core-Preview.html').read_text(encoding='utf-8')
    fields = set(re.findall(r'<(?:input|select)\b[^>]*\bname="([^"]+)"', preview))
    palettes = json.loads((SRC / 'login-palettes.json').read_text(encoding='utf-8'))
    holidays = json.loads((SRC / 'login-holidays.json').read_text(encoding='utf-8'))
    scenes = {path.stem.removeprefix('login-') for path in ASSETS.glob('login-*.svg')}
    seasonal = {path.stem for path in (ASSETS / 'login-holidays').glob('*.svg')}
    for kind, actual, expected in [
        ('preview settings', fields, set(settings)),
        ('login palettes', set(palettes), set(choices['palette']) - {'custom', 'named'}),
        ('login artwork', scenes, set(choices['loginArt']) - {'upload'}),
        ('holiday artwork', seasonal, set(holidays)),
    ]:
        assert actual == expected, f'Inconsistent {kind}: {sorted(actual ^ expected)}'
    print('PASS  Local SVG references, preview fields, login artwork and palettes')


if __name__ == '__main__':
    check_links()
    check_artwork()

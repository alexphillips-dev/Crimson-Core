"""Optional, test-only adapters for a trusted Unraid WebGUI 7.4.1 checkout.

Only the row renderer runs, without Docker, host state, or native actions. The
native assets stay local to this disposable test server and are never packaged.
"""
import shutil
import subprocess


# Supply synthetic data to the same foreach loop used for live rows. Every
# eighth service also has a Tailscale badge so Tooltipster does real work.
DATA = r"""
if (!function_exists('_')) { function _($text) {return $text;} }
class DockerUtil {
    static function parseImageTag($tag) {return ['strRepo'=>'fixture','strTag'=>'latest'];}
}
function my_lang_time($s) {return $s;}
function my_lang_log($s) {return $s;}
function compress($text,...$args) {return $text;}
function _var($v,$key) {return $v[$key]??'';}
function var_split($value,$index) {return '';}
function my_explode($sep,$s,$n) {return explode($sep,$s,$n);}
function tailscale_stats($name) {return [];}
$containers=[]; $allInfo=[]; $autostart=[]; $names=[]; $host='192.0.2.1'; $docker=[];
for ($i=0; $i<$count; $i++) {
    $name="service-$i";
    $containers[]=['Name'=>$name,'Id'=>sprintf('%012x',$i+4096),'Manager'=>'dockerman',
        'NetworkMode'=>'bridge','TSHostname'=>$i%8 ? '' : $name,
        'Volumes'=>["/data/$name:/config:rw",'/data/media:/media:ro','/data/tmp:/tmp:rw'],
        'Ports'=>[['PublicPort'=>8100+$i,'PrivatePort'=>8080,'Driver'=>'bridge','Type'=>'tcp']],
        'Networks'=>['bridge'=>['IPAddress'=>'192.0.2.'.($i+2),'MacAddress'=>sprintf('02:00:00:00:00:%02x',$i)]],
        'ImageId'=>'dummy','Image'=>'example:latest','BaseImage'=>'','Created'=>'4 weeks','Status'=>'Up 3 days'];
    if ($i%5 === 0) array_push($containers[$i]['Volumes'], '/data/logs:/logs:rw', '/data/run:/run:rw');
    $allInfo[$name]=['running'=>true,'paused'=>false,'autostart'=>!!($i%4),'updated'=>'true',
        'template'=>'my-service.xml','icon'=>'icon-docker','registry'=>''];
}
"""


def rows(plugins, count):
    source = (plugins / 'dynamix.docker.manager/include/DockerContainers.php').read_text(encoding='utf-8')
    loop = source[source.index('foreach ($containers as $ct) {'):source.index('foreach ($images as $image) {')]
    script = f'<?php $count={int(count)};\n' + DATA + loop
    result = subprocess.run(['php', '-d', 'error_reporting=-1', '-d', 'display_errors=stderr'],
                            input=script, text=True, capture_output=True, check=True)
    assert not result.stderr and result.stdout.count("class='sortable'") == count, result.stderr
    return result.stdout


def prepare(tmp, args):
    dyn = args.plugins / 'dynamix'
    docker = args.plugins / 'dynamix.docker.manager'
    styles = dyn / 'styles'
    for sheet in ['default-color-palette', 'default-base', 'default-dynamix', 'themes/black']:
        source = styles / (sheet + '.css')
        shutil.copyfile(source, tmp / source.name)
    fonts = tmp / 'webGui/styles'
    fonts.mkdir(parents=True)
    for font in styles.glob('*.woff'):
        shutil.copyfile(font, fonts / font.name)
    images = tmp / 'plugins/dynamix.docker.manager/images'
    images.mkdir(parents=True)
    shutil.copyfile(docker / 'images/tailscale.png', images / 'tailscale.png')
    css = [styles / (name + '.css') for name in
           ['default-fonts', 'font-awesome', 'jquery.ui', 'jquery.switchbutton']]
    css.append(docker / 'sheets/DockerContainers.css')
    (tmp / 'widgets.css').write_text('\n'.join(p.read_text(encoding='utf-8') for p in css), encoding='utf-8')
    js = [args.jquery, args.jquery_ui, dyn / 'javascript/jquery.switchbutton.js']
    # Load only the two standalone plugins. The rest of dynamix.js needs a live host.
    lines = (dyn / 'javascript/dynamix.js').read_text(encoding='utf-8').splitlines()
    widgets = [lines[i+1] for i, line in enumerate(lines)
               if line.startswith(('/* tooltipster -', '/* readmore.js -'))]
    assert len(widgets) == 2 and 'tooltipster' in widgets[0] and 'readmore' in widgets[1]
    page = (docker / 'DockerContainers.page').read_text(encoding='utf-8')
    table = page[page.index('<div class="TableContainer">'):page.index('<div class="js-actions">')]
    tooltip = page[page.index("$('.TS_tooltip').tooltipster({"):page.index('(new Function(data[1]))')]
    readmore = next(line for line in page.splitlines() if "$('.docker_readmore').readmore({" in line)
    widgets.append('function nativeTooltips(){' + tooltip + '}\nfunction nativeReadmore(){' + readmore + '}')
    scripts = [p.read_text(encoding='utf-8') for p in js] + widgets
    (tmp / 'widgets.js').write_text(';\n'.join(scripts), encoding='utf-8')
    return table + '<link rel="stylesheet" href="/widgets.css"><script src="/widgets.js"></script>'

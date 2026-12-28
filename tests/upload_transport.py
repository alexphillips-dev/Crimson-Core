"""Real multipart traffic through disposable loopback nginx and PHP-FPM."""
from contextlib import ExitStack
import hashlib
import os
from pathlib import Path
import shutil
import socket
import subprocess
import time

from playwright.sync_api import sync_playwright
from browser import BASIC, ROOT, SAVE, host


def check(tmp, nginx, fpm):
    # The browser fixture has already redirected all flash and WebGUI paths.
    (tmp / 'config').mkdir(exist_ok=True)
    image = (ROOT / 'src/crimson-core.png').read_bytes()
    (tmp / 'sess_fixture').write_text('unraid_user|s:7:"fixture";')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    (tmp / 'pool.conf').write_text(f"""[global]
error_log = {tmp}/fpm.log
[fixture]
listen = {tmp}/php.sock
pm = static
pm.max_children = 1
php_admin_value[session.save_path] = {tmp}
php_admin_value[upload_max_filesize] = 2M
php_admin_value[post_max_size] = 4M
php_admin_value[upload_tmp_dir] = {tmp}
php_admin_value[opcache.enable] = 0
""")
    (tmp / 'nginx.conf').write_text(f"""
daemon off;
master_process off;
pid {tmp}/nginx.pid;
error_log {tmp}/nginx.log warn;
events {{}}
http {{
    access_log off;
    client_body_temp_path {tmp}/body;
    proxy_temp_path {tmp}/proxy;
    fastcgi_temp_path {tmp}/fastcgi;
    scgi_temp_path {tmp}/scgi;
    uwsgi_temp_path {tmp}/uwsgi;
    server {{
        listen 127.0.0.1:{port};
        client_max_body_size 3m;
        location / {{ return 404; }}
        location ~ ^/plugins/crimson-core/(save|picture)[.]php$ {{
            fastcgi_pass unix:{tmp}/php.sock;
            fastcgi_param SCRIPT_FILENAME {tmp}$uri;
            fastcgi_param REQUEST_METHOD $request_method;
            fastcgi_param CONTENT_TYPE $content_type;
            fastcgi_param CONTENT_LENGTH $content_length;
            fastcgi_param QUERY_STRING $query_string;
            fastcgi_param REDIRECT_STATUS 200;
        }}
    }}
}}
""")
    def stop(proc):
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

    with ExitStack() as stack:
        pool = subprocess.Popen([fpm, '-F', '-y', 'pool.conf'], cwd=tmp)
        stack.callback(stop, pool)
        web = subprocess.Popen([nginx, '-p', str(tmp), '-c', 'nginx.conf', '-e', 'stderr'], cwd=tmp)
        stack.callback(stop, web)
        for _ in range(100):
            if pool.poll() is not None or web.poll() is not None:
                raise RuntimeError('Could not start upload test stack')
            if (tmp/'php.sock').exists() and (tmp/'nginx.pid').exists():
                break
            time.sleep(.05)
        pw = stack.enter_context(sync_playwright())
        api = pw.request.new_context(base_url=base, extra_http_headers={'Cookie':'PHPSESSID=fixture'})
        stack.callback(api.dispose)
        for slot in ('header','login'):
            def send(data, rev=''):
                return api.post(SAVE, multipart=BASIC | dict(action='upload', slot=slot, imageRevision=rev,
                    image=dict(name='fixture.png', mimeType='image/png', buffer=data)))
            response = send(image)
            assert response.status == 200, (response.status, response.text()[:200])
            rev = response.json()['imageRevision']
            stored = tmp / 'config' / (slot + '.image')
            assert hashlib.sha256(image).hexdigest() == rev
            assert send(image).status == 409
            for data,status in [(image[:43],422),(b'x'*1600000,422),(b'x'*2200000,422),(b'x'*3200000,413)]:
                assert send(data,rev).status == status
                assert stored.read_bytes() == image
            # A cancelled body must never publish a replacement.
            with socket.create_connection(('127.0.0.1', port)) as sock:
                sock.sendall((f'POST {SAVE} HTTP/1.1\r\nHost: localhost\r\nContent-Length: 9999\r\n'
                              'Content-Type: multipart/form-data; boundary=f\r\n\r\n--f\r\n').encode())
            fresh = api.get('/plugins/crimson-core/picture.php?slot=' + slot)
            assert fresh.status == 200 and fresh.body() == image and stored.read_bytes() == image
            assert not list(stored.parent.glob('*.tmp'))
        print('PASS  nginx and PHP-FPM upload, size limits, interruption, stale writer and reload')


if __name__ == '__main__':
    nginx = shutil.which('nginx')
    fpm = shutil.which('php-fpm') or shutil.which('php-fpm' + subprocess.check_output(
        ['php','-r','echo PHP_MAJOR_VERSION.".".PHP_MINOR_VERSION;'], text=True))
    if nginx and fpm:
        with host() as (_,tmp):
            check(tmp, nginx, fpm)
    elif os.getenv('CRIMSON_CORE_REQUIRE_UPLOAD_STACK'):
        raise SystemExit('nginx and PHP-FPM required for transport checks')
    else:
        print('SKIP  install nginx and PHP-FPM for the supplemental upload transport check')

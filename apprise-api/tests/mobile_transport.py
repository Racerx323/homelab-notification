"""Run the composed mobile site and sidecar on disconnected loopback only."""
import base64
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from mobile_candidate import NAME, render


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        self.server.seen.append((self.command, self.path, any(self.headers.get(k) for k in
            ('Authorization', 'Proxy-Authorization', 'Cookie', 'X-Apprise-Mobile'))))
        self.send_response(204)
        self.end_headers()

    do_GET = do_PUT = do_PATCH = do_DELETE = do_POST

    def log_message(self, *args):
        pass


def run(*argv, data=''):
    return subprocess.run(argv, text=True, input=data, capture_output=True,
                          timeout=10, check=True).stdout.strip()


def exercise(node):
    edge, backend = render()
    root = str(Path.cwd())
    run('openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
        '-subj', '/CN=fixture', '-addext', 'subjectAltName=DNS:'+NAME+',DNS:apprise-backend.local.theama.co',
        '-keyout', 'privkey.pem', '-out', 'fullchain.pem')
    os.environ['SSL_CERT_FILE'] = root+'/fullchain.pem'
    for account in ('mobile-a', 'mobile-b', 'node-a', 'node-b'):
        password = secrets.token_urlsafe(24)
        verifier = run('caddy', 'hash-password', data=password+'\n')
        Path(account+'.users').write_text(account+' '+verifier+'\n')
        auth = 'Basic '+base64.b64encode((account+':'+password).encode()).decode()
        if account == 'mobile-'+node:
            Path('apprise-mobile.header').write_text('header_up Authorization "'+auth+'"\n')
    edge = edge.replace(NAME+' {', NAME+':9443 {')
    edge = edge.replace('10.1.0.56 fd36:5aa8:6971:1::56 {$NODE_IPV4} {$NODE_IPV6}',
                        '10.1.0.56 fd36:5aa8:6971:1::56')
    edge = edge.replace('import local_tls', 'tls fullchain.pem privkey.pem')
    edge = edge.replace('/etc/caddy/private', root).replace('10.1.3.83:8443','127.0.0.1:8443')
    backend = backend.replace('/run/apprise-auth',root).replace('/certs/current',root)
    backend = backend.replace('apprise-api:8000','127.0.0.1:18000')
    for peer, ip in [('a','10.1.0.53'),('b','10.1.0.54')]:
        backend = backend.replace(ip, '127.0.0.1' if node == peer else '127.0.0.2')
    Path('Caddyfile').write_text(backend+'\n'+edge)
    validation = subprocess.run(['caddy', 'validate', '--config', 'Caddyfile'], capture_output=True, text=True)
    if validation.returncode:
        import re
        raise RuntimeError(re.sub(r'[A-Za-z0-9+/.$]{22,}', '[redacted]', validation.stderr[-340:]))
    with HTTPServer(('127.0.0.1',18000), Receiver) as sink:
        sink.seen = []
        threading.Thread(target=sink.serve_forever, daemon=True).start()
        proc = subprocess.Popen(['caddy','run','--config','Caddyfile'], stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        try:
            def request(method, path, ip='10.1.0.3'):
                address = '[fd36:5aa8:6971:1::56]' if ':' in ip else '10.1.0.56'
                return run('curl','-q','--noproxy','*','--cacert','fullchain.pem','--interface',ip,
                    '--resolve',NAME+':9443:'+address,'--max-time','5','-s','-o','/dev/null',
                    '-w','%{http_code}','-H','Cookie: discard','-H','Authorization: Basic invalid',
                    '-H','Proxy-Authorization: Basic invalid','-H','X-Forwarded-For: 10.1.0.3',
                    '-H','X-Real-IP: 10.1.0.3','-H','X-Apprise-Mobile: invalid','-X',method,
                    'https://'+NAME+':9443'+path)
            for _ in range(50):
                if proc.poll() is not None:
                    raise RuntimeError('candidate failed to load')
                try:
                    assert request('GET','/status','10.1.4.1') == '403'
                    break
                except subprocess.CalledProcessError:
                    time.sleep(.1)
            else:
                raise RuntimeError('edge did not start')
            cases = [('GET','/status'),('POST','/notify/apprise'),('GET','/json/urls/example'),
                     ('POST','/add/example'),('PUT','/reminder/example/1'),
                     ('PATCH','/reminder/example/1'),('DELETE','/reminder/example/1')]
            assert request('GET','/cfg','fd36:5aa8:6971:2::23') == '403'
            for source in ('10.1.0.3', '10.1.3.254', 'fd36:5aa8:6971:1::23'):
                for method,path in cases:
                    result = request(method,path,source)
                    assert result == '204', (source,method,path,result)
            assert sink.seen == [(m,p,False) for m,p in cases]*3, sink.seen
            print(node, 'dual-stack forwarding, source rejection and header removal passed')
        finally:
            proc.terminate()
            proc.wait(timeout=5)
            sink.shutdown()


if __name__ == '__main__':
    if not __debug__ or not Path('/run/.containerenv').exists() or os.listdir('/sys/class/net') != ['lo']:
        raise SystemExit('require isolated container')
    os.umask(0o077)
    # Only the disposable container's loopback. No interface or route to the LAN.
    for address in ('10.1.0.56', '10.1.0.3', '10.1.3.254', '10.1.4.1'):
        run('ip', 'addr', 'add', address+'/32', 'dev', 'lo')
    for address in ('fd36:5aa8:6971:1::56', 'fd36:5aa8:6971:1::23', 'fd36:5aa8:6971:2::23'):
        run('ip', '-6', 'addr', 'add', address+'/128', 'dev', 'lo', 'nodad')
    for role in ('a','b'):
        with tempfile.TemporaryDirectory() as directory:
            os.chdir(directory)
            exercise(role)
            os.chdir('/')

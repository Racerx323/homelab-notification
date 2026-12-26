"""Exercise real Caddy authorization in the disconnected validation image."""
import base64
from http.client import HTTPConnection
from pathlib import Path
import secrets
import socket
import ssl
import subprocess
import tempfile
import time


def test():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        config = root / 'Caddyfile'
        credentials = {}
        for user in ('mobile-a', 'mobile-b'):
            secret = secrets.token_urlsafe(36)
            digest = subprocess.check_output(['caddy', 'hash-password'], input=(secret+'\n').encode())
            (root / (user+'.users')).write_bytes(user.encode()+b' '+digest.strip()+b'\n')
            credentials[user] = 'Basic '+base64.b64encode((user+':'+secret).encode()).decode()
        (root/'apprise-mobile.header').write_text('header_up Authorization "'+credentials['mobile-a']+'"\n')
        for side in ('edge', 'backend'):
            rules = Path('proposals/mobile-'+side+'.caddy').read_text()
            rules = rules.replace('/etc/caddy/private/', work+'/').replace('/run/apprise-auth/', work+'/')
            for idx, ip in enumerate(('10.1.0.0/22', '10.1.0.53', '10.1.0.54'), 2):
                rules = rules.replace(ip, '127.0.0.0/22' if idx == 2 else '127.0.0.'+str(idx))
            name = 'apprise-' + ('mobile' if side == 'edge' else 'backend') + '.local.theama.co'
            cert, key = root/'server.pem', root/'key.pem'
            subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                            '-days', '1', '-subj', '/CN='+name, '-addext', 'subjectAltName=DNS:'+name,
                            '-out', cert, '-keyout', key], check=True, capture_output=True)
            trust = ssl.create_default_context(cafile=str(cert))
            prefix = ('{\n admin off\n persist_config off\n auto_https disable_redirects\n}\n'
                      f'https://{name}:18081 {{\n bind 127.0.0.1\n tls {cert} {key}\n')
            config.write_text(prefix+rules+'respond 403\n}\n')
            subprocess.run(['caddy', 'validate', '--config', str(config)], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # Only replace the upstream after parsing the native transport.
            config.write_text(prefix+rules.split('reverse_proxy ')[0] +
                              'respond 204\n}\n}\nrespond 403\n}\n')
            proc = subprocess.Popen(['caddy', 'run', '--config', str(config)],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                for _ in range(60):
                    try:
                        client = HTTPConnection('127.0.0.1', 18081, timeout=2)
                        client.connect()
                        client.close()
                        break
                    except OSError:
                        time.sleep(.05)
                try:
                    with socket.create_connection(('127.0.0.1', 18081), 3) as sock:
                        with trust.wrap_socket(sock, server_hostname='wrong.local.theama.co'):
                            raise RuntimeError('wrong name accepted')
                except ssl.SSLError:
                    pass

                def request(ip, account, method, path, expected, marker=True):
                    conn = HTTPConnection('127.0.0.1', 18081, timeout=3,
                                          source_address=(ip if isinstance(ip, str) else '127.0.0.'+str(ip), 0))
                    conn.connect()
                    conn.sock = trust.wrap_socket(conn.sock, server_hostname=name)
                    headers = {'X-Apprise-Mobile': '1'} if marker else {}
                    headers['Host'] = name
                    if account:
                        headers['Authorization'] = credentials[account]
                    conn.request(method, path, headers=headers)
                    status = conn.getresponse().status
                    conn.close()
                    if status != expected:
                        raise RuntimeError((side, ip, method, path, status, expected))
                for ip, account in ([(2, None), ('127.0.3.254', None)] if side == 'edge'
                                    else [(3, 'mobile-a'), (4, 'mobile-b')]):
                    for method, path in [('GET', '/status'), ('GET', '/json/urls/future?privacy=1'),
                                         ('POST', '/get/example'), ('POST', '/add/future'),
                                         ('POST', '/notify/example'), ('POST', '/attach/future'),
                                         ('POST', '/move/future'), ('GET', '/auth/future'),
                                         ('POST', '/reminder/example'), ('PUT', '/reminder/example/1'),
                                         ('PATCH', '/reminder/example/1'), ('DELETE', '/reminder/example/1')]:
                        request(ip, account, method, path, 204)
                    for other in [None, *credentials]:
                        if side == 'backend' and other != account:
                            request(ip, other, 'GET', '/cfg', 401)
                    request('127.0.4.1', account, 'GET', '/cfg', 403)
                    request(ip, account, 'GET', '/unrelated', 403)
                    request(ip, account, 'TRACE', '/cfg', 403)
                    if side == 'backend':
                        request(ip, account, 'GET', '/cfg', 403, False)
                print(side, 'authorization checks passed')
            finally:
                proc.terminate()
                proc.wait(timeout=5)


if __name__ == '__main__':
    test()

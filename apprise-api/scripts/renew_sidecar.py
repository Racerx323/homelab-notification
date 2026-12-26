"""Attended SVMF sidecar renewal. No return to the exposed wildcard."""
import base64
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import socket
import ssl
import stat
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
BACKEND = 'apprise-backend.local.theama.co'


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def exchange(staged, live):
    # Atomic swap keeps the complete predecessor outside the mount.
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(-100, os.fsencode(staged), -100, os.fsencode(live), 2):
        raise OSError(ctypes.get_errno(), 'pair exchange failed')


def run(*args, limit=10):
    return subprocess.check_output(args, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                   timeout=limit, text=True).strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def node(req):
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.umask(0o077)
    check(socket.gethostname() == 'J1-SVMF' and os.geteuid() == 0, 'target')
    base = Path('/etc/apprise-sidecar')
    live = base/'certs/current'
    unit = Path('/etc/systemd/system/apprise-sidecar.service')
    boot = Path('/proc/sys/kernel/random/boot_id')
    service = 'apprise-sidecar.service'

    def mode(path, bits, gid=0):
        s = path.lstat()
        check((s.st_uid, s.st_gid, stat.S_IMODE(s.st_mode)) == (0, gid, bits)
              and (stat.S_ISDIR(s.st_mode) if bits & 0o100 else stat.S_ISREG(s.st_mode) and s.st_nlink == 1)
              and not any('posix_acl' in a for a in os.listxattr(path)), 'permissions '+path.name)

    def files(directory):
        mode(directory, 0o710, 65532)
        check(sorted(p.name for p in directory.iterdir()) == ['fullchain.pem', 'privkey.pem'], 'pair layout')
        for name in ('fullchain.pem', 'privkey.pem'):
            mode(directory/name, 0o640, 65532)
        return {p.name: digest(p.read_bytes()) for p in directory.iterdir()}

    def state():
        mode(base, 0o700)
        mode(base/'certs', 0o710, 65532)
        mode(base/'auth', 0o710, 65532)
        for path in (unit, base/'image.conf', base/'ingress.nft', base/'Caddyfile'):
            mode(path, 0o644 if path.name == 'Caddyfile' else 0o600)
            if path.name != 'image.conf':
                check(digest(path.read_bytes()) == req['sources'][path.name], 'source drift '+path.name)
        for name in ('node-a.users', 'node-b.users'):
            mode(base/'auth'/name, 0o640, 65532)
        check(run('systemctl', 'show', service, '-p', 'NeedDaemonReload', '--value') == 'no'
              and run('systemctl', 'show', service, '-p', 'DropInPaths', '--value') == '', 'unit drift')
        read_guard((base/'ingress.nft').read_text())
        peers = {}
        for peer in ('apprise-api', 'mailrise'):
            check(run('systemctl', 'is-active', peer) == 'active', 'peer')
            peers[peer] = run('systemctl', 'show', peer, '-p', 'InvocationID', '--value')
        return dict(boot=boot.read_text().strip(), peers=peers, image=re.fullmatch(
            'CADDY_SIDECAR_ID=([0-9a-f]{64})', (base/'image.conf').read_text().strip())[1])

    def running():
        check(run('systemctl', 'is-active', service) == 'active', 'inactive')
        cid = capture_cid(before['image'])
        info = json.loads(run('podman', 'inspect', cid))[0]
        check(set(info['NetworkSettings']['Networks']) == {'notify-network'}
              and run('podman', 'port', cid, '8443/tcp') == '10.1.3.83:8443', 'network')
        mounts = {(m['Source'], m['Destination'], m['RW']) for m in info['Mounts']}
        check(mounts == {('/etc/apprise-sidecar/'+src, dest, False) for src, dest in
                         [('auth', '/run/apprise-auth'), ('certs', '/certs'), ('Caddyfile', '/etc/caddy/Caddyfile')]}
              | {('/run/apprise-sidecar/'+k, '/'+k, True) for k in ('data', 'config')}, 'mount drift')
        return cid

    before = state()
    cid = running()
    old = files(live)
    pem = (live/'fullchain.pem').read_text().split('-----END CERTIFICATE-----')[0]+'-----END CERTIFICATE-----'
    check(digest(ssl.PEM_cert_to_DER_cert(pem)) == req['previous'], 'previous leaf')
    snapshot = dict(state=before, cid=cid, old=old)
    if 'pair' not in req:
        print(json.dumps(snapshot))
        return
    check(snapshot == req['snapshot'], 'admission drift')
    attempt = Path(tempfile.mkdtemp(prefix='renew-', dir=base))
    staged = attempt/'certs/current'
    staged.mkdir(parents=True)
    for path in (staged.parent, staged):
        os.chown(path, 0, 65532)
        path.chmod(0o710)
    for name in ('privkey.pem', 'fullchain.pem'):
        path = staged/name
        with path.open('xb') as f:
            f.write(base64.b64decode(req['pair'][name], validate=True))
            f.flush()
            os.fchown(f.fileno(), 0, 65532)
            os.fchmod(f.fileno(), 0o640)
            os.fsync(f.fileno())
    check(files(staged) == req['expected'], 'staging')
    shutil.copyfile(base/'Caddyfile', attempt/'Caddyfile')
    (attempt/'Caddyfile').chmod(0o644)
    with tempfile.TemporaryDirectory(dir='/run') as runtime:
        for name in ('data', 'config'):
            path = Path(runtime)/name
            path.mkdir(mode=0o700)
            os.chown(path, 65532, 65532)
        result = validate(before['image'], runtime, attempt.name, directory=attempt,
                          authenticated=True, auth_directory=base/'auth')
        check(result['state'] == 'exited' and result['exit'] == 0, 'native validation')
        check(subprocess.run(['podman', 'container', 'exists', attempt.name], timeout=5).returncode == 1,
              'validation residue')
    check(state() == before and running() == cid and files(live) == old
          and files(staged) == req['expected'], 'pre-stop drift')
    print('validated, stopping sidecar only', flush=True)
    run('systemctl', 'stop', service, limit=40)
    wait_removed(cid, time.monotonic()+30)
    check(run('systemctl', 'show', service, '-p', 'ActiveState', '--value') == 'inactive'
          and state() == before and files(live) == old, 'stop drift')
    exchange(staged, live)
    check(files(live) == req['expected'] and files(staged) == old and state() == before, 'exchange drift')
    print('new pair verified, retained predecessor', attempt.name, flush=True)
    run('systemctl', 'start', service, limit=60)
    check(running() != cid and state() == before and files(live) == req['expected'], 'restart drift')
    print('new sidecar active, peers unchanged')


def ssh(ip, script, data):
    import shlex
    return subprocess.run(['ssh', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes', '-oConnectTimeout=6',
                           '-i', str(Path.home()/'.ssh/ed25519'), 'pi@'+ip,
                           shlex.join(['sudo', '-n', '/usr/bin/python3', '-IB', '-c', script])],
                          input=json.dumps(data).encode(), capture_output=True, timeout=250)


def proxy(host, ip, expected, chain):
    result = ssh(ip, """
import hashlib,json,re,socket,ssl,subprocess,sys
p=json.load(sys.stdin)
if socket.gethostname()!=p['host']: sys.exit(1)
name=p['name']
def get(*args, data=b''):
    return subprocess.check_output(args,input=data,stderr=subprocess.PIPE,timeout=10).decode().strip()
if p['chain']:
    import os
    leaf, issuers=p['chain'].split('-----END CERTIFICATE-----',1)
    with os.fdopen(os.memfd_create('public-issuers'),'w') as f:
        f.write(issuers)
        f.seek(0)
        subprocess.run(['openssl','verify','-purpose','sslserver','-verify_hostname',name,'-untrusted',
                        '/proc/self/fd/'+str(f.fileno())],pass_fds=(f.fileno(),),
                       input=(leaf+'-----END CERTIFICATE-----').encode(),check=True,capture_output=True,timeout=10)
out=get('openssl','s_client','-connect','10.1.3.83:8443','-servername',name,'-verify_hostname',name,
        '-verify_return_error','-showcerts')
certs=re.findall('-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----',out,re.S)
ids=[hashlib.sha256(ssl.PEM_cert_to_DER_cert(c)).hexdigest() for c in certs]
if ids[:len(p['ids'])]!=p['ids'] or (p['exact'] and len(ids)!=len(p['ids'])): sys.exit(2)
status=get('curl','-q','--noproxy','*','--max-time','8','--resolve',name+':8443:10.1.3.83','-sS',
           '-o','/dev/null','-w','%{http_code} %{local_ip} %{ssl_verify_result}','https://'+name+':8443/status')
if status!='200 '+p['ip']+' 0': sys.exit(3)
print(status,get('openssl','x509','-noout','-enddate',data=certs[0].encode()))
""", dict(host=host, ip=ip, ids=expected, name=BACKEND, exact=not chain, chain=chain))
    check(result.returncode == 0, 'proxy '+host+' status '+str(result.returncode))
    print(host, result.stdout.decode().strip(), flush=True)


def main(review, record, phase):
    sys.path[:0] = [str(ROOT), str(ROOT.parents[2]/'homelab-server-configs/Webmin/scripts')]
    import validate_sidecar
    from webmin_renew import staged_material, certs
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.umask(0o077)
    check(phase in ('preview', 'activate', 'verify'), 'phase')
    r = json.loads(Path(review).read_bytes())
    values = staged_material([BACKEND], r['identity'], previous=r['previous'])
    decoded = {k: base64.b64decode(v, validate=True) for k, v in values.items()}
    check({k: digest(v) for k, v in decoded.items()} == r['candidate'], 'candidate drift')
    chain = decoded['leaf']+decoded['issuers']
    ids = [digest(ssl.PEM_cert_to_DER_cert(c.decode())) for c in certs(chain)]
    check(ids[0] == r['identity'] and len(ids) > 1, 'chain')
    def both(new):
        for host, ip in [('j1-svpihole00', '10.1.0.54'), ('j1-svpihole0', '10.1.0.53')]:
            proxy(host, ip, ids if new else [r['previous']], '' if new else chain.decode())
    if phase == 'verify':
        both(True)
        return
    both(False)
    t = ROOT.parent/'templates'
    sources = {'apprise-sidecar.service': digest(validate_sidecar.authenticated_unit(
        (t/'apprise-sidecar.service').read_text()).encode()),
        'Caddyfile': digest((t/'apprise-authenticated.Caddyfile').read_bytes()),
        'ingress.nft': digest((t/'apprise-ingress.nft').read_bytes())}
    code = Path(__file__).read_text().split('def ssh(')[0].replace(
        'ROOT = Path(__file__).resolve().parent', '') + (ROOT/'sidecar_checks.py').read_text() + '\n' + (
        ROOT/'validate_sidecar.py').read_text() + '\nnode(json.load(sys.stdin))'
    packet = dict(sources=sources, previous=r['previous'], expected={
        'fullchain.pem': digest(chain), 'privkey.pem': digest(decoded['key'])}, code=digest(code.encode()+Path(__file__).read_bytes()))
    path = Path(record)
    check(path.parent.stat().st_mode & 0o077 == 0, 'private review required')
    if phase == 'activate':
        saved = json.loads(path.read_bytes())
        check(saved['packet'] == packet, 'review drift')
        packet.update(snapshot=saved['snapshot'], pair={'fullchain.pem': base64.b64encode(chain).decode(),
                                                       'privkey.pem': values['key']})
    response = ssh('10.1.3.83', code, packet)
    if response.returncode:
        print('host status', response.returncode, 'last phase', response.stdout.decode().strip()[:160])
        errors = response.stderr.decode().splitlines()
        if errors and re.fullmatch(r'RuntimeError: [a-zA-Z ._-]+', errors[-1]):
            print(errors[-1])
        raise SystemExit(1)
    if phase == 'preview':
        with path.open('x') as out:
            json.dump(dict(packet=packet, snapshot=json.loads(response.stdout)), out)
        print('SVMF admission passed')
    else:
        print(response.stdout.decode())
        both(True)


if __name__ == '__main__':
    main(*sys.argv[1:])

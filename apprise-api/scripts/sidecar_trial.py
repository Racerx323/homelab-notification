"""One attended W-015 window. No operations on import or direct invocation.

The controller sends the reviewed source with literal arguments to each host.
Remote programs have the helper definitions inline. Local imports use the
same checks from the owning repository.
"""
import json
import shlex
import subprocess
import time

if 'verify_services' not in globals():
    from sidecar_checks import (
        NAME, capture_cid, independent_source, read_guard, service_snapshot,
        translations, verify_delta, verify_retirement, verify_services,
        verify_translation, wait_removed,
    )


def backend(inputs_record, addresses, admission=None, expected_nat=None, limit=None):
    """Read-only admission first. A separate call binds the same boot and services."""
    hashes, image, digest, fp = inputs_record
    import os, subprocess as sp, sys, json, hashlib, stat, pathlib, time, re, select
    P = pathlib.Path
    os.umask(0o077)

    def log(*args):
        try:
            print(*args, flush=True)
        except OSError:
            pass

    def check(value, why):
        if not value:
            raise SystemExit('HOLD ' + why)

    def get(*args):
        return sp.check_output(args, text=True, timeout=10).strip()

    def continuity():
        check(os.getuid() == 0 and get('hostname', '-s') == 'J1-SVMF'
              and os.uname().machine == 'aarch64'
              and get('cat', '/proc/sys/kernel/random/boot_id') == boot, 'identity')

    def meta(p, mode, gid=0):
        s = p.lstat()
        expected_type = (stat.S_ISDIR(s.st_mode) if mode & 0o100 else
                         stat.S_ISREG(s.st_mode) and s.st_nlink == 1)
        check(expected_type and s.st_uid == 0 and s.st_gid == gid
              and stat.S_IMODE(s.st_mode) == mode
              and not any(x.startswith('system.posix_acl') for x in os.listxattr(p)),
              p.name + ' permissions')

    def absent(p):
        check(not os.path.lexists(p), 'path ' + str(p))

    def services():
        s = get('systemctl', 'show', 'apprise-api.service', 'mailrise.service', '-p', 'ActiveState', '-p', 'InvocationID', '-p', 'NRestarts')
        check(s.count('ActiveState=active') == 2 and s.count('InvocationID=') == 2 and (s.count('NRestarts=') == 2), 'services')
        return s

    def listen(port):
        return get('ss', '-H', '-ltn', 'sport = :' + str(port))

    def prop(k):
        return get('systemctl', 'show', unit, '-p', k, '--value')

    def rules():
        return get('nft', '-nn', 'list', 'ruleset')

    def normalized(s):
        return re.sub('counter packets [0-9]+ bytes [0-9]+', 'counter', s)

    def baseline():
        continuity()
        check(prop('LoadState') == 'not-found' and prop('ActiveState') == 'inactive', 'existing unit')
        for root in get('systemd-analyze', 'unit-paths').splitlines():
            absent(P(root) / unit)
            absent(P(root) / (unit + '.d'))
        absent('/run/apprise-sidecar')
        check(sp.run(['podman', 'container', 'exists', 'apprise-sidecar'], timeout=5).returncode == 1, 'container')
        check(not listen(8443) and listen(8000) and ('apprise_backend' not in get('nft', 'list', 'tables')), 'publication')
        check(not re.search('\\b8443\\b', normalized(rules())), 'port conflict')

    def endpoints():
        out = []
        for n in ('apprise-api', 'mailrise'):
            fields = get('podman', 'inspect', '--type', 'container', '--format', '{{.Id}} {{.State.Running}} {{json .NetworkSettings.Networks}}', n).split(maxsplit=2)
            check(fields[1] == 'true', 'peer state')
            out.append((fields[0], json.loads(fields[2])['notify-network']['IPAddress']))
        return out

    def inputs():
        continuity()
        meta(d, 0o700)
        for name, h in hashes.items():
            p = d / name
            meta(p, 0o644 if name == 'Caddyfile' else 0o600)
            check(hashlib.sha256(p.read_bytes()).hexdigest() == h, 'input drift ' + name)
        cert = d / 'certs/current'
        for p in [cert.parent, cert]:
            meta(p, 0o710, 65532)
        for n in ['fullchain.pem', 'privkey.pem']:
            meta(cert / n, 0o640, 65532)
        leaf = str(cert / 'fullchain.pem')
        check(get('openssl', 'x509', '-in', leaf, '-noout', '-fingerprint', '-sha256').split('=')[-1] == fp, 'leaf')
        get('openssl', 'x509', '-in', leaf, '-noout', '-checkend', '604800')
        get('openssl', 'verify', '-purpose', 'sslserver', '-verify_hostname', 'apprise-backend.local.theama.co', '-untrusted', leaf, leaf)
        im = json.loads(get('podman', 'image', 'inspect', image))[0]
        spec = [im.get('Id', im.get('ID', '')), im['Digest'], im['Architecture']]
        check(spec[0].removeprefix('sha256:') == image and spec[1:] == [digest, 'arm64'], 'image')
        seen = (services(), listen(8000), endpoints())
        log('service snapshot', json.dumps(seen))
        verify_services((original, http, peers), seen)
    boot = get('cat', '/proc/sys/kernel/random/boot_id')
    continuity()
    d = P('/etc/apprise-sidecar')
    unit = 'apprise-sidecar.service'
    path = P('/etc/systemd/system') / unit
    meta(path.parent, 0o755)
    if admission is None:
        baseline()
        original = services()
        http = listen(8000)
        peers = endpoints()
        inputs()
        print('inputs verified')
        for _ in range(2):
            get('nft', '-c', '-f', str(d / 'ingress.nft'))
        actual = {a['local'] for i in json.loads(get('ip', '-j', 'addr', 'show', 'dev', 'eth0')) for a in i['addr_info'] if a['scope'] == 'global'}
        check(set(addresses) == actual, 'addresses')
        for a in ['10.1.0.53', '10.1.0.54', '10.1.2.170', 'fd36:5aa8:6971:1::170']:
            route = get('ip', 'route', 'get', a).split()
            check('via' not in route and route[route.index('dev') + 1] == 'eth0', 'return route')
        net = json.loads(get('podman', 'network', 'inspect', 'notify-network'))[0]
        check(net['dns_enabled'] and net['network_interface'] == 'podman1' and (net['subnets'][0]['subnet'] == '10.89.0.0/24'), 'network')
        check('apprise-api' not in get('podman', 'exec', 'mailrise', 'cat', '/etc/hosts'), 'static entry')
        reply = get('podman', 'exec', 'mailrise', 'python3', '-IB', '-c', 'import socket; print(*set(r[4][0] for r in socket.getaddrinfo("apprise-api",8000)))')
        check(reply == peers[0][1], 'peer DNS')
        inputs()
        baseline()
        print('translation', json.dumps(translations(rules())))
        print('forward', json.dumps([line for line in normalized(rules()).splitlines() if any((k in line for k in ('hook forward', 'podman1', '10.89.0.0/24', 'forward {', 'FORWARD {')))]))
        print(json.dumps([boot, original, http, peers]))
        return
    prior, original, http, peers = admission
    check(prior == boot, 'boot')
    import signal
    signal.signal(signal.SIGHUP, signal.SIG_IGN)

    def verified():
        continuity()
        meta(path, 0o600)
        check(path.stat().st_nlink == 1 and hashlib.sha256(path.read_bytes()).hexdigest() == hashes[unit], 'unit drift')

    def bounded():
        check(time.time() < limit - 90 and time.monotonic() < deadline - 690, 'shutdown reserve')
        continuity()

    def table():
        return 'table inet apprise_backend' in get('nft', 'list', 'tables').splitlines()
    baseline()
    inputs()
    deadline = time.monotonic() + (limit + 600 - time.time())
    bounded()
    before = rules()
    log('translation', json.dumps(translations(before)))
    check(translations(before) == expected_nat, 'translation changed')
    reviewed = (d / 'ingress.nft').read_text()
    cid = None
    installed = started = False

    def stop():
        verified()
        if started:
            check(prop('FragmentPath') == str(path) and (not prop('DropInPaths')), 'unit identity')
            rc = sp.run(['systemctl', 'stop', unit], timeout=55).returncode
            state = prop('ActiveState')
            log('stop', rc, state, 'listener', bool(listen(8443)))
            check(cid is not None, 'no retained identity; hold')
            if rc != 0 and state in ('inactive', 'failed'):
                remaining = json.loads(get('podman', 'inspect', '--type', 'container', '--format', '{{json .State.Running}}', cid))
                if remaining:
                    check(get('podman', 'inspect', '--type', 'container', '--format', '{{.Id}} {{.Image}}', NAME).replace('sha256:', '') == cid + ' ' + image, 'CID')
                    get('podman', 'stop', '--time', '10', cid)
            check(state in ('inactive', 'failed'), 'stop incomplete')
            try:
                wait_removed(cid, deadline)
            except Exception:
                log('retirement hold', get('podman', 'ps', '-a', '--no-trunc', '--filter', 'id=' + cid, '--format', '{{.ID}} {{.Status}}'), listen(8443))
                raise
            log('absence confirmed')
            check(not listen(8443), 'listener')
            check(table(), 'guard missing')
            remaining_rules = rules()
            log('post-stop NAT', json.dumps(translations(remaining_rules)))
            verify_retirement(reviewed, remaining_rules, expected_nat)
            verified()
            read_guard(reviewed)
            get('nft', 'delete', 'table', 'inet', 'apprise_backend')
            log('guard retired')
        check(not table() and (not listen(8443)), 'remaining publication')
        verified()
        path.unlink()
        get('systemctl', 'daemon-reload')
        baseline()
        inputs()
        log('baseline restored')
    try:
        bounded()
        with path.open('xb') as f:
            f.write((d / unit).read_bytes())
        installed = True
        verified()
        get('systemctl', 'daemon-reload')
        check(prop('LoadState') == 'loaded' and prop('FragmentPath') == str(path)
              and not prop('DropInPaths') and prop('UnitFileState') == 'disabled'
              and prop('ActiveState') == 'inactive', 'unit load')
        check(all(('apprise-api.service' in prop(k).split() for k in ['Requires', 'After', 'PartOf'])), 'dependencies')
        inputs()
        check(not table() and (not listen(8443)), 'publication drift')
        bounded()
        check(time.time() < limit - 300, 'start reserve')
        # A missing controller must not leave the trial waiting for probes.
        signal.signal(signal.SIGALRM, lambda *_: sys.exit('shutdown deadline'))
        signal.setitimer(signal.ITIMER_REAL, min(limit - time.time(), deadline - 600 - time.monotonic()))
        started = True
        rc = sp.run(['systemctl', 'start', unit], timeout=110).returncode
        cid = capture_cid(image)
        log('identity', cid)
        log('start', rc, prop('ActiveState'))
        check(rc == 0 and prop('ActiveState') == 'active', 'startup')
        counts = read_guard(reviewed)
        mapping = get('podman', 'port', cid, '8443/tcp')
        sockets = listen(8443).splitlines()
        net = json.loads(get('podman', 'inspect', '--type', 'container', '--format', '{{json .NetworkSettings.Networks}}', cid))
        ip = net['notify-network']['IPAddress']
        current = rules()
        nat = translations(current)
        log('mapping', mapping, sockets, ip, nat, counts)
        check(mapping == '10.1.3.83:8443' and len(get('podman', 'port', cid).splitlines()) == 1, 'mapping')
        check(len(sockets) == 1 and sockets[0].split()[3] == mapping, 'listener')
        check(list(net) == ['notify-network'] and 'dev podman1' in get('ip', 'route', 'get', ip), 'network')
        verify_translation(expected_nat, current, ip)
        inputs()
        for index in range(6):
            bounded()
            counts = read_guard(reviewed)
            print('PROBE', index, flush=True)
            check(select.select([sys.stdin], [], [], 35)[0] and sys.stdin.readline().strip() == 'ok', 'probe lost or failed')
            now = read_guard(reviewed)
            delta = [a - b for a, b in zip(now, counts)]
            log('delta', index, delta)
            verify_delta(index, counts, now)
            continuity()
            check(capture_cid(image) == cid and services() == original, 'continuity')
        inputs()
        log('checks passed')
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        if installed:
            stop()

def client(host, ip, addresses, admission=None, index=0):
    import os, subprocess as sp, json

    def current():
        with open('/proc/sys/kernel/random/boot_id') as stream:
            return stream.read().strip()
    if os.uname().nodename.split('.')[0] != host:
        raise ValueError('host')

    def lookup(addr):
        r = sp.run(['ip', 'route', 'get', addr], capture_output=True, text=True, timeout=5)
        print('route', json.dumps([addr, r.returncode, r.stdout, r.stderr]))
        if r.returncode != 0:
            raise ValueError('route lookup failed')
        if host != 'j2-svpi4mf':
            fields = r.stdout.split()
            if not ('via' not in fields and fields[fields.index('src') + 1] == ip and (fields[fields.index('dev') + 1] == 'eth0')):
                raise ValueError('probe check failed')
            return ip
        local = {i['ifname']: [(a['local'], a['prefixlen'], a['scope']) for a in i['addr_info'] if a['scope'] == 'global'] for i in json.loads(sp.check_output(['ip', '-j', 'address', 'show', 'dev', 'eth0'], timeout=5))}
        print('local', json.dumps(local))
        return independent_source(addr, r.stdout, local)
    if admission is None:
        prior = current()
        selected = [lookup(addr) for addr in (addresses if host == 'j2-svpi4mf' else addresses[:1])]
        if not prior or prior != current():
            raise ValueError('probe check failed')
        print(json.dumps([prior, selected]))
        return
    prior, sources = admission
    addr = addresses[index]
    src = sources[index]
    if prior != current() or lookup(addr) != src:
        raise ValueError('probe identity or route drift')
    if host == 'j2-svpi4mf':
        import socket
        with socket.socket(socket.AF_INET6 if ':' in addr else socket.AF_INET) as sock:
            sock.settimeout(2)
            sock.bind((src, 0))
            try:
                sock.connect((addr, 8443))
            except socket.timeout:
                print('timeout', addr)
            else:
                raise SystemExit('unexpected reachability')
    else:
        name = 'apprise-backend.local.theama.co'
        r = sp.run(['curl', '-q', '--noproxy', '*', '--proto', '=https', '-sS', '--max-time', '8', '--connect-timeout', '4', '--resolve', name + ':8443:10.1.3.83', '-o', '/dev/null', '-w', '%{http_code} %{local_ip} %{ssl_verify_result}', 'https://' + name + ':8443/status'], capture_output=True, text=True, timeout=12)
        print('GET', r.returncode, r.stdout)
        if not (r.returncode == 0 and r.stdout == '200 ' + src + ' 0'):
            raise ValueError('probe check failed')
    if current() != prior:
        raise ValueError('probe check failed')


# Controller functions.

BACKEND = 'J1-SVMF'
PROXIES = ('j1-svpihole0', 'j1-svpihole00')
CLIENT = 'j2-svpi4mf'
TARGETS = {BACKEND: '10.1.3.83', PROXIES[0]: '10.1.0.53',
           PROXIES[1]: '10.1.0.54', CLIENT: '10.1.2.170'}


def program(source, host, review, admission=None, index=0, limit=None):
    """Bind data as literals. Never execute an old receipt or load code from it."""
    addresses = review['destinations']
    if len(set(addresses)) != 4 or addresses[0] != TARGETS[BACKEND]:
        raise ValueError('unexpected target inventory')
    if host == BACKEND:
        args = [review['inputs'], addresses]
        if admission is not None:
            args.extend([admission[host], admission['translation'], limit])
        call = 'backend'
    else:
        args = [host, TARGETS[host], addresses, admission and admission[host], index]
        call = 'client'
    body = source + '\n' + call + '(*' + repr(args) + ')\n'
    compile(body, '<trial>', 'exec')
    return body


def read_admission(outputs):
    data = {host: json.loads(outputs[host].splitlines()[-1]) for host in TARGETS}
    boot, services, listener, peers = data[BACKEND]
    service_snapshot(services, listener, peers)
    if not boot or len(data[CLIENT][1]) != 4:
        raise ValueError('incomplete admission')
    for host in PROXIES:
        if data[host][1] != [TARGETS[host]]:
            raise ValueError('proxy source changed')
    records = [json.loads(line.removeprefix('translation '))
               for line in outputs[BACKEND].splitlines() if line.startswith('translation ')]
    if len(records) != 1 or not records[0]:
        raise ValueError('missing or ambiguous translation baseline')
    data['translation'] = records[0]
    return data


def probe_order():
    return [(CLIENT, i) for i in range(4)] + [(host, 0) for host in PROXIES]


def ssh(host):
    user = 'ama' if host == CLIENT else 'pi'
    return ['ssh', '-T', '-F', '/dev/null', '-o', 'BatchMode=yes',
            '-o', 'StrictHostKeyChecking=yes', '-o', 'UpdateHostKeys=no',
            '-o', 'IdentityFile=none', '-o', 'ForwardAgent=no',
            '-o', 'ClearAllForwardings=yes', '-o', 'ConnectionAttempts=1',
            '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=10',
            '-o', 'ServerAliveCountMax=3', user + '@' + TARGETS[host]]


def observe(directory, name, host, body):
    command = 'cd / && test "$(hostname -s)" = ' + host + ' && '
    command += ('sudo -n ' if host == BACKEND else '') + '/usr/bin/python3 -IBu -'
    with (directory / (name + '.out')).open('x') as out, (directory / (name + '.err')).open('x') as err:
        result = subprocess.run(ssh(host) + [command], text=True, input=body,
                                stdout=out, stderr=err, timeout=100 if host == BACKEND else 26)
    (directory / (name + '.status')).write_text(str(result.returncode))
    result.check_returncode()
    return (directory / (name + '.out')).read_text()


def verified_source(review, workspace):
    """Read only the two fixed program paths from the reviewed tree."""
    import hashlib
    parts = []
    for name in ('sidecar_checks.py', 'sidecar_trial.py'):
        relative = 'homelab-notification/apprise-api/scripts/' + name
        data = (workspace / relative).read_bytes()
        if hashlib.sha256(data).hexdigest() != review['files'][relative]:
            raise ValueError('reviewed source drift: ' + name)
        parts.append(data.decode())
    return '\n'.join(parts)


def attended_trial(directory, review, workspace, approved_at, review_preflight):
    """One authorized window. Caller supplies verified source and private new directory."""
    source = verified_source(review, workspace)
    limit = approved_at + 1200
    if not approved_at <= time.time() < limit - 300:
        raise ValueError('outside approved start window')
    directory.mkdir(mode=0o700)
    (directory / 'review.json').write_text(json.dumps(review))
    (directory / 'started').write_text(str(approved_at))
    outputs = {}
    for host in TARGETS:
        if time.time() >= limit - 300:
            raise ValueError('insufficient preflight budget')
        outputs[host] = observe(directory, host, host, program(source, host, review))
    admission = read_admission(outputs)
    if review_preflight(outputs) is not True or time.time() >= limit - 300:
        raise ValueError('hold before writes')
    if source != verified_source(review, workspace):
        raise ValueError('controller changed during preflight')
    body = program(source, BACKEND, review, admission, limit=limit)
    probes = [(host, program(source, host, review, admission, index))
              for host, index in probe_order()]
    (directory / 'scope').write_text(json.dumps([body, probes]))
    command = 'cd / && test "$(hostname -s)" = J1-SVMF && sudo -n /usr/bin/python3 -IBu -c '
    with (directory / 'trial.out').open('x') as out, (directory / 'trial.err').open('x') as err:
        process = subprocess.Popen(ssh(BACKEND) + [command + shlex.quote(body)],
                                   text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err)
        count = 0
        try:
            for line in process.stdout:
                out.write(line)
                out.flush()
                if line.startswith('PROBE '):
                    if line.strip() != f'PROBE {count}' or time.time() >= limit - 60:
                        raise ValueError('unexpected probe or deadline')
                    host, probe = probes[count]
                    observe(directory, f'probe{count}', host, probe)
                    count += 1
                    process.stdin.write('ok\n')
                    process.stdin.flush()
        finally:
            try:
                process.stdin.close()
            finally:
                (directory / 'trial.status').write_text(str(process.wait()))
    lines = (directory / 'trial.out').read_text().splitlines()
    if process.returncode or count != 6 or lines[-1:] != ['baseline restored'] or 'checks passed' not in lines:
        raise RuntimeError('inspect trial and cleanup evidence before proceeding')

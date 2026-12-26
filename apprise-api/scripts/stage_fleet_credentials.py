"""First issuance only. No terminal values, no retries or replacement."""
import http.client
import json
from pathlib import Path
import resource
import secrets
import shlex
import subprocess
import sys

PROJECT = 'homelab-fleet-senders'
COMMON = ['--no-check-version', '--attempts', '1']
CONFIG = ['-p', PROJECT, '-c', 'prd', *COMMON]
SSH = ['ssh', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes', '-oConnectTimeout=6', 'ama@10.1.3.75']
WS = Path(__file__).resolve().parents[3]


def require(value):
    if not value:
        raise RuntimeError('sender admission or verification failed')


def run(args, data=b''):
    result = subprocess.run(args, input=data, capture_output=True, timeout=40)
    require(result.returncode == 0)
    return result.stdout.strip()


def check_access():
    token = run(['doppler', 'configure', 'get', 'token', '--plain', *COMMON]).decode()

    def get(path):
        conn = http.client.HTTPSConnection('api.doppler.com', timeout=12)
        try:
            conn.request('GET', '/v3/'+path, headers={'Authorization': 'Bearer '+token})
            response = conn.getresponse()
            require(response.status == 200)
            return json.loads(response.read())
        finally:
            conn.close()
    users = get('workplace/users')['workplace_users']
    members = get('projects/project/members?project='+PROJECT)['members']
    require(len(users) == len(members) == 1 and users[0]['access'] == 'owner')
    require(members[0]['type'] == 'workplace_user' and members[0]['slug'] == users[0]['id'])
    require(get('configs/config/tokens?config=prd&project='+PROJECT)['tokens'] == [])


def issue_ntp():
    """Issue both sender secrets in their existing store. No host or proxy writes."""
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    check_access()
    def inventory():
        return set(json.loads(run(['doppler', 'secrets', '--only-names', '--json', *CONFIG])))
    original = inventory()
    keys = ('NTP_RELEASE_51_PASSWORD', 'NTP_RELEASE_50_PASSWORD')
    require(original.isdisjoint(keys))
    values = {key: secrets.token_urlsafe(36).encode() for key in keys}
    require(len(set(values.values())) == 2 and all(len(v) == 48 for v in values.values()))
    expected = original.copy()
    for name in keys:
        require(inventory() == expected)
        print(name, 'first issuance started', flush=True)
        run(['doppler', 'secrets', 'set', name, '--no-interactive', *CONFIG], values[name])
        expected.add(name)
        require(inventory() == expected)
        require(secrets.compare_digest(run(['doppler', 'secrets', 'get', name, '--plain', *CONFIG]), values[name]))
        print(name, 'custody verified', flush=True)
    check_access()


def main(record):
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    path = Path(record)
    require(path.parent.stat().st_mode & 0o077 == 0)
    windows = path.read_text().strip() + r'\Stage-RepoSyncCredential.ps1'
    local = WS/'homelab-scripts/windows/wsl-code-directory-sync/Stage-RepoSyncCredential.ps1'
    require(Path(run(['wslpath', '-u', windows]).decode()).read_bytes() == local.read_bytes())
    win = ['/mnt/c/Program Files/PowerShell/7/pwsh.exe', '-NoProfile', '-NonInteractive', '-File', windows]
    require(run(win) == b'ready')
    boot = run(SSH+['cat /proc/sys/kernel/random/boot_id']).decode()
    source = WS/'homelab-monitoring-observability/uptime-kuma/operations/alerts/provision.py'
    pi = ['sudo', '-n', '/usr/bin/python3', '-IB', '-c', source.read_text()]
    require(run(SSH+[shlex.join(pi+['check', boot])]) == b'ready')
    check_access()
    names = set(json.loads(run(['doppler', 'secrets', '--only-names', '--json', *CONFIG])))
    require(names == {'DOPPLER_PROJECT', 'DOPPLER_ENVIRONMENT', 'DOPPLER_CONFIG'})
    values = {name: secrets.token_urlsafe(36).encode() for name in ('WINDOWS_REPOSYNC_PASSWORD', 'KUMA_ALERTS_PASSWORD')}
    require(len(set(values.values())) == 2)
    for key, value in values.items():
        print(key, 'entering protected storage', flush=True)
        run(['doppler', 'secrets', 'set', key, *CONFIG], value)
        require(secrets.compare_digest(run(['doppler', 'secrets', 'get', key, '--plain', *CONFIG]), value))
        print(key, 'storage verified', flush=True)
    check_access()
    require(run(win+['-Apply'], values['WINDOWS_REPOSYNC_PASSWORD']+b'\n') == b'verified')
    print('Windows DPAPI verified', flush=True)
    require(run(SSH+[shlex.join(pi+['stage', boot])], values['KUMA_ALERTS_PASSWORD']) == b'verified')
    print('Pi 3 verified', flush=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['--issue-ntp']:
        issue_ntp()
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        raise SystemExit('expected one approved operation')

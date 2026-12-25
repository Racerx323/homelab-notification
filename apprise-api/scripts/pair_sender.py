"""One bounded paired admission per reviewed sender."""
import hashlib
import os
from pathlib import Path
import resource
import runpy
import shlex
import sys

HERE = Path(__file__).resolve()
stage = runpy.run_path(str(HERE.with_name('stage_fleet_credentials.py')))
handoff = runpy.run_path(str(HERE.with_name('fleet_pair.py')))['handoff']
run, require = stage['run'], stage['require']
server = stage['WS']/'homelab-server-configs'
outer = server/'Caddy/scripts/run-serving-health-deployment-outer.sh'
controller = server/'Nautobot/ansible/scripts/run-weekly-sender.py'
probe = """
import os,stat,secrets,sys,socket
from pathlib import Path
host, directory, mode = {
    'alerts': ('j2-svpi3bmf', 'kuma-alerts', 0o400),
    'ntp51': ('j2-svntp1', 'ntp-release-check', 0o600),
    'ntp50': ('j2-svntp', 'ntp-release-check', 0o600)
}[sys.argv[2]]
p=Path('/etc')/directory/'apprise-password'
if directory=='ntp-release-check':
    d=p.parent.lstat()
    if not stat.S_ISDIR(d.st_mode) or d.st_uid or d.st_gid or stat.S_IMODE(d.st_mode)!=0o700:
        raise SystemExit(1)
s=p.lstat()
if (socket.gethostname()!=host or Path('/proc/sys/kernel/random/boot_id').read_text().strip()!=sys.argv[1]
        or s.st_uid!=0 or not stat.S_ISREG(s.st_mode) or stat.S_IMODE(s.st_mode)!=mode
        or s.st_nlink!=1 or not secrets.compare_digest(p.read_bytes(),sys.stdin.buffer.read(50))):
    raise SystemExit(1)
print('match')
"""


def windows_check(data):
    # Compare inside DPAPI under the current task principal. Return no secret.
    program = r"""
$ErrorActionPreference = "Stop"
$task=Get-ScheduledTask -TaskPath "\" -TaskName "WSL2.reposync.apprise.notification"
$user=$task.Principal.UserId
if ($user -notmatch "^S-1-") { $user=([Security.Principal.NTAccount]::new($user)).Translate([Security.Principal.SecurityIdentifier]).Value }
$me=[Security.Principal.WindowsIdentity]::GetCurrent().User
if ($task.State -ne "Ready" -or $user -ne $me.Value) {throw "task drift"}
$d=Join-Path $env:LOCALAPPDATA "RepoSync"
$file=Join-Path $d "apprise.xml"
foreach($path in $d,$file) {
 $acl=Get-Acl -LiteralPath $path
 $rules=$acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])
 if ($rules.Count -ne 1 -or $rules[0].IdentityReference -ne $me -or $acl.GetOwner([Security.Principal.SecurityIdentifier]) -ne $me -or (Get-Item $path -Force).LinkType) {throw "access drift"}
}
$c=Import-Clixml -LiteralPath $file
if ($c.UserName -cne "windows-reposync" -or $c.GetNetworkCredential().Password -cne [Console]::In.ReadLine()) {throw "sender mismatch"}
"match"
"""
    require(run(['/mnt/c/Program Files/PowerShell/7/pwsh.exe', '-NoProfile', '-NonInteractive',
                 '-Command', program], data+b'\n') == b'match')


def main(mode, expected, code, kind='alerts'):
    account = {'alerts':'kuma-alerts', 'reposync':'windows-reposync',
               'ntp51':'ntp-release-51', 'ntp50':'ntp-release-50'}[kind]
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    require(mode in ('check', 'stage'))

    def verify():
        require(hashlib.sha256(outer.read_bytes()).hexdigest() == expected)
        require(hashlib.sha256(b''.join(p.read_bytes() for p in [
            HERE, HERE.with_name('stage_fleet_credentials.py'), HERE.with_name('fleet_pair.py'), controller
        ])).hexdigest() == code)
        require('scope: '+kind+'-credential-only' in (server/'Caddy/manifests/serving-health-operation.yaml').read_text().splitlines())

    verify()
    stage['check_access']()
    ssh = stage['SSH']
    if kind in ('ntp51', 'ntp50'):
        alias = 'ntp1' if kind == 'ntp51' else 'ntp'
        ssh = ssh[:-1] + ['-i',str(Path.home()/'.ssh/ed25519'),'ama@'+alias+'.local.theama.co']
    boot = run(ssh+['cat /proc/sys/kernel/random/boot_id']).decode() if kind != 'reposync' else None

    def source():
        return run(['doppler','secrets','get',account.upper().replace('-', '_')+'_PASSWORD','--plain',*stage['CONFIG']])

    def confirmed():
        data = source()
        if kind == 'reposync':
            windows_check(data)
            return data
        require(run(ssh+[shlex.join(['sudo','-n','/usr/bin/python3','-IB','-c',probe,boot,kind])],data)==b'match')
        return data

    if kind in ('ntp51','ntp50'):
        require(len(source()) == 48)
    if mode == 'check':
        confirmed()
        print('matched')
        return

    def send(first, second):
        verify()
        handoff(account, source, confirmed, first, second)

    env = dict(PATH='/usr/bin:/bin', HOME=str(Path.home()), SSH_AUTH_SOCK=os.environ['SSH_AUTH_SOCK'])
    runpy.run_path(str(controller))['coordinate'](send, env=env)


if __name__ == '__main__':
    main(*sys.argv[1:])

"""Exercise offline admission through the existing Caddy coordinator."""
import os
from pathlib import Path
import runpy
import secrets
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from fleet_pair import handoff


class Pairing(unittest.TestCase):
    def test_mismatch(self):
        a, b = os.pipe()
        c, d = os.pipe()
        try:
            with self.assertRaises(PermissionError):
                handoff('kuma-alerts', lambda: b'x'*32, lambda: b'y'*32, b, d)
        finally:
            for fd in a, b, c, d:
                os.close(fd)

    def test_paired_imports(self):
        repo = Path(__file__).resolve().parents[3]/'homelab-server-configs'
        if not repo.is_dir():
            self.skipTest('requires the sibling Caddy and Nautobot checkout')
        coordinate = runpy.run_path(str(repo/'Nautobot/ansible/scripts/run-weekly-sender.py'))['coordinate']
        for kind, account in [('alerts', 'kuma-alerts'), ('reposync', 'windows-reposync')]:
            with tempfile.TemporaryDirectory() as tmp:
                evidence = Path(tmp)/'evidence'
                evidence.mkdir(mode=0o700)
                env = dict(PATH='/usr/bin:/bin', HOME=tmp, CADDY_WEEKLY_OFFLINE_CHECK='1',
                           CADDY_FLEET_OFFLINE_CHECK=kind, CADDY_WEEKLY_TEST_HANDOFF='1',
                           CADDY_PRODUCTION_PATH_EVIDENCE_ROOT=str(evidence))

                def send(first, second):
                    password = secrets.token_urlsafe(36).encode()
                    handoff(account, lambda: password, lambda: password, first, second)

                coordinate(send, mode='--production-path-test', env=env)
                raw = (evidence/'raw/weekly-pair.txt').read_text()
                for node in ('node-a', 'node-b'):
                    self.assertIn(kind+'-verify '+node+' passed', raw)

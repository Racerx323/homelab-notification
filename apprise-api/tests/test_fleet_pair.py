"""Exercise offline admission through the existing Caddy coordinator."""
import os
import json
from unittest.mock import patch
from pathlib import Path
import runpy
import secrets
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from fleet_pair import handoff
import stage_fleet_credentials as custody


class Pairing(unittest.TestCase):
    def test_ntp_first_issuance_only(self):
        store = {}
        writes = []

        def protected(args, data=b''):
            self.assertEqual(args[:2], ['doppler', 'secrets'])
            if args[2] == '--only-names':
                return json.dumps(list(store)).encode()
            name = args[3]
            if args[2] == 'set':
                self.assertNotIn(name, store)
                self.assertEqual(len(data), 48)
                writes.append(name)
                store[name] = data
                return b''
            self.assertEqual(args[2], 'get')
            return store[name]

        with patch.object(custody, 'check_access') as access, patch.object(custody, 'run', protected), \
                patch.object(custody.resource, 'setrlimit'), patch('builtins.print'):
            custody.issue_ntp()
            self.assertEqual(access.call_count, 2)
            self.assertEqual(writes, ['NTP_RELEASE_51_PASSWORD', 'NTP_RELEASE_50_PASSWORD'])
            self.assertEqual(len(set(store.values())), 2)
            with self.assertRaises(RuntimeError):
                custody.issue_ntp()
            del store[writes[0]]
            with self.assertRaises(RuntimeError):
                custody.issue_ntp()
            self.assertEqual(len(writes), 2)

    def test_inactive_sender_separation(self):
        admit = runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/pair_sender.py'))['admission']
        idle = ['action: none', 'status: inactive']
        for kind in ('ntp51', 'ntp50'):
            for mode in ('ready', 'deposit', 'check'):
                admit(mode, kind, idle)
            with self.assertRaises(RuntimeError):
                admit('stage', kind, idle)
            with self.assertRaises(RuntimeError):
                admit('deposit', kind, ['scope: alerts-credential-only'])
            admit('stage', kind, ['scope: '+kind+'-credential-only'])

    def test_mismatch(self):
        a, b = os.pipe()
        c, d = os.pipe()
        try:
            with self.assertRaises(PermissionError):
                handoff('kuma-alerts', lambda: b'x'*32, lambda: b'y'*32, b, d)
            with self.assertRaises(PermissionError):
                handoff('ntp-release-51', lambda: b'x'*47, lambda: b'x'*47, b, d)
        finally:
            for fd in a, b, c, d:
                os.close(fd)

    def test_paired_imports(self):
        repo = Path(__file__).resolve().parents[3]/'homelab-server-configs'
        if not repo.is_dir():
            self.skipTest('requires the sibling Caddy and Nautobot checkout')
        coordinate = runpy.run_path(str(repo/'Nautobot/ansible/scripts/run-weekly-sender.py'))['coordinate']
        for kind, account in [('alerts', 'kuma-alerts'), ('reposync', 'windows-reposync'),
                              ('ntp51', 'ntp-release-51'), ('ntp50', 'ntp-release-50')]:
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

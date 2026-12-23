import json
import base64
import os
import struct
from types import SimpleNamespace
from unittest.mock import patch
import tempfile
import unittest
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from delivery import credential_access, apprise_payload, encode, prepare, record_reply, send_once, verify


class CredentialAccess(unittest.TestCase):
    @patch("delivery.os.geteuid", return_value=996)
    @patch("delivery.os.getxattr")
    def test_root_projection(self, read_acl, _uid):
        st = SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o100440, st_nlink=1)
        def acl(user=996, group=0, extra=b""):
            return (bytes.fromhex("02000000 01000400ffffffff 02000400")
                    + struct.pack("<I", user) + extra + struct.pack("<HHI", 4, group, 0xffffffff)
                    + bytes.fromhex("10000400ffffffff 20000000ffffffff"))
        read_acl.return_value = acl()
        self.assertTrue(credential_access(7, st))
        read_acl.assert_called_with(7, "system.posix_acl_access")
        for raw in (acl(997), acl(group=4), acl(extra=struct.pack("<HHI", 2, 4, 998)), b""):
            read_acl.return_value = raw
            self.assertFalse(credential_access(7, st))
        read_acl.side_effect = OSError()
        self.assertFalse(credential_access(7, st))


class Proof(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.password = Path(tmp.name) / "monitoring-supervision"
        self.password.write_bytes(b"t"*32)
        self.password.chmod(0o400)
        env = patch.dict(os.environ, CREDENTIALS_DIRECTORY=tmp.name)
        env.start()
        self.addCleanup(env.stop)


    def test_binding(self):
        keys = {r: Ed25519PrivateKey.generate() for r in ("primary", "backup")}
        roster = {r: (r, k.public_key().public_bytes_raw()) for r, k in keys.items()}
        alert = dict(operation="example", incident="one", reason="worker-exit",
                     role="primary", severity="critical", phase="capture", action="attend",
                     event=1, detected=2, progress=1, deadline=60)
        req = prepare(alert, "primary", "apprise-api")
        payload = encode(dict(request=req, status="received"))
        sig = keys["primary"].sign(payload)
        solo = {"primary": roster["primary"]}
        self.assertEqual(verify(req, solo, "received", sig, staffing="solo")["actor"], "primary")
        with self.assertRaises(ValueError):
            verify(req, solo, "received", sig)
        with self.assertRaises(ValueError):
            verify(req, {"primary": roster["backup"]}, "received", sig, staffing="solo")
        with self.assertRaises(InvalidSignature):
            verify(req, roster, "ack", sig)
        with self.assertRaises(InvalidSignature):
            verify(req, roster, "received", keys["backup"].sign(payload))
        with self.assertRaises(InvalidSignature):
            verify(dict(req, message=dict(alert, incident="two")), roster, "received", sig)
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(PermissionError):
                send_once(root, req, {}, approved=None)
            path = Path(root) / req["challenge"]
            path.mkdir()
            (path / "attempt").write_bytes(encode(dict(request=req)))
            args = root, req["challenge"], roster, "received", sig
            self.assertEqual(record_reply(*args)["status"], "received")
            with self.assertRaises(FileExistsError):
                record_reply(*args)

    def test_incident_scope(self):

        target = dict(host="apprise.local.theama.co", role="primary", actor="operator",
                      port=443, route="apprise-api", key="apprise")
        alert = dict(operation="pilot", incident="one", reason="worker-exit", role="primary",
                     severity="critical", phase="capture", action="attend", event=10,
                     detected=11, progress=7, deadline=100)
        req = prepare(alert, "operator", "apprise-api")
        grant = dict(kind="incident-v1", operation="pilot", incident="one", start=5,
                     expires=30, events=["worker-exit"], targets={"primary": target})
        approved = encode(grant)
        with tempfile.TemporaryDirectory() as root, patch("delivery.time.time", return_value=12), \
                patch("delivery.HTTPSConnection") as https:
            for delta in (dict(event=4), dict(severity="info"), dict(reason="observer-loss"),
                          dict(action="other"), dict(body="unreviewed"), dict(progress=True),
                          dict(phase="unknown"), dict(incident="other")):
                with self.assertRaises(PermissionError):
                    send_once(root, dict(req, message=dict(alert, **delta)), target,
                              approved=approved, incident=True)
            with self.assertRaises(PermissionError):
                send_once(root, req, dict(target, key="other"), approved=approved, incident=True)
            with self.assertRaises(PermissionError):
                send_once(root, req, target, approved=approved)
            https.assert_not_called()
            https.return_value.getresponse.return_value.status = 200
            self.assertEqual(send_once(root, req, target, approved=approved, incident=True), "accepted")
            with self.assertRaises(FileExistsError):
                send_once(root, prepare(alert, "operator", "apprise-api"), target,
                          approved=approved, incident=True)
            https.return_value.request.assert_called_once()

    def test_transport_boundaries(self):
        import smtplib

        alert = dict(operation="example", incident="one", reason="observer-loss",
                     role="primary", severity="critical", phase="capture", action="attend",
                     event=1, detected=2, progress=1, deadline=60)
        target = dict(host="apprise.local.theama.co", role="primary", actor="operator",
                      port=443, route="apprise-api", key="apprise")
        with tempfile.TemporaryDirectory() as root, patch("delivery.HTTPSConnection") as https:
            req = prepare(alert, "operator", "apprise-api")
            approved = encode([req, target])
            with self.assertRaises(PermissionError):
                send_once(root, req, dict(target, key="other"), approved=approved)
            https.assert_not_called()
            conn = https.return_value
            conn.getresponse.return_value.status = 200
            self.assertEqual(send_once(root, req, target, approved=approved), "accepted")
            with self.assertRaises(FileExistsError):
                send_once(root, req, target, approved=approved)
            conn.request.assert_called_once()
            method, path, body, headers = conn.request.call_args.args
            self.assertEqual(base64.b64decode(headers["Authorization"].split()[1]),
                             b"monitoring-supervision:" + b"t"*32)
            self.assertTrue(https.call_args.kwargs["context"].check_hostname)
            self.assertNotIn(b"t"*32, body)
            for drift in (dict(host="other.invalid"), dict(port=8000), dict(key="other")):
                other = dict(target, **drift)
                with self.assertRaises(PermissionError):
                    send_once(root, req, other, approved=encode([req, other]))
            for code in (302, 401, 403, 503):
                conn.getresponse.return_value.status = code
                another = prepare(alert, "operator", "apprise-api")
                self.assertEqual(send_once(root, another, target, approved=encode([another, target])), "failed")
            conn.getresponse.side_effect = TimeoutError
            another = prepare(alert, "operator", "apprise-api")
            self.assertEqual(send_once(root, another, target, approved=encode([another, target])), "unknown")
            with self.assertRaises(FileExistsError):
                send_once(root, another, target, approved=encode([another, target]))
            self.password.rename(self.password.with_name("kuma-weekly"))
            another = prepare(alert, "operator", "apprise-api")
            self.assertEqual(send_once(root, another, target, approved=encode([another, target])), "failed")
            self.assertEqual(conn.request.call_count, 6)
            backup = dict(target, host="backup.invalid", actor="backup", role="backup")
            alternate = prepare(dict(alert, role="backup"), "backup", "apprise-api")
            conn.getresponse.side_effect = None
            conn.getresponse.return_value.status = 202
            self.assertEqual(send_once(root, alternate, backup, approved=encode([alternate, backup])), "accepted")
            self.assertNotIn("Authorization", conn.request.call_args.args[3])
            self.assertEqual((method, path), ("POST", "/notify/apprise"))
            self.assertEqual(json.loads(body)["type"], "failure")
            self.assertEqual(json.loads(json.loads(body)["body"]), req)
            info = prepare(dict(alert, severity="info"), "operator", "apprise-api")
            self.assertEqual(json.loads(apprise_payload(info))["type"], "info")
            self.assertFalse((Path(root) / req["challenge"] / "received").exists())

        with tempfile.TemporaryDirectory() as root, patch("delivery.smtplib.SMTP") as smtp:
            req = prepare(alert, "operator", "mailrise")
            target = dict(host="example.invalid", role="primary", actor="operator",
                          port=587, route="mailrise", sender="a@example.invalid",
                          recipient="b@example.invalid")
            client = smtp.return_value.__enter__.return_value
            client.starttls.side_effect = smtplib.SMTPNotSupportedError()
            self.assertEqual(send_once(root, req, target, approved=encode([req, target])), "failed")
            client.send_message.assert_not_called()

    def test_checkin(self):
        from checkin import reminder
        args = ("W-021", "2026-12-18T18:00-06:00", "Review progress")
        one = reminder("ntp", *args, now=0)
        self.assertEqual(one, reminder("ntp", *args, now=0))
        self.assertNotEqual(one["id"], reminder("other", *args, now=0)["id"])
        self.assertIn("18:00 CST", one["body"])
        self.assertEqual(one["type"], "info")
        self.assertEqual(one["when"], {"tz": "UTC", "at": "2026-12-19T00:00:00"})
        with self.assertRaises(ValueError):
            reminder("ntp", *args, now=2000000000)
        with self.assertRaises(ValueError):
            reminder("ntp", "W-021", "2026-12-18T18:00", "Review", now=0)

    def test_local_sleep_and_pending(self):
        from checkin import reminder
        from cleanup import pending

        def at(when, urgent=False):
            return reminder("Netdata", "W-051", when, "Review", now=0, urgent=urgent)

        old = at("2026-12-20T03:05-06:00", True)
        new = at("2026-12-20T09:05+00:00")
        self.assertNotEqual(old["id"], new["id"])
        self.assertEqual(new["when"]["at"], "2026-12-20T13:15:00")
        for hour in ("00:00", "06:59"):
            self.assertEqual(at(f"2026-12-20T{hour}-06:00"), new)
        for hour in ("07:00", "23:59"):
            self.assertIn(hour, at(f"2026-12-20T{hour}-06:00")["body"])
        self.assertEqual(at("2027-03-14T01:00-06:00")["when"]["at"], "2027-03-14T12:15:00")
        self.assertEqual(at("2027-11-07T01:15-05:00")["when"]["at"], "2027-11-07T13:15:00")
        saved = dict(old, owner="apprise", updated=1, enabled=True, runs=0, next=1797757500)
        receipt = dict(config="apprise", project="Netdata", action="W-051",
                       step="Review", created=saved, closed=False)
        self.assertEqual(pending([saved], receipt, 1), old["id"])
        for rows in ([], [saved, saved], [dict(saved, body="edited")], [dict(saved, runs=1)]):
            with self.assertRaises(ValueError):
                pending(rows, receipt, 1)

    def test_cleanup_requires_closed_owned_success(self):
        from checkin import reminder
        from cleanup import candidates

        req = reminder("ntp", "W-021", "2026-12-18T18:00-06:00", "Review", now=0)
        due = 1797638400
        saved = dict(req, updated=due-100, owner="apprise", enabled=True)
        receipt = dict(config="apprise", project="ntp", action="W-021",
                       step="Review", created=saved, closed=True)
        live = dict(saved, enabled=True, runs=1, next=None, last=dict(ok=True, due=due, at=due))
        self.assertEqual(candidates([live], [receipt], due+1)[0]["id"], req["id"])
        self.assertEqual(len(candidates([live], [receipt, receipt], due+1)), 1)
        for change in (dict(id="other"), dict(updated=due), dict(body="changed"),
                       dict(when={"cron": "other"}), dict(next=due+5), dict(enabled=False),
                       dict(last=dict(ok=False)), dict(runs=0), dict(owner="other")):
            self.assertFalse(candidates([dict(live, **change)], [receipt], due+1))
        self.assertFalse(candidates([live], [], due+1))
        self.assertFalse(candidates([live], [dict(receipt, closed=False)], due+1))

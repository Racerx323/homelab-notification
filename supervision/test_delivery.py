import json
import tempfile
import unittest
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from delivery import apprise_payload, encode, prepare, record_reply, send_once, verify


class Proof(unittest.TestCase):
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
        from unittest.mock import patch

        target = dict(host="example.invalid", role="primary", actor="operator",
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
            https.return_value.getresponse.return_value.status = 202
            self.assertEqual(send_once(root, req, target, approved=approved, incident=True), "accepted")
            with self.assertRaises(FileExistsError):
                send_once(root, prepare(alert, "operator", "apprise-api"), target,
                          approved=approved, incident=True)
            https.return_value.request.assert_called_once()

    def test_transport_boundaries(self):
        from unittest.mock import patch
        import smtplib

        alert = dict(operation="example", incident="one", reason="observer-loss",
                     role="primary", severity="critical", phase="capture", action="attend",
                     event=1, detected=2, progress=1, deadline=60)
        target = dict(host="example.invalid", role="primary", actor="operator",
                      port=443, route="apprise-api", key="apprise")
        with tempfile.TemporaryDirectory() as root, patch("delivery.HTTPSConnection") as https:
            req = prepare(alert, "operator", "apprise-api")
            approved = encode([req, target])
            with self.assertRaises(PermissionError):
                send_once(root, req, dict(target, key="other"), approved=approved)
            https.assert_not_called()
            conn = https.return_value
            conn.getresponse.return_value.status = 202
            self.assertEqual(send_once(root, req, target, approved=approved), "accepted")
            with self.assertRaises(FileExistsError):
                send_once(root, req, target, approved=approved)
            conn.request.assert_called_once()
            method, path, body, _ = conn.request.call_args.args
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

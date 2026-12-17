"""Check numeric guard readback and retirement without an operating host."""

import importlib.util
import json
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("checks", ROOT / "scripts/sidecar_checks.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
RULES = (ROOT / "templates/apprise-ingress.nft").read_text()
LISTING = RULES[RULES.index(checks.TABLE):]
CID = "a" * 64
IMAGE = "b" * 64


trial_spec = importlib.util.spec_from_file_location("trial", ROOT / "scripts/sidecar_trial.py")
trial = importlib.util.module_from_spec(trial_spec)
with patch.dict(sys.modules, sidecar_checks=checks):
    trial_spec.loader.exec_module(trial)


class Controller(unittest.TestCase):
    def test_early_probe_failure_closes_input_and_waits(self):
        # Exercise the controller protocol only. No host commands or simulated deployment.
        process = Mock()
        process.stdout = iter(["PROBE 0\n", "PROBE 1\n"])
        process.wait.return_value = 1
        admission = {trial.CLIENT: ["boot", ["one", "two", "three", "four"]],
                     trial.BACKEND: ["boot", "services", "listener", []],
                     "translation": ["existing"]}
        for host in trial.PROXIES:
            admission[host] = ["boot", [trial.TARGETS[host]]]
        review = {"destinations": ["10.1.3.83", "::1", "::2", "::3"], "inputs": []}
        with (tempfile.TemporaryDirectory() as tmp,
              patch.object(trial, "verified_source", return_value=""),
              patch.object(trial, "read_admission", return_value=admission),
              patch.object(trial, "observe", side_effect=[""] * 4 + [TimeoutError()]) as observe,
              patch.object(trial.subprocess, "Popen", return_value=process),
              self.assertRaises(TimeoutError)):
            trial.attended_trial(Path(tmp) / "receipt", review, ROOT, time.time(), lambda _: True)
        self.assertEqual(observe.call_count, 5)
        process.stdin.write.assert_not_called()
        process.stdin.close.assert_called_once()
        process.wait.assert_called_once()


class Handoffs(unittest.TestCase):
    def test_json_round_trip_and_drift(self):
        live = ("services", "listener", [(CID, "one"), (IMAGE, "two")])
        saved = json.loads(json.dumps(live))
        checks.verify_services(saved, live)
        for field in (0, 1):
            changed = json.loads(json.dumps(live))
            changed[field] = "changed"
            with self.assertRaises(ValueError):
                checks.verify_services(saved, changed)
            for peer in (0, 1):
                changed = json.loads(json.dumps(live))
                changed[2][peer][field] = "changed"
                with self.assertRaisesRegex(ValueError, "endpoints"):
                    checks.verify_services(saved, changed)
        with self.assertRaises(ValueError):
            checks.verify_services(saved, (*live[:2], live[2][::-1]))

    def test_retirement_and_forwarding(self):
        guard = LISTING.replace(
            "counter ", "counter packets 8443 bytes 8443 ")
        base = "tcp dport 8000 counter dnat to 192.0.2.1:8000"
        published = "tcp dport 8443 counter dnat to 192.0.2.2:8443"
        rules = base + "\n" + guard
        checks.verify_translation([base], rules + published, "192.0.2.2")
        checks.verify_retirement(RULES, rules, [base])
        for other in (rules + published, rules.replace("drop", "accept"),
                      rules.replace("8000", "8001"), rules + guard):
            with self.assertRaises(ValueError):
                checks.verify_retirement(RULES, other, [base])
        with self.assertRaises(ValueError):
            checks.verify_translation([base], rules + published, "192.0.2.3")

    def test_probe_counter_order(self):
        for i in range(6):
            checks.verify_delta(i, (1, 1), (1, 2) if i < 4 else (2, 1))
            for bad in ((1, 1), (2, 2), (0, 0), (2, 1) if i < 4 else (1, 2)):
                with self.assertRaises(ValueError):
                    checks.verify_delta(i, (1, 1), bad)


class PlannedRestart(unittest.TestCase):
    def setUp(self):
        self.app = "tcp dport 8000 counter dnat to 10.89.0.2:8000"
        self.mail = "tcp dport 8025 counter dnat to 10.89.0.3:8025"
        self.other = "ip daddr != 224.0.0.0/4 counter masquerade"
        self.before = [self.other, self.app, self.mail]
        self.changed = self.app.replace(".2:", ".7:")
        self.after = "\n".join((self.other, self.mail, self.changed))
        self.pub = "ip daddr 10.1.3.83 tcp dport 8443 counter dnat to 10.89.0.8:8443"
        self.guard = LISTING.replace("counter ", "counter packets 1 bytes 48 ")
        self.metadata = {}
        for name, cid, address in (("apprise-api", CID, "10.89.0.7"),
                                   ("mailrise", "c" * 64, "10.89.0.3")):
            self.metadata[name] = {
                ".Id": cid, ".Image": IMAGE, ".State.Running": "true",
                "json .NetworkSettings.Networks": json.dumps(
                    {"notify-network": {"IPAddress": address}}),
            }
        self.restart = dict(peers=[["d" * 64, "10.89.0.2"], ["c" * 64, "10.89.0.3"]],
                            images={name: IMAGE for name in self.metadata},
                            inspect=lambda name, field: self.metadata[name][field])

    def accept(self, rules):
        checks.verify_translation(self.before, rules + "\n" + self.pub,
                                  "10.89.0.8", restart=self.restart)

    def retire(self, rules):
        checks.verify_retirement(RULES, rules + "\n" + self.guard,
                                 self.before, restart=self.restart)

    def test_only_after_planned_recreation(self):
        self.accept(self.after)
        self.retire(self.after)
        with self.assertRaises(ValueError):
            checks.verify_translation(self.before, self.after + "\n" + self.pub, "10.89.0.8")
        with self.assertRaises(ValueError):
            checks.verify_retirement(RULES, self.after + "\n" + self.guard, self.before)
        with self.assertRaises(ValueError):
            self.retire(self.after + "\n" + self.pub)
        self.metadata["apprise-api"]["json .NetworkSettings.Networks"] = json.dumps(
            {"notify-network": {"IPAddress": "10.89.0.2"}})
        self.accept("\n".join(self.before))
        self.retire("\n".join(self.before))

    def test_reject_unrelated_or_unverified_changes(self):
        for verdict in (self.accept, self.retire):
            for rules in (self.after.replace(".7:", ".9:"), self.after.replace(".3:", ".4:"),
                          self.after + "\n" + self.mail, self.after.replace(self.other, ""),
                          "\n".join((self.mail, self.other, self.changed))):
                with self.assertRaises(ValueError):
                    verdict(rules)
            for name, field, value in (("apprise-api", ".Id", "d" * 64),
                                       ("mailrise", ".Id", "e" * 64),
                                       ("apprise-api", ".Image", "f" * 64),
                                       ("mailrise", ".State.Running", "false")):
                with patch.dict(self.metadata[name], {field: value}), self.assertRaises(ValueError):
                    verdict(self.after)


class IndependentClient(unittest.TestCase):
    def test_per_destination_source(self):
        local = {"eth0": [("fd00::2", 64, "global"), ("2001:db8::2", 64, "global"),
                          ("10.1.0.53", 22, "global")]}
        for prefix in ("fd00", "2001:db8"):
            dst, src = prefix + "::1", prefix + "::2"
            route = f"{dst} from :: dev eth0 proto ra src {src} metric 100"
            self.assertEqual(checks.independent_source(dst, route, local), src)
        for invalid in (route + " via fe80::1", route.replace(src, "fd00::2"),
                        route.replace(src, "2001:db8::3"), route.replace("eth0", "eth1"),
                        route.replace(dst, "2001:db8::4"), route + " src fd00::2"):
            with self.assertRaises(ValueError):
                checks.independent_source(dst, invalid, local)
        with self.assertRaises(ValueError):
            checks.independent_source("10.1.3.83", "10.1.3.83 dev eth0 src 10.1.0.53", local)


class Guard(unittest.TestCase):
    def test_direct_bridge_rule_is_required(self):
        rule = 'iifname "eth0" ip daddr 10.89.0.0/24 tcp dport 8443 drop'
        self.assertEqual(LISTING.count(rule), 1)
        listing = LISTING.replace("counter ", "counter packets 0 bytes 0 ")
        for replacement in ("", rule.replace("/24", "/16"), rule.replace("eth0", "podman1"),
                            rule.replace("8443", "8000"), rule.replace("drop", "accept")):
            with self.assertRaises(ValueError):
                checks.guard_counts(RULES, listing.replace(rule, replacement))


    @patch.object(checks.subprocess, "check_output")
    def test_rendering_and_drift(self, nft):
        listing = LISTING.replace(
            "counter accept", "counter packets 8443 bytes 41234 accept"
        ).replace("counter drop", "counter packets 5 bytes 72 drop")
        for kind in ("local", "2"):
            block = listing.replace("type local", "type " + kind)
            nft.return_value = block
            self.assertEqual(checks.read_guard(RULES), (8443, 5))
            with self.assertRaises(ValueError):
                checks.guard_counts(RULES, block + " accept")
        for token, change in (("local", "1"), ("-310", "-300"), ("8443", "443"),
                              ("drop", "accept"), ("10.1.0.54", "10.1.0.55"),
                              ("counter packets 5 bytes 72", "counter"), ("eth0", "eth1")):
            with self.assertRaises(ValueError):
                checks.guard_counts(RULES, listing.replace(token, change))


class Retirement(unittest.TestCase):
    @patch.object(checks.subprocess, "check_output")
    def test_identity(self, inspect):
        with patch.object(checks, "CID_FILE") as path:
            path.read_text.return_value = CID
            inspect.return_value = f"{CID} sha256:{IMAGE} true"
            self.assertEqual(checks.capture_cid(IMAGE), CID)
            with self.assertRaises(RuntimeError):
                checks.capture_cid("c" * 64)

    @patch.object(checks.time, "sleep")
    @patch.object(checks.subprocess, "run")
    def test_removing_then_absent(self, run, sleep):
        run.side_effect = [SimpleNamespace(returncode=n) for n in (0, 0, 0, 1, 1, 1)]
        checks.wait_removed(CID, checks.time.monotonic() + 10)
        self.assertEqual([c.args[0][-1] for c in run.call_args_list], [CID, checks.NAME] * 3)
        self.assertEqual(sleep.call_count, 2)

    @patch.object(checks.time, "monotonic", side_effect=[0, 0, 0, 30])
    @patch.object(checks.subprocess, "run", return_value=SimpleNamespace(returncode=0))
    def test_stuck_removing(self, run, clock):
        with self.assertRaises(TimeoutError):
            checks.wait_removed(CID, 600)
        self.assertEqual(run.call_count, 2)

    @patch.object(checks.subprocess, "run")
    def test_hold_on_uncertainty(self, run):
        for codes in ((125,), (1, 0)):
            run.side_effect = [SimpleNamespace(returncode=n) for n in codes]
            with self.assertRaises(RuntimeError):
                checks.wait_removed(CID, checks.time.monotonic() + 10)
        with self.assertRaises(TimeoutError):
            checks.wait_removed(CID, 0)
        with self.assertRaises(ValueError):
            checks.wait_removed("", 0)


if __name__ == "__main__":
    unittest.main()

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fleet_senders import REGISTRY, register, review  # noqa: E402


class FleetSenders(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(REGISTRY.read_text())

    def test_review_is_sender_specific(self):
        senders = register(self.rows)
        for row in senders.values():
            if row["stage"] == "retired":
                with self.assertRaises(ValueError):
                    review(senders, row["account"])
        if any(senders[name]["stage"] == "retired"
                   for name in ("nautobot-weekly", "monitoring-supervision")):
            return
        weekly = review(senders, "nautobot-weekly")
        self.assertIn("10.1.2.170", weekly)
        self.assertNotIn("10.1.3.75", weekly)
        monitoring = review(senders, "monitoring-supervision")
        self.assertIn("10.1.3.75", monitoring)
        self.assertNotIn("nautobot-weekly", monitoring)

    def test_reject_ambiguous_or_expanded_scope(self):
        first = dict(account="sample", owner="Example", host="sample",
                     sources=["fd36:5aa8:6971:1::170"], stage="proposed",
                     reference="example")
        second = first | {"account": "second", "sources": ["10.1.2.171"]}
        for change in ({"sources": ["10.1.2.0/24"]},
                       {"sources": ["fd36:5aa8:6971:1:0:0:0:170"]},
                       {"account": first["account"]}, {"password": None}):
            with self.subTest(fields=list(change)), self.assertRaises(ValueError):
                register([first, second | change])

    def test_recurring_is_distinct_and_bound_to_pi4(self):
        rows = register(self.rows)
        recurring = rows["nautobot-recurring"]
        others = [row for row in self.rows if row is not recurring]
        for change in (dict(host="other"), dict(sources=recurring["sources"][:1]),
                       dict(owner="Monitoring"), dict(account="unapproved")):
            with self.assertRaises(ValueError):
                register(others + [recurring | change])

    def test_monitoring_accounts_only(self):
        accounts = register(self.rows)
        kuma = accounts["kuma-weekly"]
        alerts = accounts["kuma-alerts"]
        self.assertEqual(alerts["sources"], kuma["sources"])
        self.assertEqual(alerts["reference"], "W-036")
        others = [r for r in self.rows if r is not kuma]
        for delta in (dict(account="third"), dict(host="elsewhere"), dict(owner="other"),
                      dict(sources=kuma["sources"][:1]), dict(sources=kuma["sources"]*2),
                      dict(sources=accounts["nautobot-weekly"]["sources"])):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                register(others + [kuma | delta])
        for name in ("monitoring-supervision", "kuma-weekly"):
            revised = register([r | {"stage": "retired"} if r["account"] == name else r for r in self.rows])
            with self.assertRaises(ValueError):
                review(revised, name)
            self.assertEqual(review(revised, "nautobot-weekly"), review(accounts, "nautobot-weekly"))

    def test_retired_and_unknown_are_excluded(self):
        senders = register([self.rows[0] | {"stage": "retired"}])
        for name in (self.rows[0]["account"], "unknown"):
            with self.assertRaises(ValueError):
                review(senders, name)

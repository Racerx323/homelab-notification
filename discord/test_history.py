"""Offline checks. Any unplanned credential or network access fails."""
import json
import subprocess
import unittest
from unittest.mock import patch

import history as h

BOT, GUILD, CHANNEL, ROLE = (str(10**17 + i) for i in range(4))
TOKEN = "x" * 44
READ = h.VIEW | h.HISTORY
SEND = 1 << 11
PATH = "/channels/" + CHANNEL + "/messages?limit=1"
CUTOFF = (1797610620000 - h.EPOCH) << 22


class Reader(unittest.TestCase):
    def setUp(self):
        self.run_cli = self.enterContext(patch.object(h.subprocess, "run"))
        self.run_cli.return_value.stdout = "\n".join((TOKEN, GUILD, CHANNEL)).encode()
        self.connect = self.enterContext(patch.object(h, "HTTPSConnection"))
        self.reply = self.connect.return_value.getresponse.return_value
        self.reply.status = 200
        self.target = dict(id=CHANNEL, type=0, name=h.CHANNEL, permission_overwrites=[])
        self.other = dict(id=ROLE, type=0, permission_overwrites=[
            dict(type=0, id=ROLE, deny=str(h.VIEW), allow="0")])
        self.roles = [dict(id=GUILD, permissions=str(READ)), dict(id=ROLE, permissions="0")]
        self.row = dict(id=str(CUTOFF-1), channel_id=CHANNEL, content="Kuma " + TOKEN,
                        embeds=[dict(fields=[dict(name="DOWN", value="private")])])
        self.routes = {
            "/users/@me": dict(id=BOT, bot=True),
            "/users/@me/guilds": [dict(id=GUILD)],
            "/guilds/" + GUILD + "/members/" + BOT: dict(roles=[ROLE]),
            "/guilds/" + GUILD + "/roles": self.roles,
            "/guilds/" + GUILD + "/channels": [self.other, self.target],
            PATH: [self.row], PATH + "&before=" + str(CUTOFF): [self.row]}
        self.calls = []
        self.connect.return_value.request.side_effect = self.request

    def request(self, method, path, headers):
        self.calls.append((method, path))
        self.assertEqual(headers["Authorization"], "Bot " + TOKEN)
        self.reply.read.return_value = json.dumps(self.routes[path.removeprefix("/api/v10")]).encode()

    def query(self, **kw):
        result = h.respond(dict(method="tools/call", params=dict(name=h.TOOL, arguments={"limit": 1, **kw})))
        self.assertFalse(any(x in str(result) for x in (TOKEN, GUILD, CHANNEL, "private")))
        return result

    def test_cutoff_and_redaction(self):
        result = self.query(before="2026-12-18T16:17:00Z")
        self.assertFalse(result["isError"], result)
        item = json.loads(result["content"][0]["text"])["newest_first"][0]
        self.assertEqual(item, dict(utc="2026-12-18T16:16:59.999Z", topics=["Kuma"],
                                    markers=["DOWN"], text_available=True))
        self.assertEqual(self.calls[-1], ("GET", "/api/v10" + PATH + "&before=" + str(CUTOFF)))
        self.assertTrue(all(m == "GET" for m, _ in self.calls))
        self.assertTrue(all(c.args[:2] == ("discord.com", 443) for c in self.connect.call_args_list))
        self.assertNotIn(TOKEN, str(self.run_cli.call_args))
        self.row["id"] = str(CUTOFF)
        self.assertTrue(self.query(before="2026-12-18T16:17:00Z")["isError"])

    def test_notification_checkin(self):
        self.row["content"] = "Check-in | Notification W-034 | private"
        self.assertEqual(h.summarize(self.row, CHANNEL)["topics"],
                         ["check-in", "Notification W-034"])
        self.row["content"] = "Notification W-034"
        self.assertEqual(h.summarize(self.row, CHANNEL)["topics"], [])

    def test_schedule_topics(self):
        self.row["content"] = "Component: WSL GitHub Repo Sync"
        self.assertEqual(h.summarize(self.row, CHANNEL)["topics"], ["WSL GitHub Repo Sync"])
        self.row["content"] = "Needrestart on j2-svpi4mf"
        self.assertEqual(h.summarize(self.row, CHANNEL)["topics"], ["Needrestart", "j2-svpi4mf"])

    def test_interface(self):
        self.assertEqual([t["name"] for t in h.respond(dict(method="tools/list"))["tools"]], [h.TOOL])
        with self.assertRaises(KeyError):
            h.respond(dict(method="tools/call", params=dict(name="send_message")))
        for arg in (dict(channel_id=ROLE), dict(limit=True), dict(limit=101), dict(before="../")):
            self.assertTrue(self.query(**arg)["isError"])
        self.run_cli.assert_not_called()

    def test_scope_drift(self):
        for record, key, value in [(self.target, "name", "different"), (self.target, "type", 11),
                                   (self.roles[1], "permissions", "8"), (self.other, "permission_overwrites", []),
                                   (self.roles[0], "permissions", str(h.VIEW)),
                                   (self.roles[0], "permissions", str(READ | SEND))]:
            with patch.dict(record, {key: value}):
                self.assertTrue(self.query()["isError"])
        self.routes["/users/@me/guilds"].append(dict(id=ROLE))
        self.assertTrue(self.query()["isError"])
        self.assertFalse(any("/messages" in path for _, path in self.calls))

    def test_overwrites(self):
        self.roles[0]["permissions"] = str(READ | SEND)
        self.target["permission_overwrites"] = [dict(type=1, id=BOT, deny=str(SEND), allow="0")]
        self.assertFalse(self.query()["isError"])

    def test_narrow_exceptions(self):
        hub = dict(id=str(int(ROLE)+1), type=20, name="server-hub", guild_id=GUILD,
                   flags=0, parent_id=None, position=0, permission_overwrites=[])
        channels = self.routes["/guilds/" + GUILD + "/channels"]
        channels.append(hub)
        self.roles[0]["permissions"] = str(READ | h.INHERITED_CREATION)
        self.assertFalse(self.query()["isError"])
        self.calls.clear()
        for key, value in (("type", 0), ("name", "other"), ("last_message_id", ROLE),
                           ("id", CHANNEL), ("guild_id", ROLE)):
            with patch.dict(hub, {key: value}):
                self.assertTrue(self.query()["isError"])
        for bit in (43, 44):
            with patch.dict(self.roles[1], permissions=str(1 << bit)):
                self.assertTrue(self.query()["isError"])
        channels.append(hub)
        self.assertTrue(self.query()["isError"])
        self.assertFalse(any("/messages" in path for _, path in self.calls))

    def test_recovery(self):
        self.run_cli.side_effect = subprocess.TimeoutExpired(TOKEN, 12)
        self.assertTrue(self.query()["isError"])
        self.connect.assert_not_called()
        self.run_cli.side_effect = None
        for status in (302, 401, 403, 429):
            self.reply.status = status
            self.assertTrue(self.query()["isError"])
        self.assertEqual(len(self.calls), 4)
        self.reply.status = 200
        self.assertFalse(self.query()["isError"])
        self.assertEqual(self.run_cli.call_count, 6)

    def test_unreadable(self):
        self.row.update(content="", embeds=[])
        self.assertIn("Intent", str(self.query()))
        self.row.update(channel_id=ROLE, content="Kuma")
        self.assertTrue(self.query()["isError"])
        self.routes[PATH] = []
        self.assertFalse(self.query()["isError"])

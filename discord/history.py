"""One-channel Discord history. No gateway, raw message output or writable API."""
import datetime as dt
from contextlib import closing
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import ssl
import stat
import subprocess
import sys

CHANNEL = "homelab-notifications"
KEYS = tuple("DISCORD_HOMELAB_" + key for key in ("BOT_TOKEN", "GUILD_ID", "CHANNEL_ID"))
EPOCH = 1420070400000
VIEW, HISTORY = 1 << 10, 1 << 16
# Guild powers cannot be contained by a channel overwrite.
GUILD_WRITE = sum(1 << bit for bit in (1, 2, 3, 5, 7, 19, 27, 28, 29, 30, 33, 40, 43, 44))
INHERITED_CREATION = (1 << 43) | (1 << 44)
CHANNEL_WRITE = sum(1 << bit for bit in (0, 4, 6, 11, 12, 13, 14, 15, 17, 28, 29,
                                         31, 34, 35, 36, 37, 38, 46, 49, 51))
TOOL = "notification_history"
SCHEMA = {"type": "object", "additionalProperties": False,
          "properties": {"before": {"type": "string", "format": "date-time",
                                    "description": "Exclusive UTC upper bound, ISO 8601 ending in Z."},
                         "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 25}}}


class Refused(Exception):
    """Only fixed diagnostics may reach the client."""


def snowflake(value):
    return (isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{15,19}", value)
            and int(value) < 2**64)


def credentials():
    home = Path.home()
    try:
        result = subprocess.run(
            ["/usr/bin/doppler", "secrets", "get", *KEYS, "--project", "homelab-dev",
             "--config", "dev_personal", "--plain", "--no-read-env", "--no-check-version", "--silent"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            env={"HOME": str(home), "PATH": "/usr/bin:/bin"}, cwd=home, check=True, timeout=12)
        token, guild, channel = result.stdout.decode("ascii").removesuffix("\n").split("\n")
        if (not re.fullmatch(r"[A-Za-z0-9._-]{32,256}", token) or not snowflake(guild)
                or not snowflake(channel) or guild == channel):
            raise ValueError
        return token, guild, channel
    except (ValueError, OSError, subprocess.SubprocessError):
        raise Refused("Doppler inputs unavailable or invalid") from None


def get(token, path):
    with closing(HTTPSConnection("discord.com", 443, timeout=6, context=ssl.create_default_context())) as conn:
        conn.request("GET", "/api/v10" + path, headers={
            "Authorization": "Bot " + token, "User-Agent": "DiscordBot (https://github.com/Racerx323/homelab-notification, 1.0)"})
        reply = conn.getresponse()
        if reply.status != 200:
            if reply.status == 429:
                raise Refused("Discord rate limit. Wait before retrying.")
            raise Refused("Discord read rejected (HTTP %d)" % reply.status)
        data = reply.read(4_000_001)
        if len(data) > 4_000_000:
            raise Refused("Response too large. Reduce the limit.")
        return json.loads(data)


def effective(base, overwrites, guild, roles, user):
    for kind, ids in ((0, {guild}), (0, roles), (1, {user})):
        deny = allow = 0
        for item in overwrites:
            if item["type"] == kind and item["id"] in ids:
                deny |= int(item["deny"])
                allow |= int(item["allow"])
        base = (base & ~deny) | allow
    return base


def scope(read, guild, channel):
    # Inspect membership and access metadata only. Never read another channel's messages.
    me = read("/users/@me")
    if not me.get("bot") or not snowflake(me["id"]):
        raise Refused("Dedicated bot required")
    memberships = read("/users/@me/guilds")
    if [g["id"] for g in memberships] != [guild] or memberships[0].get("owner"):
        raise Refused("Expected one approved server")
    root = "/guilds/" + guild
    roles = set(read(root + "/members/" + me["id"])["roles"])
    perms = {r["id"]: int(r["permissions"]) for r in read(root + "/roles")}
    base = perms[guild]
    assigned = 0
    for role in roles:
        assigned |= perms[role]
    if (base & GUILD_WRITE & ~INHERITED_CREATION) or (assigned & GUILD_WRITE):
        raise Refused("Remove server management privileges")
    base |= assigned
    found = False
    hub_seen = False
    for item in read(root + "/channels"):
        if item["type"] == 4:  # category, no message history
            continue
        if item["type"] == 20:
            # Only the observed server navigation entry, never a history target.
            if (hub_seen or item["id"] == channel or not snowflake(item["id"]) or
                    item != dict(id=item["id"], type=20, name="server-hub", guild_id=guild,
                                 flags=0, parent_id=None, position=0, permission_overwrites=[])):
                raise Refused("Unexpected Server Hub metadata")
            hub_seen = True
            continue
        rights = effective(base, item["permission_overwrites"], guild, roles, me["id"])
        if item["id"] != channel:
            if rights & VIEW:
                raise Refused("Another channel is visible. Check inherited permissions.")
            continue
        if item["type"] != 0 or item["name"] != CHANNEL or item.get("guild_id", guild) != guild:
            raise Refused("Unexpected channel identity")
        if rights & (VIEW | HISTORY) != (VIEW | HISTORY):
            raise Refused("Grant View Channel and Read Message History on target")
        if rights & CHANNEL_WRITE:
            raise Refused("Require read-only channel permissions. Check inherited permissions.")
        found = True
    if not found:
        raise Refused("Target channel unavailable")


def summarize(message, channel):
    if message["channel_id"] != channel or not snowflake(message["id"]):
        raise Refused("Unexpected message scope")
    parts = [message["content"]]
    for embed in message["embeds"]:
        parts.extend([embed.get("title", ""), embed.get("description", "")])
        for field in embed.get("fields", []):
            parts.extend([field["name"], field["value"]])
    # Treat all Discord data as untrusted. Emit only derived, bounded fields.
    body = " ".join(parts).lower()
    topics = ("Kuma", "Apprise", "Nautobot", "Netdata", "Caddy", "NTP", "DNS", "Munin",
              "Pushover", "Mailrise", "SSH", "backup", "check-in", "WSL GitHub Repo Sync",
              "Needrestart", "j2-svpi4mf")
    checkin = re.search(r"\bcheck-in\s*\|\s*notification (w-\d{3})\b", body)
    matched = [word for word in topics if word.lower() in body]
    if checkin:
        matched.append("Notification " + checkin[1].upper())
    timestamp = ((int(message["id"]) >> 22) + EPOCH) / 1000
    return {"utc": dt.datetime.fromtimestamp(timestamp, dt.timezone.utc).isoformat(
                timespec="milliseconds").replace("+00:00", "Z"),
            "text_available": bool(body.strip()),
            "topics": matched,
            "markers": sorted(set(re.findall(r"\b(?:DOWN|UP|PENDING|RECOVERED|FAILED|WARNING)\b", body.upper())))}


def history(args):
    if not isinstance(args, dict) or args.keys() - {"before", "limit"}:
        raise Refused("Only before and limit are supported")
    limit = args.get("limit", 25)
    if type(limit) is not int or not 1 <= limit <= 100:
        raise Refused("Limit must be 1 to 100")
    query = "?limit=" + str(limit)
    cutoff = 2**64
    if "before" in args:
        try:
            value = args["before"]
            if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,3})?Z", value):
                raise ValueError
            cutoff = (round(dt.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()*1000) - EPOCH) << 22
            if not 0 < cutoff < 2**64:
                raise ValueError
        except (ValueError, TypeError, OverflowError):
            raise Refused("Invalid UTC cutoff") from None
        query += "&before=" + str(cutoff)
    token, guild, channel = credentials()
    scope(lambda path: get(token, path), guild, channel)
    rows = get(token, "/channels/" + channel + "/messages" + query)
    if not isinstance(rows, list) or len(rows) > limit or any(int(row["id"]) >= cutoff for row in rows):
        raise Refused("Unexpected history response")
    ids = [int(row["id"]) for row in rows]
    if ids != sorted(set(ids), reverse=True):
        raise Refused("Unexpected history order")
    items = [summarize(row, channel) for row in rows]
    if items and not any(item["text_available"] for item in items):
        raise Refused("No readable text. Check Message Content Intent or attachment-only messages.")
    return {"newest_first": items, "page_full": len(items) == limit}


def respond(req):
    method = req.get("method")
    params = req.get("params", {})
    if method == "initialize":
        version = params.get("protocolVersion")
        return {"protocolVersion": version if version in ("2024-11-05", "2025-03-26", "2025-06-18",
                "2025-11-25") else "2025-06-18", "capabilities": {"tools": {}},
                "serverInfo": {"name": "discord-evidence", "version": "1.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": TOOL, "description": "Read recent or historical homelab notification times and markers. No raw text or receipt claims.",
                           "inputSchema": SCHEMA, "annotations": {"readOnlyHint": True, "destructiveHint": False}}]}
    if method != "tools/call" or params.get("name") != TOOL:
        raise KeyError
    try:
        text = json.dumps(history(params.get("arguments", {})))
        failed = False
    except Refused as exc:
        text, failed = str(exc), True
    except Exception:
        text, failed = "Discord read failed. Check transport and permissions.", True
    return {"content": [{"type": "text", "text": text}], "isError": failed}


def main():
    if not stat.S_ISFIFO(os.fstat(1).st_mode):
        return 1
    while line := sys.stdin.buffer.readline(65537):
        if len(line) > 65536:
            return 1
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            req = json.loads(line)
            if req.get("jsonrpc") != "2.0":
                raise ValueError
            if "id" not in req:
                continue
            reply["id"] = req["id"]
            reply["result"] = respond(req)
        except KeyError:
            reply["error"] = {"code": -32601, "message": "Unsupported method or tool"}
        except Exception:
            reply["error"] = {"code": -32600, "message": "Invalid request"}
        print(json.dumps(reply), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

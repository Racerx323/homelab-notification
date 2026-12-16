"""Offline preview only. Read private JSON from stdin. Never contact Apprise."""
import json
import sys
import time
from datetime import datetime

from checkin import reminder


def candidates(rows, receipts, now):
    if not isinstance(rows, list) or not isinstance(receipts, list):
        raise ValueError("expected reminder and receipt lists")
    by_id = {row["id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise ValueError("duplicate reminder ID")
    found = {}
    for receipt in receipts:
        if receipt.get("config") != "apprise" or receipt.get("closed") is not True:
            continue
        saved = receipt["created"]
        live = by_id.get(saved["id"])
        if not live or live.get("updated") != saved["updated"] or not saved["updated"]:
            continue
        if "owner" not in saved or "owner" not in live or saved["owner"] != live["owner"]:
            continue
        # Compare all definition fields, except execution history.
        runtime = {"runs", "next", "last"}
        if ({k: v for k, v in saved.items() if k not in runtime}
                != {k: v for k, v in live.items() if k not in runtime}):
            continue
        try:
            scheduled = saved["when"]
            if scheduled["tz"] != "UTC" or set(scheduled) != {"at", "tz"}:
                continue
            stamp = datetime.fromisoformat(scheduled["at"] + "+00:00")
            due = int(stamp.timestamp())
            expected = reminder(receipt["project"], receipt["action"], stamp.isoformat(),
                                receipt["step"], now=0)
        except (KeyError, TypeError, ValueError):
            continue
        if any(saved.get(k) != v or live.get(k) != v for k, v in expected.items()):
            continue
        if any(live.get(k) for k in ("urls", "attach", "skip", "tag", "template")):
            continue
        if not (due < now and live.get("enabled") is True and live.get("runs") == 1
                and "next" in live and live["next"] is None):
            continue
        last = live.get("last") or {}
        if (last.get("ok") is True and last.get("due") == due
                and due <= last.get("at", 0) <= now):
            found[expected["id"]] = dict(id=expected["id"], name=expected["name"], due=due)
    return list(found.values())


if __name__ == "__main__":
    data = json.load(sys.stdin)
    if data["config"] != "apprise":
        raise SystemExit("wrong configuration")
    rows = data["reminders"]
    eligible = candidates(rows, data["receipts"], int(time.time()))
    used = data["limits"]["reminders_used"]
    limit = data["limits"]["reminders"]
    if type(used) is not int or type(limit) is not int or used < 0 or limit <= 0:
        raise SystemExit("verify current limits")
    print(json.dumps(dict(used=used, limit=limit, available=max(limit-used, 0),
                          listed=len(rows), eligible=eligible), indent=2))

"""Prepare one Apprise check-in locally. No network access."""
import argparse
import json
import re
import time
import uuid
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def reminder(project, action, when, step, *, now=None):
    if not all(re.fullmatch(r"[A-Za-z0-9_.-]{1,32}", v) for v in (project, action)):
        raise ValueError("use short project and action IDs")
    if not step.strip() or len(step) > 240 or not step.isprintable():
        raise ValueError("provide a short, single-line check")
    due = datetime.fromisoformat(when)
    if due.tzinfo is None or due.second or due.microsecond:
        raise ValueError("use a whole minute with an explicit UTC offset")
    epoch = int(due.timestamp())
    if epoch <= (time.time() if now is None else now):
        raise ValueError("check-in must be in the future")
    local = due.astimezone(ZoneInfo("America/Chicago"))
    label = f"{project} {action}"
    identity = uuid.uuid5(uuid.NAMESPACE_URL, f"apprise/check-in/{project}/{action}/{epoch}")
    return dict(id=identity.hex, name=f"Codex check-in | {label} | {epoch}", title=f"Check-in | {label}",
                type="info", when=dict(tz="UTC", at=due.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")),
                body=f"{label} | {local:%Y-%m-%d %H:%M %Z} | {step}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("project", "action", "when", "step"):
        parser.add_argument(field)
    print(json.dumps(reminder(**vars(parser.parse_args())), indent=2))

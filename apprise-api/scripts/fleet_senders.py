"""Check fleet registrations and print a non-deployable sender review."""

import argparse
import ipaddress
import json
import re
from pathlib import Path

REGISTRY = Path(__file__).resolve().parents[1] / "configs/fleet-senders.json"
FIELDS = {"account", "owner", "host", "sources", "stage", "reference"}


def register(rows):
    """Keep each source bound to one sender until shared-host rules are reviewed."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected sender registrations")
    accounts = {}
    assigned = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError("unexpected registration fields")
        for key in FIELDS - {"sources"}:
            if not isinstance(row[key], str) or not re.fullmatch(
                r"[a-zA-Z0-9][a-zA-Z0-9.-]{0,62}", row[key]
            ):
                raise ValueError(f"invalid {key}")
        name = row["account"]
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or name in accounts:
            raise ValueError("invalid or duplicate account")
        if row["stage"] not in ("proposed", "staged", "accepted", "retired"):
            raise ValueError("unknown sender stage")
        if not isinstance(row["sources"], list) or not row["sources"]:
            raise ValueError("expected individual source addresses")
        for source in row["sources"]:
            if not isinstance(source, str) or "%" in source:
                raise ValueError("expected an unscoped IP literal")
            ip = ipaddress.ip_address(source)
            if (ip.is_unspecified or ip.is_loopback or ip.is_multicast
                    or ip.is_link_local or getattr(ip, "ipv4_mapped", None)):
                raise ValueError("invalid fleet source")
            if row["stage"] != "retired":
                if ip in assigned:
                    raise ValueError("overlapping sender addresses require review")
                assigned.add(ip)
        accounts[name] = row
    return accounts


def review(accounts, name):
    entry = accounts.get(name)
    if not entry or entry["stage"] == "retired":
        raise ValueError("unknown or retired sender")
    return "\n".join([
        f"Review only | {entry['reference']} | {entry['stage']}",
        f"{entry['owner']} on {entry['host']} | Basic account {name}",
        "POST https://apprise.local.theama.co/notify/apprise",
        "Check only this account from " + " ".join(entry["sources"]),
        "Reject missing or wrong credentials, other accounts and other sources.",
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("account", nargs="?")
    args = parser.parse_args()
    try:
        senders = register(json.loads(REGISTRY.read_text()))
        print(review(senders, args.account) if args.account else
              f"{len(senders)} registrations checked offline")
    except ValueError as error:
        parser.error(str(error))

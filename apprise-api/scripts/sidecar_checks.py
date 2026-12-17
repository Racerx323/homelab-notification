"""Read-only checks for the attended Apprise sidecar trial."""

from collections import Counter
import ipaddress
import json
import re
import subprocess
import time
from pathlib import Path

NAME = "apprise-sidecar"
CID_FILE = Path("/run/apprise-sidecar/container.id")
TABLE = "table inet apprise_backend {"
COUNTER = re.compile(r"\bcounter packets ([0-9]+) bytes [0-9]+\b")


def independent_source(destination, route, local):
    """Check one captured ip route get result against current interface addresses."""
    fields = route.split()
    if (fields[:1] != [destination] or "via" in fields or
            fields.count("dev") != 1 or fields.count("src") != 1):
        raise ValueError("expected one direct route to the trial destination")
    device = fields[fields.index("dev") + 1:][:1]
    source = fields[fields.index("src") + 1:][:1]
    if device != ["eth0"] or not source or source[0] in ("10.1.0.53", "10.1.0.54"):
        raise ValueError("unexpected interface or independent client source")
    target = ipaddress.ip_address(destination)
    for address, prefix, scope in local.get("eth0", []):
        if address == source[0] and scope == "global":
            network = ipaddress.ip_network((address, prefix), strict=False)
            if target in network and destination != address:
                return address
    raise ValueError("source is not locally assigned in the destination prefix")


def guard_counts(reviewed, listing):
    """Compare the entire numeric nft listing to the verified guard source."""
    _, found, body = reviewed.partition(TABLE)
    if not found:
        raise ValueError("missing reviewed table")
    expected = (TABLE + body).split()
    # RTN_LOCAL is 2. Normalize only the FIB expression, never arbitrary numbers.
    observed = re.sub(r"\bfib daddr type 2\b", "fib daddr type local", listing)
    counts = COUNTER.findall(observed)
    if len(counts) != 2 or COUNTER.sub("counter", observed).split() != expected:
        raise ValueError("guard differs from the reviewed table")
    return tuple(map(int, counts))


def read_guard(reviewed):
    listing = subprocess.check_output(
        ["nft", "-nn", "list", "table", "inet", "apprise_backend"],
        text=True, timeout=5,
    )
    return guard_counts(reviewed, listing)


def capture_cid(image_id):
    """Capture before guard inspection. The runtime file can disappear on stop."""
    cid = CID_FILE.read_text().strip()
    if not re.fullmatch("[0-9a-f]{64}", cid) or not re.fullmatch("[0-9a-f]{64}", image_id):
        raise ValueError("full container and image IDs required")
    fields = subprocess.check_output(
        ["podman", "inspect", "--type", "container", "--format",
         "{{.Id}} {{.Image}} {{.State.Running}}", NAME],
        text=True, timeout=5,
    ).split()
    if (len(fields) != 3 or fields[0] != cid or
            fields[1].removeprefix("sha256:") != image_id or fields[2] != "true"):
        raise RuntimeError("unexpected trial identity or state")
    return cid


def wait_removed(cid, deadline):
    """Observe automatic removal only. The caller supplies a monotonic deadline."""
    if not re.fullmatch("[0-9a-f]{64}", cid):
        raise ValueError("missing or invalid retained container ID")
    deadline = min(time.monotonic() + 30, deadline)
    while True:
        present = []
        for ref in (cid, NAME):
            left = deadline - time.monotonic()
            if left <= 0:
                raise TimeoutError("container absence unconfirmed; retain guard")
            status = subprocess.run(
                ["podman", "container", "exists", ref], timeout=min(left, 5)
            ).returncode
            if status not in (0, 1):
                raise RuntimeError("container lookup failed; retain guard")
            present.append(status == 0)
        if time.monotonic() >= deadline:
            raise TimeoutError("container absence unconfirmed; retain guard")
        if not any(present):
            return
        if present == [False, True]:
            raise RuntimeError("container name and ID disagree; reconcile before cleanup")
        # Removal may complete between the ID and name lookups.
        time.sleep(max(0, min(1, deadline - time.monotonic())))

def service_snapshot(services, listener, peers):
    """Use the same representation on both sides of the JSON handoff."""
    rows = [list(pair) for pair in peers]
    if len(rows) != 2 or any(len(row) != 2 or not all(row) for row in rows):
        raise ValueError("incomplete Apprise or Mailrise identity")
    if not services or not listener:
        raise ValueError("missing service or HTTP listener")
    return {"services": services, "listener": listener, "endpoints": rows}


def verify_services(saved, observed):
    expected = service_snapshot(*saved)
    actual = service_snapshot(*observed)
    differences = [key for key in expected if expected[key] != actual[key]]
    if differences:
        raise ValueError("drift in " + ", ".join(differences))


def translations(rules):
    keys = ("snat", "masquerade", "postrouting", "dnat", "redirect")
    return [line for line in COUNTER.sub("counter", rules).splitlines()
            if any(key in line for key in keys)]


def restart_baseline(before, rules, peers, images, inspect):
    """Reconcile only an authorized Apprise recreation, before either verdict.

    inspect(name, field) reads Podman metadata independently of the ruleset.
    Never use observed DNAT destinations as the expected addresses.
    """
    (old_id, old_ip), (mail_id, mail_ip) = peers
    current = {}
    bridge = ipaddress.ip_network("10.89.0.0/24")
    for name in ("apprise-api", "mailrise"):
        cid = inspect(name, ".Id")
        if (not re.fullmatch("[0-9a-f]{64}", cid)
                or inspect(name, ".State.Running") != "true"
                or inspect(name, ".Image") != images[name]):
            raise ValueError("unexpected running identity: " + name)
        nets = json.loads(inspect(name, "json .NetworkSettings.Networks"))
        ip = nets["notify-network"]["IPAddress"]
        if (ipaddress.ip_address(ip) not in bridge or inspect(name, ".Id") != cid):
            raise ValueError("unstable identity or unexpected bridge: " + name)
        current[name] = (cid, ip)

    new_id, new_ip = current["apprise-api"]
    if current["mailrise"] != (mail_id, mail_ip):
        raise ValueError("Mailrise changed during Apprise restart")
    if new_id in (old_id, mail_id) or new_ip == mail_ip:
        raise ValueError("expected independent replacement Apprise container")

    return _remap_apprise(before, rules, old_ip, new_ip, mail_ip)


def _remap_apprise(before, rules, old_ip, new_ip, mail_ip):
    """Derive the expected rules from independently verified endpoint data."""
    def mapping(port, address):
        return f"tcp dport {port} counter dnat to {address}:{port}"

    expected = [line.strip() for line in before]
    prior = mapping(8000, old_ip)
    mail = mapping(8025, mail_ip)
    if expected.count(prior) != 1 or expected.count(mail) != 1:
        raise ValueError("ambiguous admitted application translations")
    a, m = expected.index(prior), expected.index(mail)
    expected[a] = mapping(8000, new_ip)

    # Only the adjacent rules for the two distinct ports may exchange places.
    # Leave all other rules, duplicates and ordering intact.
    actual = [line.strip() for line in translations(rules)]
    first, last = sorted((a, m))
    if last == first + 1 and actual[first:last + 1] == [expected[last], expected[first]]:
        expected[a], expected[m] = expected[m], expected[a]
    return expected


def verify_translation(before, rules, address, *, restart=None):
    if restart is not None:
        before = restart_baseline(before, rules, **restart)
        publication = f"ip daddr 10.1.3.83 tcp dport 8443 counter dnat to {address}:8443"
        if [line.strip() for line in translations(rules)] != before + [publication]:
            raise ValueError("unexpected post-restart translation")
        return
    expected = Counter(line.strip() for line in before)
    current = Counter(line.strip() for line in translations(rules))
    added = list((current - expected).elements())
    if (expected - current or len(added) != 1 or
            "tcp dport 8443 " not in added[0] or
            not added[0].endswith("dnat to " + address + ":8443")):
        raise ValueError("unexpected translation")


def verify_retirement(reviewed, rules, before, *, restart=None):
    """Validate the guard and remaining port references from one nft snapshot."""
    prefix, marker, body = rules.partition(TABLE)
    table, end, rest = body.partition("\n}")
    if not marker or not end:
        raise ValueError("cannot isolate guard in ruleset")
    guard_counts(reviewed, marker + table + end)
    other = COUNTER.sub("counter", prefix + rest)
    observed = translations(other)
    if restart is not None:
        before = restart_baseline(before, other, **restart)
        observed = [line.strip() for line in observed]
    if re.search(r"\b8443\b", other) or observed != before:
        raise ValueError("forwarding remains or changed")


def verify_delta(index, before, after):
    delta = tuple(new - old for old, new in zip(before, after))
    if index not in range(6) or len(delta) != 2:
        raise ValueError("invalid probe evidence")
    expected = 1 if index < 4 else 0
    if delta[expected] <= 0 or delta[1 - expected] != 0:
        raise ValueError("ambiguous counter evidence")

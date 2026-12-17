"""Private, one-attempt notification adapter. Exact sends or scoped incident alerts. No retries."""
import json
import re
import secrets
import smtplib
import ssl
import time
from email.message import EmailMessage
from http.client import HTTPSConnection, HTTPException
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")


def prepare(alert, actor, route):
    fields = ("operation", "incident", "reason", "role", "severity", "phase",
              "event", "detected", "progress", "deadline", "action")
    message = {k: alert[k] for k in fields}
    for k in ("escalated", "receipt_due"):
        if k in alert:
            message[k] = alert[k]
    if (route not in ("apprise-api", "mailrise") or alert["role"] not in ("primary", "backup")
            or not all(re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", str(v))
                       for v in [*message.values(), actor])):
        raise ValueError("invalid notification fields")
    return dict(message=message, actor=actor, route=route, challenge=secrets.token_hex(16))


def apprise_payload(request):
    severity = request["message"]["severity"]
    kind = {"critical": "failure", "info": "info"}[severity]
    return encode(dict(body=encode(request).decode("ascii"), type=kind))


CRITICAL_EVENTS = frozenset("""
    worker-unavailable monitor-unavailable timer-gap observer-loss capture-stalled
    receipt-expired recovery-overdue warning-unconfirmed deadline-drift
    measurement-failed cleanup-failed local-health-failed worker-exit monitor-exit
    missing-evidence identity-or-time-drift invalid-phase receipt-invalid
    segment-regression progress-invalid restart-unverified acceptance-missing
    phase-regression restoration-unconfirmed deadline-expired
""".split())


def incident_policy(approved, now):
    """Read the original private approval. Never infer authority from an alert."""
    if not isinstance(approved, bytes):
        raise PermissionError("missing operational approval")
    grant = json.loads(approved)
    if (not isinstance(grant, dict) or approved != encode(grant)
            or set(grant) != {"kind", "operation", "incident", "start", "expires", "events", "targets"}
            or grant["kind"] != "incident-v1"
            or any(not isinstance(grant[k], str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", grant[k])
                   for k in ("operation", "incident"))
            or type(grant["start"]) is not int or type(grant["expires"]) is not int
            or not 0 <= grant["start"] <= now < grant["expires"]
            or not isinstance(grant["events"], list) or not grant["events"]
            or any(not isinstance(e, str) or e not in CRITICAL_EVENTS for e in grant["events"])
            or not isinstance(grant["targets"], dict)
            or set(grant["targets"]) not in ({"primary"}, {"primary", "backup"})):
        raise PermissionError("invalid or expired alert grant")
    for role, dest in grant["targets"].items():
        if (not isinstance(dest, dict)
                or set(dest) != {"role", "actor", "route", "host", "port", "key"}
                or dest["role"] != role or dest["route"] != "apprise-api"
                or type(dest["port"]) is not int or not 1 <= dest["port"] <= 65535
                or not all(isinstance(dest[k], str) for k in ("host", "key", "actor"))
                or not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", dest["host"])
                or not re.fullmatch(r"[A-Za-z0-9_-]+", dest["key"])
                or not re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", dest["actor"])):
            raise PermissionError("invalid incident destination")
    if len(grant["targets"]) == 2:
        a, b = grant["targets"].values()
        if a["actor"] == b["actor"] or (a["host"], a["port"], a["key"]) == (b["host"], b["port"], b["key"]):
            raise PermissionError("paired routes must be distinct")
    return grant


def check_incident(request, target, approved, now):
    grant = incident_policy(approved, now)
    m = request["message"]
    times = {"event", "detected", "progress", "deadline"}
    if m.get("role") == "backup":
        times.update(("escalated", "receipt_due"))
    elif "escalated" in m:
        times.add("escalated")
    keys = {"operation", "incident", "role", "reason", "severity", "action", "phase"}
    if (set(request) != {"actor", "route", "message", "challenge"}
            or set(m) != keys | times or m["severity"] != "critical" or m["action"] != "attend"
            or m["phase"] not in ("armed", "preparing", "capture", "recovery")
            or any(m[k] != grant[k] for k in ("operation", "incident"))
            or m["reason"] not in grant["events"]
            or grant["targets"].get(m["role"]) != target
            or request["actor"] != target["actor"] or request["route"] != target["route"]
            or not re.fullmatch("[0-9a-f]{32}", request["challenge"])
            or any(type(m[k]) is not int or not 0 <= m[k] < 2**63 for k in times)
            or not grant["start"] <= m["event"] <= m["detected"] <= now):
        raise PermissionError("alert outside approved incident")


def send_once(directory, request, target, *, approved, incident=False):
    """Require independent authority before creating an attempt."""
    if incident:
        check_incident(request, target, approved, time.time())
    elif (approved != encode([request, target])
            or not re.fullmatch("[0-9a-f]{32}", request["challenge"])
            or target["actor"] != request["actor"] or target["route"] != request["route"]
            or target["role"] != request["message"]["role"]):
        raise PermissionError("review exact message and destination first")
    host, port = target["host"], target["port"]
    body = encode(request).decode("ascii")
    if incident:
        # The operation directory is fixed. A new challenge cannot replay the same alert.
        message = request["message"]
        claim = Path(directory) / (message["role"] + "-" + message["reason"])
        with claim.open("xb") as file:
            file.write(encode(dict(challenge=request["challenge"], operation=message["operation"],
                                   incident=message["incident"])))
    record = Path(directory) / request["challenge"]
    record.mkdir(mode=0o700)
    (record / "attempt").write_bytes(encode(dict(request=request, utc=int(time.time()))))
    tls = ssl.create_default_context()
    status = "unknown"
    try:
        if request["route"] == "apprise-api":
            key = target["key"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
                raise ValueError("invalid key")
            conn = HTTPSConnection(host, port, timeout=5, context=tls)
            try:
                conn.request("POST", "/notify/" + key, apprise_payload(request),
                             {"Content-Type": "application/json"})
                code = conn.getresponse().status
                status = "accepted" if 200 <= code < 300 else "failed"
            finally:
                conn.close()
        elif request["route"] == "mailrise":
            msg = EmailMessage()
            msg["Subject"] = "Operation supervision"
            msg["From"], msg["To"] = target["sender"], target["recipient"]
            msg.set_content(body)
            with smtplib.SMTP(host, port, timeout=5) as smtp:
                smtp.starttls(context=tls)
                smtp.send_message(msg, from_addr=target["sender"], to_addrs=[target["recipient"]])
                status = "accepted"
        else:
            raise ValueError("unsupported route")
    except (smtplib.SMTPResponseException, smtplib.SMTPRecipientsRefused,
            smtplib.SMTPNotSupportedError, ssl.SSLCertVerificationError, ConnectionRefusedError):
        status = "failed"
    except (OSError, HTTPException):
        pass
    (record / "result").write_bytes(encode(dict(status=status, utc=int(time.time()))))
    return status


def verify(request, roster, status, signature, *, staffing="paired"):
    """Verify a responder signature over the retained request and distinct decision."""
    m = request["message"]
    role = m["role"]
    if staffing == "solo":
        if role != "primary" or set(roster) != {"primary"}:
            raise ValueError("solo operator required")
    elif staffing != "paired" or set(roster) != {"primary", "backup"}:
        raise ValueError("paired roster required")
    actor, key = roster[role]
    if (status not in ("ack", "received") or request["actor"] != actor
            or staffing == "paired" and roster["primary"][0] == roster["backup"][0]
            or staffing == "paired" and roster["primary"][1] == roster["backup"][1]):
        raise ValueError("unassigned responder or invalid decision")
    Ed25519PublicKey.from_public_bytes(key).verify(
        signature, encode(dict(request=request, status=status)))
    return dict(operation=m["operation"], incident=m["incident"],
                key=role + "/" + m["reason"], actor=actor, status=status)


def record_reply(directory, challenge, roster, status, signature, *, staffing="paired"):
    """Retain the first authenticated proof privately. Return only safe fields."""
    if not re.fullmatch("[0-9a-f]{32}", challenge):
        raise ValueError("invalid attempt")
    record = Path(directory) / challenge
    request = json.loads((record / "attempt").read_bytes())["request"]
    if request["challenge"] != challenge:
        raise ValueError("wrong attempt")
    event = verify(request, roster, status, signature, staffing=staffing)
    with (record / status).open("xb") as proof:
        proof.write(encode(dict(utc=int(time.time()), signature=signature.hex())))
    return event

"""Private, one-attempt notification adapter. No automatic dispatch or retries."""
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


def send_once(directory, request, target, *, approved):
    """Trusted caller supplies the exact separately approved request and target."""
    if (approved != encode([request, target])
            or not re.fullmatch("[0-9a-f]{32}", request["challenge"])
            or target["actor"] != request["actor"] or target["route"] != request["route"]
            or target["role"] != request["message"]["role"]):
        raise PermissionError("review exact message and destination first")
    host, port = target["host"], target["port"]
    body = encode(request).decode("ascii")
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

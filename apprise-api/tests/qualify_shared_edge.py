"""Run only inside a disposable network-none Caddy validation container."""
import base64
import json
import os
from pathlib import Path
from contextlib import closing
from http.client import HTTPSConnection
import secrets
import ssl
import socket
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fleet_senders import REGISTRY, register

weekly = "nautobot-weekly"
pair = ("monitoring-supervision", "kuma-weekly")


def qualify(directory):
    accounts = register(json.loads(REGISTRY.read_text()))
    assert all(accounts[name]["stage"] != "retired" for name in (weekly, *pair))
    template = Path("/weekly.caddy").read_text()
    # Reuse the registered method, path and original URI checks. Substitute only
    # loopback sources, isolated verifiers and a response in place of forwarding.
    matcher = template.split("@weekly {", 1)[1].split("method POST", 1)[1].split("\n\t}", 1)[0]
    passwords = {name: secrets.token_urlsafe(32) for name in (weekly, *pair)}
    for name, password in passwords.items():
        digest = subprocess.run(["caddy", "hash-password"], input=password + "\n",
                                capture_output=True, text=True, check=True).stdout.strip()
        (directory / (name + ".users")).write_text(name + " " + digest + "\n")
    for index, revoked in enumerate((None, *pair)):
        ipv6 = "weekly" if index == 1 else "monitoring"
        config = "{\n admin off\n auto_https disable_redirects\n skip_install_trust\n}\nhttps://localhost:18443 {\n tls internal\n"
        for group, names, address in (("weekly", [weekly], "127.0.0.2"),
                                      ("monitoring", pair, "127.0.0.1")):
            if group == ipv6:
                address += " ::1"
            config += f" @{group} {{\n remote_ip {address}\n method POST{matcher}\n }}\n handle @{group} {{\n"
            # route keeps the response stub after authentication.
            config += " route {\n basic_auth {\n"
            for name in names:
                if name != revoked:
                    config += f" import {directory}/{name}.users\n"
            config += " }\n respond 200\n }\n }\n"
        config += " respond 403\n}\n"
        (directory / "Caddyfile").write_text(config)
        server = subprocess.Popen(["caddy", "run", "--config", "Caddyfile"], cwd=directory,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                if server.poll() is not None:
                    raise RuntimeError("Caddy failed to start")
                ca = directory / "caddy/pki/authorities/local/root.crt"
                if ca.exists():
                    try:
                        context = ssl.create_default_context(cafile=str(ca))
                        with closing(HTTPSConnection("localhost", 18443, context=context, timeout=2)) as probe:
                            probe.connect()
                        break
                    except OSError:
                        pass
                time.sleep(.05)
            else:
                raise RuntimeError("no trusted listener")

            def check(source, name, expected, method="POST", path="/notify/apprise", password=None):
                headers = {}
                if name:
                    raw = (name + ":" + (password or passwords[name])).encode()
                    headers["Authorization"] = "Basic " + base64.b64encode(raw).decode()
                conn = HTTPSConnection("localhost", 18443, context=context, timeout=3,
                                       source_address=(source, 0))
                target = "::1" if ":" in source else "127.0.0.1"
                try:
                    with socket.create_connection((target, 18443), 3, (source, 0)) as raw:
                        conn.sock = context.wrap_socket(raw, server_hostname="localhost")
                    conn.request(method, path, headers=headers)
                    result = conn.getresponse().status
                    if result != expected:
                        raise AssertionError((source, name, method, path, expected, result))
                finally:
                    conn.close()

            for source, allowed in (("127.0.0.1", pair), ("127.0.0.2", [weekly]),
                                    ("::1", pair if ipv6 == "monitoring" else [weekly])):
                for name in passwords:
                    check(source, name, 200 if name in allowed and name != revoked else 401)
                check(source, None, 401)
            active = next(name for name in pair if name != revoked)
            check("127.0.0.1", active, 401, password=passwords[next(n for n in pair if n != active)])
            check("127.0.0.3", active, 403)
            check("127.0.0.1", active, 403, method="GET")
            for path in ("/notify/apprise?x=1", "/notify/other", "/notify/%61pprise"):
                check("127.0.0.1", active, 403, path=path)
            print("passed", revoked or "both enabled")
        finally:
            server.terminate()
            server.wait(timeout=5)


if __name__ == "__main__":
    if set(os.listdir("/sys/class/net")) != {"lo"}:
        raise SystemExit("requires an isolated loopback namespace")
    os.umask(0o077)
    with tempfile.TemporaryDirectory() as work:
        os.environ["XDG_DATA_HOME"] = work
        qualify(Path(work))

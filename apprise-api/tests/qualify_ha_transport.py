"""Run the proposed proxy and backend together on isolated loopback."""
import base64
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import threading
import time


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        self.server.posts.append((self.path, self.headers.get("Authorization"),
                                  self.headers.get("Proxy-Authorization")))
        self.do_GET()

    def do_GET(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


def run(*args, **kwargs):
    return subprocess.run(args, capture_output=True, text=True, check=True,
                          timeout=12, **kwargs).stdout.strip()


def qualify():
    assert Path("/run/.containerenv").exists() and os.listdir("/sys/class/net") == ["lo"]
    backend = "apprise-backend.local.theama.co"
    edge = "apprise.local.theama.co"
    run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=fixture", "-addext", f"subjectAltName=DNS:{edge},DNS:{backend}",
        "-keyout", "privkey.pem", "-out", "fullchain.pem")
    auth = {}
    for group, names in {"node-a": ["worker-a", "edge-a"], "node-b": ["worker-b", "edge-b"],
                         "apprise-weekly": ["weekly"]}.items():
        with Path(group + ".users").open("w") as handle:
            for name in names:
                password = secrets.token_urlsafe(28)
                digest = run("caddy", "hash-password", input=password + "\n")
                handle.write(f"{name} {digest}\n")
                auth[name] = "Basic " + base64.b64encode(f"{name}:{password}".encode()).decode()
    Path("apprise-edge.header").write_text('header_up Authorization "' + auth["edge-a"] + '"\n')
    base = str(Path.cwd())
    side = Path("/backend").read_text().replace("/certs/current", base).replace("/run/apprise-auth", base)
    side = side.replace("10.1.0.53", "127.0.0.1").replace("10.1.0.54", "127.0.0.2")
    side = side.replace("apprise-api:8000", "127.0.0.1:18000")
    proxy = Path("/edge").read_text().replace("/etc/caddy/private", base)
    proxy = proxy.replace(edge + " {", edge + ":9443 {").replace("10.1.3.83:8443", "127.0.0.1:8443")
    proxy = proxy.replace("import local_tls", f"tls {base}/fullchain.pem {base}/privkey.pem")
    proxy = "\n".join("    bind 127.0.0.1" if l.strip().startswith("bind ") else
                      "        remote_ip 127.0.0.1" if l.strip().startswith("remote_ip ") else l
                      for l in proxy.splitlines())
    Path("Caddyfile").write_text(side + "\n" + proxy + "\n")
    os.environ["SSL_CERT_FILE"] = base + "/fullchain.pem"
    with HTTPServer(("127.0.0.1", 18000), Receiver) as api:
        api.posts = []
        threading.Thread(target=api.serve_forever, daemon=True).start()
        process = subprocess.Popen(["caddy", "run", "--config", "Caddyfile", "--adapter", "caddyfile"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            def request(user="", ip="127.0.0.1", host=backend, path="/notify/apprise", method="POST"):
                port = 8443 if host == backend else 9443
                args = ["curl", "-q", "--noproxy", "*", "--cacert", "fullchain.pem",
                        "--interface", ip, "--resolve", f"{host}:{port}:127.0.0.1",
                        "--max-time", "5", "-s", "-o", "/dev/null", "-w", "%{http_code}",
                        "-X", method, "-H", "Proxy-Authorization: discarded"]
                if user:
                    Path("request.header").write_text("Authorization: " + auth[user] + "\n")
                    args += ["-H", "@request.header"]
                return run(*args, f"https://{host}:{port}{path}")

            for _ in range(60):
                assert process.poll() is None, "candidate failed to load"
                try:
                    if request(path="/status", method="GET") == "200":
                        break
                except subprocess.CalledProcessError:
                    time.sleep(.1)
            else:
                raise AssertionError("backend readiness")
            assert request() == "401"
            assert request("worker-b") == "401"
            assert request("worker-a", "127.0.0.3") == "403"
            assert request("worker-a", method="GET") == "403"
            assert request("worker-a", path="/notify/apprise?extra") == "403"
            assert request("weekly") == "401"
            assert request("worker-a", host=edge) == "401"
            assert not api.posts
            for node, ip in (("a", "127.0.0.1"), ("b", "127.0.0.2")):
                for role in ("edge", "worker"):
                    assert request(role + "-" + node, ip) == "200"
            assert request("weekly", host=edge) == "200"
            assert api.posts == [("/notify/apprise", None, None)] * 5
            # Run the actual queue client with only the resolved IP and trust root changed.
            for folder in ("pending", "inflight", "delivered", "dead-letter", "run"):
                Path(folder).mkdir(mode=0o700)
            Path("curl-local").write_text("""#!/bin/bash
set -eu
args=()
for arg in "$@"; do
    args+=("${arg/10.1.3.83/127.0.0.1}")
done
exec /usr/bin/curl "${args[@]}" --cacert "$PWD/fullchain.pem"
""")
            Path("curl-local").chmod(0o700)
            env = dict(os.environ, CADDY_APPRISE_TEST_MODE="1", CADDY_APPRISE_QUEUE_ROOT=base,
                       CADDY_APPRISE_RUNTIME_ROOT=base + "/run", CADDY_APPRISE_ROUTES=base,
                       CADDY_APPRISE_LOG_FILE=base + "/journal", CADDY_APPRISE_CURL=base + "/curl-local")
            for user in ("worker-b", "worker-a"):
                Path("backend.header").write_text("Authorization: " + auth[user] + "\n")
                run("bash", "/enqueue", "--source", "caddy-sync", "--severity", "failure",
                    "--event-key", user, "--title", "fixture", "--body", "fixture", env=env)
                run("bash", "/worker", env=env)
                run("bash", "/worker", env=env)
            assert len(list(Path("dead-letter").glob("*.json"))) == 1
            assert len(list(Path("delivered").glob("*.json"))) == 1
            assert api.posts == [("/notify/apprise", None, None)] * 6
            process.terminate()
            process.wait(timeout=5)
            replacement = secrets.token_urlsafe(28)
            new_hash = run("caddy", "hash-password", input=replacement + "\n")
            users = Path("node-a.users")
            edge_line = users.read_text().splitlines()[1]
            users.write_text(f"worker-a {new_hash}\n{edge_line}\n")
            process = subprocess.Popen(["caddy", "run", "--config", "Caddyfile", "--adapter", "caddyfile"],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(60):
                assert process.poll() is None
                try:
                    if request(path="/status", method="GET") == "200":
                        break
                except subprocess.CalledProcessError:
                    time.sleep(.1)
            assert request("worker-a") == "401"
            auth["worker-a"] = "Basic " + base64.b64encode(f"worker-a:{replacement}".encode()).decode()
            assert request("worker-a") == "200"
            assert request("weekly", host=edge) == "200"
            assert api.posts == [("/notify/apprise", None, None)] * 8
            print("node identities, forwarding, rejection, header stripping and rotation passed")
        finally:
            process.terminate()
            process.wait(timeout=5)
            api.shutdown()


if __name__ == "__main__":
    os.umask(0o077)
    with tempfile.TemporaryDirectory() as directory:
        os.chdir(directory)
        qualify()

"""Run the isolated sidecar check. Return only bounded, nonsecret evidence."""

import subprocess

# Never relay arbitrary fragments, paths or exception text from either pipe.
_MARKERS = {
    "runtime": b"oci runtime",
    "entrypoint": b"unknown command",
    "exec": b"executable file",
    "capabilities": b"operation not permitted",
    "denied": b"permission denied",
    "missing": b"no such file",
    "readonly": b"read-only file system",
    "adapter": b"adapting config",
    "syntax": b"parsing",
    "provision": b"provision",
    "tls": b"tls",
    "certificate": b"certificate",
    "key_pair": b"key pair",
    "mismatch": b"does not match",
    "storage": b"storage",
    "key_path": b"/certs/current/privkey.pem",
    "chain_path": b"/certs/current/fullchain.pem",
    "caddyfile": b"caddyfile",
    "mount": b"mount",
    "network": b"network",
    "error": b"error:",
    "config_load": b"loading config",
    "config_adapted": b"adapted config",
    "config_read": b"using config",
    "module": b"module",
    "open": b"open ",
    "listen": b"listen ",
    "unrecognized": b"unrecognized",
    "not_found": b"not found",
    "flag": b"unknown flag",
    "invalid": b"invalid",
    "pem": b"pem",
    "parse": b"parse",
}


def _summary(data):
    data = data or b""
    lines = data.lower().splitlines()

    def labels(line):
        if line.strip() == b"valid configuration":
            return ["valid"]
        return [label for label, pattern in _MARKERS.items() if pattern in line]

    error = next((line for line in reversed(lines) if b"error:" in line), b"")
    return {
        "bytes": len(data),
        "lines": len(lines),
        "markers": sorted({label for line in lines for label in labels(line)}),
        "last_error": labels(error),
        "last_line": labels(lines[-1]) if lines else [],
        "unknown_lines": sum(not labels(line) for line in lines if line.strip()),
    }


def authenticated_unit(template):
    """Render the offline variant without changing the installed unit template."""
    certs = "--volume /etc/apprise-sidecar/certs:/certs:ro"
    if template.count(certs) != 1 or "/run/apprise-auth" in template:
        raise ValueError("unexpected sidecar volume layout")
    return template.replace(certs, certs + " --volume /etc/apprise-sidecar/auth:/run/apprise-auth:ro")


def validate(image, runtime, name, directory="/etc/apprise-sidecar", *, authenticated=False, auth_directory=None):
    """Call after admission. Caller owns the grant, cleanup and final readback."""
    command = [
        "podman", "run", "--rm", "--name", name, "--pull=never", "--network=none",
        "--read-only", "--user", "65532:65532", "--cap-drop=ALL",
        "--security-opt=no-new-privileges", "--log-driver=none", "--ulimit", "core=0:0",
        "--volume", f"{runtime}/data:/data:rw,noexec,nosuid,nodev",
        "--volume", f"{runtime}/config:/config:rw,noexec,nosuid,nodev",
        "--volume", f"{directory}/Caddyfile:/etc/caddy/Caddyfile:ro",
        "--volume", f"{directory}/certs:/certs:ro",
        "--entrypoint", "caddy", image, "validate",
        "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile",
    ]
    if authenticated:
        position = command.index("--entrypoint")
        command[position:position] = ["--volume", f"{auth_directory or str(directory) + '/auth'}:/run/apprise-auth:ro"]
    try:
        result = subprocess.run(command, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=60)
    except subprocess.TimeoutExpired as exc:
        return {"state": "timeout", "exit": None, "stdout": _summary(exc.stdout),
                "stderr": _summary(exc.stderr)}
    except OSError as exc:
        return {"state": "launch_error", "exit": None, "errno": exc.errno}
    return {"state": "exited", "exit": result.returncode,
            "stdout": _summary(result.stdout), "stderr": _summary(result.stderr)}

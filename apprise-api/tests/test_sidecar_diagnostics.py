"""Exercise the private validation receipt without accessing Podman."""

import json
from pathlib import Path
import runpy
import subprocess
import unittest
from unittest.mock import patch


validate = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "scripts/validate_sidecar.py")
)["validate"]


class Diagnostics(unittest.TestCase):
    def test_candidate_unit(self):
        root = Path(__file__).resolve().parents[1]
        unit = (root / "templates/apprise-sidecar.service").read_text()
        render = runpy.run_path(str(root / "scripts/validate_sidecar.py"))["authenticated_unit"]
        candidate = render(unit)
        extra = " --volume /etc/apprise-sidecar/auth:/run/apprise-auth:ro"
        self.assertEqual(candidate.count(extra), 1)
        self.assertEqual(candidate.replace(extra, ""), unit)
        with self.assertRaises(ValueError):
            render(candidate)

    @patch("subprocess.run")
    def test_separate_streams(self, run):
        run.return_value = subprocess.CompletedProcess(
            [], 1, b"unfamiliar private-value\xff\n",
            b"using config\nError: open /certs/current/privkey.pem: permission denied\n",
        )
        report = validate("example", "/scratch", "test")
        self.assertEqual(report["exit"], 1)
        self.assertEqual(report["stdout"]["unknown_lines"], 1)
        self.assertIn("denied", report["stderr"]["last_error"])
        self.assertNotIn("private-value", json.dumps(report))
        self.assertNotIn("/certs/", json.dumps(report))
        command = run.call_args.args[0]
        self.assertIn("--network=none", command)
        self.assertIn("--pull=never", command)
        self.assertNotIn("--publish", command)
        self.assertEqual(command[command.index("--entrypoint") + 1:][:3],
                         ["caddy", "example", "validate"])

    @patch("subprocess.run")
    def test_verifiers_only_for_authenticated_candidate(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, b"", b"")
        for enabled in (False, True):
            validate("example", "/scratch", "test", "/fixture", authenticated=enabled)
            command = run.call_args.args[0]
            self.assertEqual(command.count("/fixture/auth:/run/apprise-auth:ro"), int(enabled))

    @patch("subprocess.run")
    def test_timeout_does_not_disclose_or_retry(self, run):
        run.side_effect = subprocess.TimeoutExpired(
            "private-command", 60, output=b"private-output", stderr=None
        )
        report = validate("example", "/scratch", "test")
        self.assertEqual(report["state"], "timeout")
        self.assertIsNone(report["exit"])
        self.assertEqual(report["stderr"]["bytes"], 0)
        self.assertNotIn("private", json.dumps(report))
        run.assert_called_once()


if __name__ == "__main__":
    unittest.main()

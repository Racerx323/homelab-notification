"""Workstation approval and receipt boundaries, using substituted host operations."""
import contextlib
import io
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/apprise-upgrade"
upgrade = runpy.run_path(str(SCRIPT))["upgrade"]
scope = upgrade.__globals__
ROWS = {"apprise-api": ("a" * 64, "sha256:" + "b" * 64, "update-available"),
        "mailrise": ("c" * 64, "sha256:" + "d" * 64, "current")}


class WorkstationTest(unittest.TestCase):
    def exercise(self, reply, rows, result=None):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            config = directory / "svmf-production.env"
            initial = ("APPRISE_PLATFORM_DIGEST=sha256:" + "0" * 64 + "\n" +
                       "MAILRISE_PLATFORM_DIGEST=" + ROWS["mailrise"][1] + "\n")
            config.write_text(initial)
            backup = "/var/backups/apprise-container-update/" + directory.name
            preflight = (f"PREFLIGHT_OK: apprise_image_id={ROWS['apprise-api'][0]} "
                         f"mailrise_image_id={ROWS['mailrise'][0]} backup_path_unused={backup}")
            if result == "accept":
                evidence = (f"BACKUP_VERIFIED: {backup}\nACCEPTED: apprise_image_id={'e'*64} "
                            f"mailrise_image_id={ROWS['mailrise'][0]} backup={backup}\n")
                result = subprocess.CompletedProcess([], 0, evidence, "")
            remote = Mock(side_effect=[subprocess.CompletedProcess([], 0, preflight, ""), result])
            with patch.dict(scope, CONFIG=config, installed_helpers=Mock(), comparison=Mock(side_effect=rows),
                            stable=Mock(return_value=("2.4.0", "release-notes")),
                            installed_version=Mock(return_value="2.3.0"), remote=remote), \
                    patch("sys.stdin.isatty", return_value=True), patch("builtins.input", return_value=reply), \
                    contextlib.redirect_stdout(io.StringIO()):
                record = {}
                try:
                    message = upgrade(None, directory, record)
                finally:
                    self.initial = initial
                    self.config = config.read_text()
                    self.calls = [call.args for call in remote.call_args_list]
                    self.record = record
                    self.consumed = (directory / "receipt.json").exists()
            return message

    def test_enter_cancels_after_preflight(self):
        self.assertIn("Cancelled", self.exercise("", [ROWS]))
        self.assertEqual(len(self.calls), 1)
        self.assertIn("--preflight-only", self.calls[0])
        self.assertEqual(self.config, self.initial)
        self.assertFalse(self.consumed)

    def test_drift_requires_new_review(self):
        with self.assertRaisesRegex(ValueError, "changed after review"):
            self.exercise("y", [ROWS, {}])
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.config, self.initial)
        self.assertFalse(self.consumed)

    def test_success_reports_verified_backup_and_running_version(self):
        message = self.exercise("y", [ROWS, ROWS], "accept")
        self.assertIn("Running apprise-api 2.4.0", message)
        self.assertEqual(self.config, self.initial.replace("0" * 64, "b" * 64))
        self.assertEqual(self.record["pin_closeout"], "complete")
        self.assertTrue(self.record["backup_verified"])
        self.assertEqual(self.record["running_image_ids"]["mailrise"], ROWS["mailrise"][0])

    def test_one_attempt_on_rollback(self):
        result = subprocess.CompletedProcess([], 1, "", "ROLLBACK_OK: restored")
        with self.assertRaisesRegex(RuntimeError, "ROLLBACK_OK"):
            self.exercise("y", [ROWS, ROWS], result)
        self.assertEqual(self.calls[0][:-1], self.calls[1])
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.config, self.initial)
        self.assertTrue(self.consumed)
        self.assertIn(ROWS["apprise-api"][1], self.calls[1])

    def test_acceptance_requires_backup_evidence(self):
        with self.assertRaisesRegex(ValueError, "missing acceptance"):
            self.exercise("y", [ROWS, ROWS], subprocess.CompletedProcess([], 0, "", ""))
        self.assertFalse(self.record["backup_verified"])

    def test_pin_conflict_preserves_accepted_status(self):
        with patch.dict(scope, update_pins=Mock(side_effect=ValueError("pin changed"))):
            with self.assertRaisesRegex(RuntimeError, "Accepted.*Local pin update pending"):
                self.exercise("y", [ROWS, ROWS], "accept")
        self.assertTrue(self.record["status"].startswith("Accepted."))
        self.assertEqual(self.config, self.initial)

    def test_two_pin_write_is_atomic_on_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "pins"
            text = ("# retained comment\r\nAPPRISE_PLATFORM_DIGEST=sha256:" + "0"*64 +
                    "\r\nMAILRISE_PLATFORM_DIGEST=sha256:" + "1"*64 + "\r\n")
            config.write_bytes(text.encode())
            candidates = {name: {"digest": row[1]} for name, row in ROWS.items()}
            with patch.dict(scope, CONFIG=config):
                previous = scope["pin_values"](config.read_bytes(), candidates)
                edited = text.replace("1"*64, "2"*64).encode()
                config.write_bytes(edited)
                with self.assertRaisesRegex(ValueError, "changed during"):
                    scope["update_pins"](previous, candidates)
                self.assertEqual(config.read_bytes(), edited)
                config.write_bytes(text.replace("retained", "edited").encode())
                scope["update_pins"](previous, candidates)
                self.assertEqual(config.read_bytes(), text.replace("retained", "edited")
                                 .replace("0"*64, "b"*64).replace("1"*64, "d"*64).encode())

    def test_mailrise_development_digest(self):
        with patch.dict(scope, registry=Mock(return_value={"Tags": ["1.4.0", "latest"]}),
                        platform_digest=Mock(return_value=ROWS["apprise-api"][1])):
            with self.assertRaisesRegex(ValueError, "differs"):
                scope["stable"]("mailrise", ROWS["mailrise"][1])

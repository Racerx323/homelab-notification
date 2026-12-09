"""Exercise the shipped transaction with temporary data and simulated service boundaries."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

UPDATER = Path(__file__).resolve().parents[1] / "scripts/update-rootful-systemd-containers.sh"
OLD = "a" * 64
NEW = "b" * 64
DIGEST = "sha256:" + "c" * 64


class TransactionTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.backup = self.root / "backups/attempt"
        data = self.root / "data"
        data.mkdir()
        (data / "payload").write_text("saved state")
        (self.root / "mailrise.conf").write_text("saved configuration")
        (self.root / "apprise-api").write_text(OLD)
        (self.root / "mailrise").write_text(OLD)
        source = UPDATER.read_text()
        for old, new in [("/var/backups/apprise-container-update", self.root / "backups"),
                         ("/var/lib/apprise", data), ("/etc/mailrise.conf", self.root / "mailrise.conf"),
                         ("/run/lock/apprise-container-lifecycle.lock", self.root / "lock"),
                         ("[[ $EUID -eq 0 ]]", "true")]:
            self.assertIn(old, source)
            source = source.replace(old, str(new))
        self.updater = self.root / "updater"
        self.updater.write_text(source)
        self.stub("curl", "exit 0")
        self.stub("systemctl", """
case "$1" in
    is-active|is-enabled|stop) ;;
    start) [[ $2 != apprise-api.service || ! -e fail-start || $(cat apprise-api) == "$OLD" ]] ;;
    cat) printf '%s\\n' docker.io/caronc/apprise:latest docker.io/yoryan/mailrise:latest ;;
    *) exit 1 ;;
esac""")
        self.stub("podman", """
case "$1:$2" in
    info:--format) echo arm64 ;;
    manifest:inspect) [[ $3 == docker.io/caronc/apprise:latest || $3 == docker.io/yoryan/mailrise:stable ]] || exit 1
        printf '{"manifests":[{"platform":{"architecture":"arm64","os":"linux"},"digest":"%s"}]}' "$DIGEST" ;;
    container:exists) test -f "$3" ;;
    container:inspect) if [[ $5 == '{{.Image}}' ]]; then cat "$3"; else echo running; fi ;;
    image:inspect) echo "$NEW" ;;
    pull:*) ;;
    port:*) echo 127.0.0.1:8025 ;;
    tag:*) case "$3" in *apprise:latest) echo "$2" > apprise-api ;; *mailrise:latest) echo "$2" > mailrise ;; *) exit 1 ;; esac ;;
    *) exit 1 ;;
esac""")

    def stub(self, name, script):
        executable = self.root / name
        executable.write_text("#!/bin/bash\nset -eu\n" + script + "\n")
        executable.chmod(0o700)

    def run_update(self, *args, service="apprise"):
        return subprocess.run(["bash", self.updater, "--backup-dir", self.backup, f"--{service}-digest",
                               DIGEST, "--expected-apprise-id", OLD, "--expected-mailrise-id", OLD, *args],
                              cwd=self.root, text=True, capture_output=True,
                              env=dict(os.environ, PATH=f"{self.root}:/usr/bin:/bin",
                                       OLD=OLD, NEW=NEW, DIGEST=DIGEST))

    def test_accept_and_refuse_replay(self):
        preflight = self.run_update("--preflight-only")
        self.assertEqual(preflight.returncode, 0, preflight.stderr)
        self.assertFalse(self.backup.exists())
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("BACKUP_VERIFIED:", result.stdout)
        self.assertIn(f"ACCEPTED: apprise_image_id={NEW} mailrise_image_id={OLD}", result.stdout)
        self.assertEqual((self.backup / "apprise-data.snapshot/payload").read_text(), "saved state")
        self.assertIn("backup directory already exists", self.run_update().stderr)

    def test_mailrise_stable_updates_existing_local_tag(self):
        result = self.run_update(service="mailrise")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"ACCEPTED: apprise_image_id={OLD} mailrise_image_id={NEW}", result.stdout)

    def test_changed_predecessor_stops_before_pull(self):
        (self.root / "mailrise").write_text(NEW)
        result = self.run_update()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("running stack changed", result.stderr)
        self.assertFalse(self.backup.exists())

    def test_failed_candidate_recovers(self):
        (self.root / "fail-start").touch()
        result = self.run_update()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ROLLBACK_OK:", result.stderr)
        self.assertEqual((self.root / "apprise-api").read_text().strip(), OLD)
        self.assertTrue((self.backup / "failed-apprise-data/payload").exists())

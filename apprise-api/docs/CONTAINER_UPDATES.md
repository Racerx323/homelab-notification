# Container Update Runbook

Use the WSL workstation to upgrade Apprise API and Mailrise on J1-SVMF.

## Upgrade from WSL

After the weekly alert, run this command from any directory in an interactive WSL terminal:

```bash
apprise-upgrade
```

If both images are current, the command exits before prompting. Otherwise it reviews the pending images together. Use `apprise-upgrade apprise-api` or
`apprise-upgrade mailrise` to select one service. Both services briefly stop while
the updater snapshots the stack and restarts it in dependency order.

Review the running version, proposed stable release, release notes, ARM64 digest,
host and backup directory. Older images without a version label can appear by image ID.
Press **Enter** to cancel or **y** to approve once. Keep WSL connected until the
receipt reports the outcome. A changed candidate or predecessor requires a fresh review.

Apprise candidates must match the published stable release version and Git commit.
The weekly checker and apply preflight both read Mailrise’s upstream `stable` tag.
The workstation also checks its ARM64 digest against the highest numeric release tag.
The systemd unit uses its existing local tag with pulling disabled. Moving a host from
a development build to the published release requires the same interactive approval.

### One-time setup

WSL needs Python 3, Skopeo and noninteractive SSH access as `pi` using the verified
host key. The host needs noninteractive sudo for the lifecycle helpers and read-only
image/version checks. The launcher verifies both installed helper checksums against this
checkout before use. For a new host or a helper checksum mismatch, follow the
[host helper installation procedure](CONTAINER_LIFECYCLE.md#install-the-timer).

From the notification repository root, install the command on the WSL PATH:

```bash
mkdir -p ~/.local/bin
ln -s "$PWD/apprise-api/scripts/apprise-upgrade" ~/.local/bin/apprise-upgrade
```

### Read the result

The launcher prints its private receipt path under `.local-evidence/notification-upgrades`
at startup. Acceptance confirms both running image IDs, the Apprise HTTP status endpoint,
the Mailrise port mapping, and a stopped-state snapshot on svmf whose file contents
matched their sources. Keep the backup and prior images through the observation period.
If SSH disconnects during apply, inspect the host, backup and receipt before another attempt.
A `ROLLBACK_OK` result confirms the prior images and service health. If recovery is
unconfirmed or the updater exits `125`, inspect the private `apply.log` beside the
receipt and the service journals on J1-SVMF before another attempt.
With an enabled [sidecar](CONTAINER_LIFECYCLE.md#optional-sidecar),
a sidecar-only failure can leave healthy candidate images running with
exit 125. Automatic pin reconciliation stops. Check the running images
before further work. After an updater revision, install the reviewed
helper under separate authority before using the launcher. Its checksum
check rejects an older installed copy.

The weekly timer reconciles its notification state on its next run. After acceptance,
the launcher writes each upgraded service’s reviewed digest to the local
[production configuration](../configs/svmf-production.env) and records closeout in the receipt. Review the
working-tree diff before committing. If the receipt reports pending pin reconciliation,
use its accepted candidate digests to resolve the local file. The release has already succeeded.

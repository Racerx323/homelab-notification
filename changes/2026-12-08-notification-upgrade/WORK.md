# Work ledger

Plan and acceptance criteria are in PLAN.md. The operating procedure lives in apprise-api/docs/CONTAINER_UPDATES.md.

- W-001 In progress. Bind weekly candidates to stable releases. Mailrise publishes numeric image tags and a stable alias. Its latest ARM64 image differs from 1.4.0. Apprise publishes a GitHub release and labels its platform image with the source revision.
- W-002 In progress. The updater checks the unused backup directory before taking its lock. Recheck under the lock, verify reviewed predecessors and compare snapshots before switching tags.
- W-003 In progress. Exercise interactive approval, drift, receipts and recovery reporting locally and document host prerequisites.

## Disposition

Local implementation and workstation installation complete. Production use starts with an authorized host-helper deployment.

- W-001 Resolved. Public registry and GitHub checks exercised both selectors on December 8. Apprise resolved to 2.4.0 and Mailrise stable to 1.4.0. The observed Mailrise latest digest differed from stable. No installed production version was inferred.
- W-002 Resolved. Local transaction tests exercised matching predecessors, admission drift, verified snapshot, rejection of a reused directory and rollback after candidate startup failed.
- W-003 Resolved. Interactive boundary tests covered cancellation, drift, one apply call, missing backup evidence and accepted output. The PATH entry resolved from outside the checkout. ShellCheck initially flagged intentional literal quoting in a policy assertion. The corrected assertion and shell checks passed. See RESULT.md.

- W-004 In progress. Align Mailrise weekly discovery and locked apply admission with the stable ARM64 release. Preserve the local systemd tag.
- W-005 In progress. Install the two reviewed helpers with the existing lock and verified backup. Admission found the expected prior helper hashes, active services and timer, and the hostname J1-SVMF behind the verified SSH alias. Accept this observed hostname in the workstation check. Test through cancellation.

- W-004 Resolved. The deployed checker advertises Mailrise stable. The locked updater checks that channel before pulling by digest and retagging the systemd-managed local image. Ten Python tests and all three shell suites passed, including a Mailrise-only stable transaction. ShellCheck and the readonly/local collision check passed.
- W-005 Resolved. Both installed hashes matched the reviewed files. Verified host backup is /var/backups/apprise-helper-upgrade.weDbM3ik. The installed WSL command reached real preflight and cancelled before apply. Private receipt is .local-evidence/notification-upgrades/upgrade-xmdm7f9j/receipt.json in the workspace.

- W-006 Resolved. Operator approved Mailrise 1.4.0 on svmf. Verified the private receipt for upgrade-ldl5ne4u and updated the fresh-install Mailrise pin and its policy assertion. The transaction covered Mailrise only.

- W-007 Resolved. Workstation closeout writes the accepted candidate pins to the fresh-install configuration. The receipt preserves host acceptance when local reconciliation is pending. Qualified locally with 12 Python tests and all three shell suites.

# Fleet notification senders

## Fleet standard

For new fleet notifications, use authenticated HTTPS through Caddy to
Apprise when the client supports it. Use Mailrise for SMTP-only producers.
Review unsupported clients with Notification before adding an exception.
Keep existing paths until replacements are accepted. Confirm publication
and acceptance before use. Never silently fall back to plaintext.

Use the [migration ledger](../../changes/2026-12-19-fleet-notification-security/WORK.md) for sequencing, holds and acceptance.
Add a separate task for each newly identified producer. Record SMTP
clients in the inventory without issuing them API credentials. Register
each HTTPS sending workload in the [sender registry](../configs/fleet-senders.json).
A registration describes intent. Only the reviewed Caddy release and
installed client configuration control traffic.

## Intended architecture

```mermaid
flowchart TD
    N[Nautobot weekly checker] -->|HTTPS with Nautobot credential| C
    M[Monitoring supervisor] -->|HTTPS with Monitoring credential| C
    K[Kuma weekly checker] -->|HTTPS with Kuma credential| C
    R[Kuma dashboard] -->|Private webhook| L[Local relay]
    L -->|HTTPS with alert credential| C
    W[Windows repository sync] -->|HTTPS with sync credential| C
    F[Future fleet applications] -->|HTTPS with application credentials| C
    C[Caddy HA cluster] -->|Verified HTTPS on 8443| S[Existing TLS sidecar on svmf]
    S -->|Private container network| A[Apprise API]
    A --> P[Pushover]
    A --> D[Discord]
    A --> E[Mailgun email]
```

The shared destination ID is `apprise`. It selects the same three
destinations for all senders. All three depend on Apprise. A shared outage
remains an accepted risk. An incident approval controls when to send.
The sender credential identifies the application to Caddy. Neither proves
operator receipt or acknowledgement.

## Add a sender

1. **Register the workload.** Add an entry at stage `proposed` with its
   owner, host, unique account, work reference and individual IPv4 or IPv6
   addresses. Use inventory to plan. Confirm actual source addresses as
   seen by both proxies under separate scope before enabling access.
   Run these offline checks from the Notification repository, substituting
   the account under review.

   ```sh
   python3 -B apprise-api/scripts/fleet_senders.py
   python3 -B apprise-api/scripts/fleet_senders.py monitoring-supervision
   python3 -B -m unittest discover -s apprise-api/tests -p test_fleet_senders.py
   ```

   Monitoring accounts on j2-svpi3bmf and the two Nautobot workloads
   on j2-svpi4mf may each share their own host's exact addresses.
   Keep separate credentials. The recurring account is proposed only.
   Reject partial overlap or sharing between groups.

2. **Stage one credential.** Obtain staging authority. Complete both
   nonmutating edge preflights before sender creation. Recheck immediately
   before installation. Use the existing private handoff to give the sender
   its password and each proxy only the matching bcrypt verifier. Verify
   both bindings privately before recording `staged`. Keep secrets and
   verifier values out of Git, arguments, logs and incident records.
   Keep weekly staging separate. For Monitoring use the [supervision procedure](../../../homelab-monitoring-observability/supervision/README.md#inactive-supervision-pairing). Never replay an accepted stage.

3. **Authorize the pair.** In a reviewed successor release, match the actual
   source **and** its own account on the exact original request
   `POST /notify/apprise`. Keep other sources, methods, paths and query
   variants denied. Never pool accounts behind a combined address list.
   Keep each verifier separate and outside every other sender's import
   pattern. Reserve `apprise-weekly*.users` for the single weekly file.
   Strip authorization headers before proxying. Reuse backend TLS checks,
   health checks and zero retries. Reuse the existing HA runner and
   [Caddy onboarding procedure](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md#apprise-weekly-sender).
   Check both proxies, HA roles, imports and backend TLS health before
   upload. Preserve existing registrations when adding a sender.

4. **Configure the client.** Use Basic authentication only over verified
   HTTPS to `https://apprise.local.theama.co/notify/apprise` with its own
   protected credential. Disable redirects, automatic retries and HTTP
   fallback. Keep the old route available to unmigrated consumers.
   Switch one producer at a time without duplicate delivery.

5. **Verify and accept.** Test the intended pair and reject missing,
   incorrect and cross-account credentials, wrong sources and wrong
   requests offline. Confirm both proxies and the VIP under the owner's
   release procedure. Treat any request capable of delivery as a send,
   including a negative POST. Obtain explicit scope for the message,
   recipients and attempt count. Record API outcome and confirmed receipt
   separately. On uncertain delivery reconcile before another attempt.
   Record `accepted` only after owner acceptance with an evidence reference.
   Keep incident timing, escalation and recovery checks with Monitoring.

For rotation, revalidate that sender's new verifier on both nodes and
coordinate only its client. For revocation, remove its authorization on
both nodes, verify denial and unaffected peers, then retire its credential
and mark the account `retired`. Retain attribution by account, source,
time and outcome without message bodies or authorization headers.

## Migration and current exposure

Inventory direct HTTP consumers, SMTP clients, the relay’s internal
connection and health or management calls separately. Keep Mailrise
compatible with existing SMTP clients. Restrict each listener only after
the affected owners verify migration or document exceptions.

The edge protects only
requests that traverse it. Reachable plaintext API access can bypass
sender restrictions. Before narrowing either listener, reconcile inventory
with authorized usage evidence over relevant schedules, including rare
failure alerts. Record owner, source, transport, last use, migration result
or accepted exception in the owning ledger. Verify replacements and
recovery before separately approving any restriction. Leave unknown
consumers in service pending review.

Reuse the existing certificate lifecycle, sidecar, image, ingress guard,
bridge controls and expiry checks. No per-sender deployment runner or
recovery fixture is needed.

## Shared Monitoring host

For the accepted Caddy W-036 and W-037 release, keep the Nautobot source block separate.
Use a second Caddy handle matching only the verified Monitoring addresses
and the same exact method, path and original URI. Within that handle,
use one `basic_auth` block. Import only the explicitly approved verifier
files for that host. No new listener, special header or path is required.
Use the same protected upstream settings as the weekly proposal.

| Account | Exact verifier basename | Client credential ID |
| --- | --- | --- |
| Monitoring dispatch | `monitoring-supervision.users` | `monitoring-supervision` |
| Kuma release check | `kuma-weekly.users` | `kuma-weekly` |
| Kuma dashboard alerts | `kuma-alerts.users` | `kuma-alerts` |

Windows uses a separate source block with only `windows-reposync.users`.
Verify the selected Link address and DHCP reservation on both proxies.
Do not allow the temporary IPv6 address. Match each wildcard import
to one reviewed basename. Verify each client separately after edge activation.

Generate separate random passwords using the weekly format, 24 to 72
printable non-space ASCII bytes. Verify each file binds exactly its
intended username and a distinct verifier. Reject password reuse during
private pairing. Never import a directory wildcard for this host.
For supervision, Caddy uses `monitoring-supervision.users*` so the
restricted sync account can parse the fragment without reading credentials.
Require the exact file above as the sole match on each proxy before selection.
Keep backups outside the pattern. See the [Caddy import checks](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md#supervision-route-replacement).

The [accepted checker](../../changes/2026-12-19-fleet-notification-security/RESULT.md#w-035-checker-activation)
and supervision imports share the Pi source pair. Restore each from
separate custody. Dashboard alerts have no authority to use either account.
Remove a retired import on both proxies
before removing its verifier. If neither account remains, remove the
handle. Never use an empty authentication block.

Caddy authenticates the supplied account and source. A process holding
the other password on the same host could impersonate that account.
Use separate root-only source directories and load one sender credential
per service through systemd. This limits accidental access. Root on the
Pi remains trusted because the checker inspects rootful Podman. Reassess
if either workload becomes untrusted or the observed source is shared
through NAT. TLS and Basic authentication do not deduplicate messages.
The [Kuma checker](../../../homelab-monitoring-observability/uptime-kuma/docs/OPERATIONS.md#recover-a-release-check)
and [dispatcher](../../supervision/README.md#fleet-transport-and-recovery)
own their respective replay controls.

### Paired sender qualification

The [handoff](../scripts/fleet_pair.py) accepts two protected reads after
the Caddy coordinator admits both proxies. Keep sender readback on the
trusted provisioning boundary. Never return workstation passwords in
reports. Use dedicated Doppler custody for the Kuma relay and the task
principal's protected DPAPI store for Windows. Verify native readback
separately. A mismatch stops before either pipe is written. On uncertainty
reconcile both nodes and sender state before proceeding.

Check [Windows permissions](../../../homelab-scripts/windows/wsl-code-directory-sync/README.md#check-migration-readiness)
and [Kuma namespace isolation](../../../homelab-monitoring-observability/uptime-kuma/operations/alerts/README.md)
before activation. Preserve direct HTTP loopback for the Netdata release
checker and container updater. Review LAN HTTP separately from SMTP.

## Proposed listener restrictions

The [HTTP](../proposals/restrict-http.nft) and [SMTP](../proposals/restrict-smtp.nft)
tables are independent, inactive candidates for SVMF. Keep them out of
the default build until [W-034](../../changes/2026-12-19-fleet-notification-security/RESULT.md#w-034-isolated-ingress-checks)
accepts each migration. Recheck eth0, podman1, the bridge subnet, host
publications and actual relay sources on rebuild or failover. IPv6 relay
is currently unpublished. Adding it needs verified source selection.
Preserve local output, direct internal traffic and the 8443 backend table.
Recover only the affected table from its admission snapshot.

For SMTP acceptance, compare actual source addresses with the seven
remote entries, including after proxy role movement. Verify the local
host and Munin loopback separately. Require a greeting and clean QUIT
for reachability, then correlate authorized relay submission and expected
destination receipts separately. Preserve explicit Mailgun routing,
cron, SMART, package and Pi-hole reporting. Check Kuma TCP monitoring.
Deny unlisted LAN, direct bridge and unpublished IPv6 paths. Stop on
unexplained traffic or lost reporting, restore only the SMTP table and
repeat the checks. HTTP migration has its own evidence and schedule.

## NTP credential handoff

For an approved first installation only, run
`python3 -IB apprise-api/scripts/stage_fleet_credentials.py --issue-ntp`
from the Notification root with exclusive access to the sender project.
Both names must be absent. This writes to the protected store only.
On interruption reconcile the names and custody before any further action.
Never rerun after issuance or use this path for rotation.

W-018 uses [paired admission](../scripts/pair_sender.py) with ntp51 then
ntp50. The existing sender project owns NTP_RELEASE_51_PASSWORD and
NTP_RELEASE_50_PASSWORD. Require distinct 48-character values from the
approved first issuance. Compare against the matching protected host file
over pinned SSH. Only the verifier enters the paired controller.
Review each host separately. While the Caddy stream is inactive with no
selected scope, the host-only ready, deposit and check operations can run
before selecting the paired proxy operation. Require the installed checker
and unit to have no reference to the new credential at deposit. Use
`ready` for admission, then
`pair_sender.py deposit OUTER_DIGEST CODE_DIGEST ntp51` with the reviewed
operation identities. Supply ntp50 for the second host. This checks the
host, current boot and idle checker before creating the sender file once.
Run `check` after each deposit. For `stage`, bind the current outer runner
and coordinator to each selected proxy scope and repeat `check`. An
inactive stream never permits verifier installation. On a lost reply,
inspect the target and use `check` only. Stop on partial staging.
Never regenerate a missing half or reuse the other host's credential.
Do not activate either sender until the replacement route passes on both
proxies and the VIP. Proposed accounts carry no staging authority.

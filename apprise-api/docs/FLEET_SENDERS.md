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

   The checker reports overlapping sources because a source alone cannot
   select one verifier on a shared host. Review such workloads together
   with Caddy before onboarding. Avoid wider subnets or shared passwords.

2. **Stage one credential.** Obtain staging authority. Complete both
   nonmutating edge preflights before sender creation. Recheck immediately
   before installation. Use the existing private handoff to give the sender
   its password and each proxy only the matching bcrypt verifier. Verify
   both bindings privately before recording `staged`. Keep secrets and
   verifier values out of Git, arguments, logs and incident records.
   The weekly credential operation is weekly-only. Extend the existing owner
   procedure for another account before use.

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

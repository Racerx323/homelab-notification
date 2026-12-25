# Supervision delivery and acknowledgement

Check [W-022 readiness and authorization](../changes/2026-12-19-fleet-notification-security/WORK.md) before use. Use Python 3 with
`cryptography` providing Ed25519 and raw public key serialization
(locally checked with 41.0.7). Run
`python3 -m unittest discover -s supervision` from the repository root.
This checks signatures without sending. The sibling Monitoring checkout
owns incident timing and the joint rehearsal.

## Operational incident authorization

During the original operational review, Aaron may explicitly authorize
automated critical alerts for that operation. The standing policy alone
authorizes no delivery. Present the actual destinations and downstream
recipients privately, event list, message format, expiry, one-attempt
limit and stop conditions together. Verify the configured recipients
before admission. Stop on route drift. A configuration ID alone cannot
detect a changed downstream subscriber.

Use [delivery.py](delivery.py) to validate a private canonical
`encode(grant)` record. Keep the operator decision with it. The trusted
admission owner supplies the reviewed record to [Monitoring](../../homelab-monitoring-observability/supervision/README.md#independent-alert-handoff).

| Field | Approved scope |
| --- | --- |
| `kind` | `incident-v1` |
| `operation`, `incident` | Exact identifiers for one run |
| `start`, `expires` | Integer UTC seconds, inclusive start and exclusive expiry |
| `events` | Explicit nonempty subset of `CRITICAL_EVENTS`. Check all required pilot failures are covered before launch. |
| `targets` | Primary for solo, primary and backup for paired. Each binds role, actor, Apprise API route, HTTPS host, port and configuration key. Verify independence for paired use. |

Only the fixed critical attendance message is eligible. It contains
operation and incident identifiers, approved reason, role, phase, severity,
action, event, detection, progress and deadline times, applicable escalation
times and the existing actor, route and challenge envelope. No free text,
attachments or arbitrary fields. Preserve the request for reply verification.

One private attempt directory per operation retains exclusive claims by
role and reason. A new challenge cannot repeat an attempt. Reconcile
unknown results privately. No automatic retry or fallback to another
destination. Keep exact approval for tests, nonengineering reminders, informational
messages, Mailrise and every other send outside this scope.

## Fleet transport and recovery

W-022 follows Nautobot W-015. Before arming, verify the exact primary
target `https://apprise.local.theama.co/notify/apprise`, current recipients
and [service credential](../../homelab-monitoring-observability/supervision/README.md#independent-alert-handoff)
on the dispatcher. Only this target receives the Monitoring Basic header.
An independently approved backup on another host retains its own HTTPS
route without this credential. Verify its own access and independence
before paired use. Never redirect or retry the fleet POST.

The dispatcher persists the attempt before transport. HTTP 200 records
fleet API acceptance only. Missing credentials, rejected authentication
or TLS errors require immediate failure handling. After interruption or
a lost reply keep the claim and reconcile the operation, role, reason and
challenge against the private record and signed responses. Do not issue a
new challenge to retry. Continue independent recovery and escalation on
schedule. Never pause active supervision for rotation. Between operations
replace only the affected credential and both verifiers, verify denial of
the retired password and preserve all claims and reply keys.

## Prepare an exact send

Use [delivery.py](delivery.py) from a trusted dispatcher with an owner-only
evidence directory outside Git. For paired runs provision separate primary and backup
actors and pinned Ed25519 public keys privately. Map each role to one
reviewed destination. Check actual downstream recipients, trust chains,
dependencies and fallback availability. [Mailrise](../apprise-api/docs/ROOTLESS.md)
can relay through Apprise API. For paired staffing, verify that the
backup route survives loss of the primary backend.

1. Call `prepare(alert, actor, route)` with the Monitoring alert and either
   `apprise-api` or `mailrise`. Preview the exact message, destination and
   dependencies privately. Each target includes host, port, actor, role and
   route. Apprise requires a private configuration key and verified HTTPS.
   Mailrise requires sender, recipient and verified STARTTLS. Do not use a
   plaintext fallback. Verify backend access restrictions separately.
2. Confirm authority for the send. Required engineering tests have standing
   authorization. Incident activation still needs its own approval. Retain the reviewed
   `encode([request, target])` privately and pass those bytes as
   `approved` to `send_once(directory, request, target, approved=...)`.
   This comparison detects drift. The caller owns authorization. Keep
   addresses, keys, errors and raw evidence private. An attempt consumes
   its challenge even on interruption. Reconcile unknown outcomes before
   any new attempt. Immediately report known failures to Monitoring.
3. For a qualified solo session use [timer-host attendance](../../homelab-monitoring-observability/supervision/README.md#solo-attendance).
   The challenge matches the alert. The authenticated login identifies
   the operator. One explicit confirmation records both decisions. Do
   not infer receipt from an API response, a channel reaction or login.
   Keep the signed procedure until the replacement passes qualification.
4. For signed replies the recipient signs `encode(dict(request=request, status=status))`
   using the assigned key. Separate `received` from explicit `ack`.
   Supply the raw signature to `record_reply(directory, challenge, roster,
   status, signature)`. The trusted roster maps each role to an actor and
   raw public key. Forward the verified event to Monitoring immediately.
   Retain the first proof and reconcile any interrupted handoff from that
   record. Ignore duplicates. Invalid signatures cannot stop escalation.

Before live use, prove the recipient can retrieve the alert and
confirm receipt and attendance securely. For paired runs verify confirmed backup receipt within 60
seconds of escalation and first receipt within three minutes of observer
loss. Include scheduler and transport delay. Neither SMTP acceptance nor
an API response proves receipt or attendance. Defer launch on missing proof.

## Single-operator pilot

Use the operator-confirmed Apprise API configuration ID `apprise` for
simultaneous Pushover, Discord and Mailgun email delivery. Review the
[Apprise payload](delivery.py) template for scoped incidents and the
exact payload for other sends. Critical alerts use
`failure` and informational events use `info`. All three reach one
operator through a shared service. Never register the same operator as
both responders. For a signed solo reply use only the primary roster entry
and pass `staffing="solo"` to `record_reply` from trusted admission state.
Keep paired mode for human-dependent recovery. Apprise is a single point
of failure for all three channels and scheduled reminders. Mailrise cannot
cover a shared Apprise outage. Aaron accepts this infrastructure risk
for solo operation. No second route is required. Keep the existing
delivery limits and record any missed receipt. If delivery fails,
[Monitoring](../../homelab-monitoring-observability/supervision/README.md#w-021-placement-candidates)
must retain the incident and hold. Recovery must proceed independently.

## Timed operator check-ins

Aaron authorized one-time Codex engineering reminders under the
[global policy](../../personal-codex-skills/templates/engineering-methodology.md#scheduled-check-ins-and-reminder-lifecycle).
This includes inventory, creation, scheduled delivery, verification,
rescheduling and retirement without another prompt. Use only the existing
`apprise` configuration for Aaron's Pushover, Discord and Mailgun email.
Exclude custom URLs, tags, templates, attachments, other recipients,
recurring schedules and unrelated, disputed or edited records.
[Required test sends](../../personal-codex-skills/templates/engineering-methodology.md#required-test-sends)
have their own standing authorization. They do not activate incident response.

Use the established host-key-pinned SSH connection to svmf. Verify
J1-SVMF and bind its boot for the operation. Run the HTTP client on svmf,
confined to 127.0.0.1 port 8000 with proxies disabled and no redirects.
This private path is limited to these reminders. Never expose reminder
administration through the public edge or use cleartext across the LAN.
Keep other transport requirements and send approvals intact.

Use the [pinned Parent inventory](../../homelab-monitoring-observability/netdata/ansible/svmf.ini)
for the SSH account and address. Select the workstation's existing approved
identity and require strict host-key checking. If a short alias lacks a
pin, use the inventory target and confirm J1-SVMF. Never enroll a new key
from a failed attempt. Request JSON explicitly with `Accept: application/json`.

1. Check the owning ledger, retention and operator availability. Use
   [checkin.py](checkin.py) with Python 3.11+ and a future instant with
   an explicit offset. The helper converts to America/Chicago before
   moving routine overnight requests to 07:15 local. Use `--urgent-reason`
   only for a documented lost observation or intervention deadline after
   arranging coverage. Check that the resulting time meets the deadline.
   Keep the reason in the owner record. Do not include secrets in the step.
2. Verify current destinations privately. With `X-Apprise-Config-ID: apprise`
   require stateful mode, persistent storage, no degradation and both
   `reminders_enabled` and `scheduler_running` on `GET /status`.
   Read `GET /reminder/apprise/limits` and the full list. Reconcile used
   slots and exclude duplicate IDs or check-ins. Stop on drift or failure.
3. Submit the reviewed JSON once to `POST /reminder/apprise`. Compare the
   returned ID and full saved definition against the preview. Verify enabled
   state and the exact next UTC epoch in the list and the bounded
   `GET /reminder/apprise?start=FROM&end=TO` result. Save the private receipt
   below. After uncertain submission reconcile by ID without replay.
4. For rescheduling, verify the replacement first when its ID differs.
   Immediately reread the old definition. Require [pending](cleanup.py)
   to match its private receipt and confirm the action is superseded or
   cancelled. Delete only that ID via `DELETE /reminder/apprise/{ID}`.
   Verify absence, capacity and the surviving occurrence. On conflict,
   failed replacement, insufficient capacity or missing proof, preserve
   existing records, report any duplicate risk and hand off manually.
5. Record event time, local resume time, approval scope and outcome in the
   owner ledger. Scheduling does not prove receipt or wake Codex. Keep
   supervision and mandatory recovery independent.

Example for a retained review, using an illustrative future date.

```bash
python3 supervision/checkin.py Netdata W-051 2027-01-12T07:15-06:00 "Review retained backup coverage"
```

For routine check-ins use [Discord history](../discord/README.md) first.
Compare the post time, project and check-in markers to the private
receipt and scheduler history. A unique matching post and a successful
single run of the unchanged definition establish routine delivery for
cleanup. Record that evidence and close the check-in without asking
Aaron to confirm it again. Preserve uncertain records if the channel is
unavailable, markers are ambiguous, another reminder could match or the
scheduler reports failure. Resolve gaps before retirement.

Channel delivery does not establish that Aaron read the message, other
destinations succeeded, a task ran, a console is staffed or an incident
was acknowledged. Keep all safety and response requirements intact.

## Retire completed Codex reminders

The fleet configuration currently allows 100 definitions. A fired one-off
still occupies a slot. Use the creation and cleanup steps together for
each new check-in. Review capacity before scheduling and retire the
completed reminder when the check-in is reconciled. A full configuration
requires a handoff until space is available.

1. Use [checkin.py](checkin.py) for the `Codex check-in |` name and stable
   ID. Verify the ID is unused before creation. Privately retain the exact
   initial readback and approved inputs after confirming new creation.
   Never claim an existing reminder on an ID collision or ambiguous reply.
2. Keep an owner-private JSON receipt outside Git with `config` set to
   `apprise`, the original `project`, `action` and `step`, the original
   readback reminder object under `created` and `closed` initially false.
   Set it true only after recording receipt and closing that check-in.
   Retain failure evidence. Keep the record after deletion.
3. With read authority get the full current reminder list and limits
   for this configuration from `GET /reminder/apprise` and
   `GET /reminder/apprise/limits`. Use a private JSON object containing
   `config` set to `apprise`, the `reminders` array, the `limits` object
   and the array of retained `receipts`. Preview privately with
   `python3 supervision/cleanup.py < "$private_snapshot"`.
4. Review the proposed IDs. Only unchanged, successfully executed one-offs
   with one run, no next occurrence and a matching closed receipt qualify.
   Names alone grant no ownership. Preserve other users' definitions,
   recurring, failed, pending, edited, paused and unknown entries.
5. Use standing authority only for eligible definitions. Re-read each candidate immediately before deletion.
   Stop on drift or concurrent editing. Use the exact ID endpoint above,
   verify absence and recheck capacity. Keep the decision and outcome in
   the owning change record. Never delete by prefix, age or quota pressure.

The earlier W-022 test predates these names. Review it manually against
the approved message, configuration, ID and execution time. If ownership
is uncertain, leave it in place. The preview has no network or delete code.

### Dispatcher credential access

Keep the source password root-owned, mode 0400. The dispatch service reads
only the systemd projection. A single-link regular file may be private to
the service user (0400 or 0600). For a root-owned root-group projection
with mode 0440, the Linux ACL must grant read only to root and the named
service UID. Reject plain group access, extra readers and unavailable ACL
evidence. Check the installed reader in a network-disabled service with
the same LoadCredential setting before arming. Never print the result
of authorization or copy the secret to an operation directory.

A successful service invocation alone cannot prove submission. Check
the private attempt result, operator receipt and authenticated attendance
separately. Preserve consumed requests even if delivery failed locally.

### Supervision cutover sequence

Use [Monitoring pairing](../../homelab-monitoring-observability/supervision/README.md#inactive-supervision-pairing) first. Preserve the accepted weekly sender. Stage only the supervision account. After separate edge and dispatcher admission, require actual receipt on the approved channels and an authenticated response bound to the exact operation, incident and challenge. Record primary silence, invalid replies and escalation timing separately from API acceptance. A solo hold is not a second responder.

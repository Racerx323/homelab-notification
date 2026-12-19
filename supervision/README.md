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
destination. Keep exact approval for tests, reminders, informational
messages, Mailrise and every other send outside this scope.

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
2. Only after explicit send approval, retain the reviewed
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

Use a single reminder per project, action and check-in time. Prepare a
local preview from this checkout with Python 3.11+ and system time zones.
Replace the example time with the agreed future time and explicit offset.

```bash
python3 supervision/checkin.py ntp W-023 2027-01-12T18:00-06:00 "Review the observation and record the next decision"
```

1. Review the project, action, time in America/Chicago, UTC occurrence,
   exact text and current recipients privately. Keep secrets out of alerts.
   Record the check-in and preview status in the owning WORK.md.
2. Under authorized read access verify deployed support for
   [Apprise reminders](https://appriseit.com/api/endpoints/#reminders).
   Require stateful mode, persistent storage, `APPRISE_REMINDER_ENABLED=yes`
   and authenticated HTTPS. Check `GET /status` with
   `X-Apprise-Config-ID: apprise` for both `reminders_enabled` and
   `scheduler_running`. Missing support requires an explicit manual handoff.
3. Only after scheduling and send approval, submit the reviewed JSON to
   `POST /reminder/apprise`. Keep the ID private. Verify the returned ID
   and read back name, content, enabled state and time. Inspect
   `GET /reminder/apprise?start=FROM&end=TO` with epoch seconds for
   pending occurrences across projects. Confirm the intended occurrence.
   After a lost response reconcile by ID. An existing ID may retain old text.
4. For changes or early completion, verify ownership and scope before
   authorized cancellation via `DELETE /reminder/apprise/{ID}`. Verify
   removal before replacing. Record disposition in RESULT.md. A test
   endpoint sends immediately. Scheduling never proves delivery or wakes
   Codex. Keep mandatory checks and recovery independent.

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
5. Obtain explicit scope for deletion, preferably with scheduling approval
   for that same ID. Re-read each candidate immediately before deletion.
   Stop on drift or concurrent editing. Use the exact ID endpoint above,
   verify absence and recheck capacity. Keep the decision and outcome in
   the owning change record. Never delete by prefix, age or quota pressure.

The earlier W-022 test predates these names. Review it manually against
the approved message, configuration, ID and execution time. If ownership
is uncertain, leave it in place. The preview has no network or delete code.

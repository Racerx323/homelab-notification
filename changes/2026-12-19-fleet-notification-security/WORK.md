# Fleet notification security

## Current position

2026-12-19 CST. W-029 is ready for source review. W-015 and W-022 have no operational
acceptance. Legacy consumers remain in service. Retain signed replies,
the empty auth file and pending reminders. Publication and cutover held.

## Next action

W-029. Notification to inventory direct HTTP and Mailrise senders from
maintained sources, identify shared addresses and flag unknown usage for
separately approved observation.

## Standing limits and handoffs

Offline only. No incident, publication, cutover, host operation, send,
reboot, retry or cleanup is authorized. Keep W-021 and the NTP retry held.
Use the [plan](PLAN.md) for incoming dependencies and [results](RESULT.md)
for returned evidence. Preserve IDs from the [origin](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs).
Link proof back to each requesting owner for independent acceptance.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-015 | AC-001 | Blocked | Nautobot owns weekly client cutover after edge acceptance and separate approval. Verify fresh installation, authorized receipt, rejection and recovery. Return evidence to the security reviewer. |
| W-022 | AC-002 | In progress | [One-time reminder confirmed](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-live-reminder). [Route and reply decision](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-021-and-w-022-route-and-reply-decision). Use the [installed observer](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-inactive-replacement) and approved administrator model. [Isolated login passed](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-isolated-attendance-exercise). Second fleet sender. Monitoring, Notification and Caddy to review the existing runner, separate credential handoff and authenticated client offline. Preserve the registered weekly pair. After weekly acceptance and separate approval, qualify [delivery and escalation](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-incident-delivery-and-escalation-review). Retirement tracked in W-028. The SSH exception expired after this test. |
| W-026 | AC-003 | Blocked | Notification to verify [backend startup](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-backend-commissioned) after the next approved svmf reboot. Close on evidence of automatic guarded sidecar startup, healthy backend TLS and continued Apprise and Mailrise service. |
| W-027 | AC-003 | Blocked | Notification needs separate cleanup authority for the [empty svmf pull auth file](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-svmf-image-readback). Check the private receipt and ownership. Remove only the unchanged empty file if present. Stop on drift. Close on verified absence. |
| W-028 | AC-003 | Blocked | Notification needs separate inventory and retirement scope. Reconcile outstanding Codex reminders, including [the legacy test](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-reminder-retirement), against private receipts. Close on verified retirement or documented retention with a follow-up for each unresolved item. Preserve unrelated, pending and failed deliveries. |
| W-029 | AC-004 | Open | Notification owns the [consumer inventory](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#fleet-migration-tracking). Reconcile source and authorized usage evidence for ports 8000 and 8025, including rare jobs and internal dependencies. Close when every consumer has an owner, transport, evidence and migration or exception reference. Flag unknown use. |
| W-032 | AC-004 | Open | Notification to review Mailrise ingress security and the relay’s internal API path. Close on accepted protection or documented exceptions and evidence that existing SMTP clients and downstream delivery remain compatible. |
| W-033 | AC-004 | Open | Server configuration owners to inventory msmtp profiles and other SMTP clients. After W-032 defines compatible settings, migrate by client group. Verify fresh installs, existing mail routes and receipt or record explicit exceptions. |
| W-034 | AC-004 | Blocked | Notification to review ports 8000 and 8025 independently after W-029 and relevant consumer dispositions. Unknown use blocks restriction. Close with a decision per listener and evidence of continuity after any separately approved change. |

## Portfolio

```json
{
  "schema": 1,
  "project": "fleet-notification-security",
  "owner": "homelab-notification",
  "status": "in-progress",
  "last_reconciled": "2026-12-19",
  "next_action": "W-029",
  "blocked_by": [
    "W-015 edge acceptance before weekly cutover",
    "W-022 awaits weekly acceptance",
    "W-026 next approved backend reboot",
    "W-034 unknown consumers"
  ],
  "decisions": [
    "W-027 Aaron to authorize empty auth file cleanup separately",
    "W-028 Aaron to authorize reminder reconciliation separately"
  ],
  "reviews": []
}
```

# Fleet notification security

Notification owns the [fleet procedure](../../apprise-api/docs/FLEET_SENDERS.md).
Keep existing HTTP and SMTP consumers operating through migration.
Never silently fall back or replay a send. Reconcile uncertain delivery
before recovery. Use [standing authorization for required test sends](../../../personal-codex-skills/templates/engineering-methodology.md#required-test-sends).
Use [standing authority](../../../personal-codex-skills/templates/engineering-methodology.md#operational-authorization)
for necessary read-only checks across local and live systems. Keep AC-005
reminders and other operational effects within their own authority.

- AC-001. Nautobot weekly first. Require [Caddy W-015](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md)
  edge acceptance, verified client installation and confirmed delivery.
  Return transport evidence for methodology W-015 security review.
- AC-002. Monitoring second. Return independent dispatch, authenticated
  receipt and escalation evidence to [Monitoring W-021](../../../homelab-monitoring-observability/changes/2026-12-19-independent-operation-supervision/WORK.md) and
  [NTP W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md). Preserve signed replies, solo limits and the
  accepted shared Apprise outage risk. Notifications cannot replace recovery.
- AC-003. Verify backend persistence and separately reconcile temporary items.
- AC-004. Own the [AC-015 migration scope](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/PLAN.md#ac-015-fleet-notification-migration).
  Account for [NTP W-018](../../../homelab-ntp/changes/2026-12-09-source-upgrades/WORK.md), [Caddy W-030](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md) and
  [Nautobot W-031](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#operational-follow-ups) before listener decisions.
  Assess SMTP submission, local forwarding and provider delivery separately.
  Justify TLS and sender identity controls by exposure, sensitivity and
  attribution needs. Record limits and review triggers for retained paths.
  SMTP and remaining fleet migration do not block the NTP pilot.

- AC-005. Standing authority covers the bounded Codex engineering reminder
  lifecycle in [Supervision](../../supervision/README.md#timed-operator-check-ins).
  Preserve all other send and operational limits.

- AC-006. W-043 qualifies workstation access to historical Discord
  notifications for W-036. Bind one server and channel. Use Doppler
  and a dedicated bot. Prove read-only behavior, wrong-scope refusal,
  bounded historical retrieval, recovery and fresh Codex discovery.
  Preserve all other integrations, costs and send restrictions.

## W-044 Delivery uncertainty

AC-007. High priority. Notification owns the common decision about
whether another attempt is safe. Use the [case inventory](RESULT.md#w-044-delivery-evidence)
to distinguish pre-submission failure, local acceptance, partial delivery,
unknown outcome, destination evidence and human acknowledgement.
For each case identify what was attempted, which destinations are known
to have received it, what remains unknown and who can authorize recovery.

Accept when each owner demonstrates safe handling or records an explicit
approved exception. Cover timeout after submission, a failed state write,
restart and repeated events. Require no duplicate successful destination
on reconciliation, no silent loss of unresolved work and no automatic
resend on ambiguity. Preserve legitimate pre-submission retries, one-use
receipts, existing queues and independent escalation requirements.
Use offline evidence first. Production acceptance and any sends remain
separate. No common delivery service is presumed.

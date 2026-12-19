# Fleet notification security

Notification owns the [fleet procedure](../../apprise-api/docs/FLEET_SENDERS.md).
Keep existing HTTP and SMTP consumers operating through migration.
Never silently fall back or replay a send. Reconcile uncertain delivery
before recovery. Require separate authority for live checks and sends.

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
  SMTP and remaining fleet migration do not block the NTP pilot.

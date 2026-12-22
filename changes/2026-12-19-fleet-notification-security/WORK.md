# Fleet notification security

## Current position

2026-12-21 CST. W-036 verified routing and assignments. Six December 18 submissions returned HTTP 424 with partial provider delivery. W-035 passed offline shared-host checks. Nautobot W-015
remains first, followed by W-022 supervision and then Kuma. The Monitoring
accounts are proposed only. Installed services, current Caddy operations,
signed replies, the empty auth file and reminders remain unchanged.
[Caddy edge accepted](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-015-attended-edge-acceptance). Sender cutover remains held.

[W-044](#contact-evidence) consolidates delivery uncertainty. Monitoring
owns the separate contact integrity and rebuild findings.

[W-040 offline profiles](RESULT.md#w-040-offline-qualification) passed
local routing and recovery checks. No package additions proposed.
[Corrected package installed on pihole00](RESULT.md#w-040-standby-deployment).
The [standby delivery routes passed](RESULT.md#w-040-standby-routing-decision).
[Preferred qualification passed](RESULT.md#w-040-preferred-qualification).
[Preferred bundle verified](RESULT.md#w-040-preferred-release-review). [Preferred deployed and controlled routes passed](RESULT.md#w-040-preferred-deployment). The cold-start observation remains separate.

## Next action

W-040. Aaron to resume [preferred scheduled review](RESULT.md#december-22-preferred-review) December 22 at 08:15 CST. No console required.
Notification to correlate the next actual
package report and any natural cron diagnostic separately. No replay.
W-034. Server Configs to compare the installed reporter and consumers
with the [qualified Pi 4 candidates](RESULT.md#w-034-pi-4-offline-qualification)
before any rollout. Keep the shared aliases held pending that review.
W-044 reconciled the four historical cases. Verify unresolved sender behavior with W-036 through W-039.
W-039 recommends local SMTP retention pending contact integrity and
listener verification. Preserve both direct SMTP callers under W-034.
W-038 recommends retaining same-host delivery. Replay handling and
installed evidence remain open independently of W-034 listener restrictions.
W-037 confirmed installed HTTP delivery configuration and task drift.
Scripts can qualify the Windows migration offline before any cutover.
W-043 confirmed four Discord posts. W-036 needs egress correlation, external heartbeat settings and a credential-safe route decision. Do not replay partial sends.
W-042 can map image qualification and recovery independently.

## Standing limits and handoffs

W-043 permits workstation setup and scoped read-only Discord verification.
Required test sends follow the [standing authorization](PLAN.md#fleet-notification-security).
The approved W-028 reminder procedure remains separate. No incident, publication, cutover, host operation, send,
reboot, retry or cleanup is authorized outside that scope. Keep W-021 and the NTP retry held.
Use the [plan](PLAN.md) for incoming dependencies and [results](RESULT.md)
for returned evidence. Preserve IDs from the [origin](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs).
Link proof back to each requesting owner for independent acceptance.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-015 | AC-001 | Blocked | [Caddy edge accepted](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-015-attended-edge-acceptance). Both proxies and the dual-stack VIP returned 403. Nautobot owns weekly client cutover under separate approval. Verify fresh installation, authorized receipt, rejection and recovery. Return evidence to the security reviewer. |
| W-022 | AC-002 | In progress | [One-time reminder confirmed](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-live-reminder). [Route and reply decision](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-021-and-w-022-route-and-reply-decision). Use the [installed observer](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-inactive-replacement) and approved administrator model. [Isolated login passed](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-isolated-attendance-exercise). Second fleet sender. [Client qualification](RESULT.md#w-035-shared-host-qualification) covers the adapter only. Review runner and separate verifier handoff before staging. Preserve the registered weekly pair. After weekly acceptance and separate approval, qualify [delivery and escalation](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-incident-delivery-and-escalation-review). Retirement tracked in W-028. The SSH exception expired after this test. |
| W-026 | AC-003 | Blocked | Notification to verify [backend startup](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-backend-commissioned) after the next approved svmf reboot. Close on evidence of automatic guarded sidecar startup, healthy backend TLS and continued Apprise and Mailrise service. |
| W-027 | AC-003 | Blocked | Notification needs separate cleanup authority for the [empty svmf pull auth file](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-svmf-image-readback). Check the private receipt and ownership. Remove only the unchanged empty file if present. Stop on drift. Close on verified absence. |
| W-028 | AC-005 | In progress | [Standing reminders](RESULT.md#standing-reminders) verified. [W-040 retirement verified](RESULT.md#w-028-december-21-retirement). Check [December 22 delivery](RESULT.md#december-22-preferred-review) and retire eligible completed records. Keep the legacy test pending manual ownership review. |
| W-029 | AC-004 | In progress | [Offline findings](RESULT.md#w-029-consumer-inventory) recorded. Notification owns the [consumer inventory](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#fleet-migration-tracking). Reconcile source and authorized usage evidence for ports 8000 and 8025, including rare jobs and internal dependencies. Close when every consumer has an owner, transport, evidence and migration or exception reference. Flag unknown use. |
| W-032 | AC-004 | In progress | [Read-only assessment](RESULT.md#read-only-boundary-assessment) complete. Notification and Network to reconcile source controls, switch isolation and W-033 client needs before selecting changes. Close on accepted protection or documented exceptions and evidence that existing SMTP clients and downstream delivery remain compatible. |
| W-033 | AC-004 | In progress | [Client groups](RESULT.md#client-decisions) reviewed offline. [Both Pi-hole controlled routes passed](RESULT.md#w-040-preferred-deployment). Server Configs to reconcile effective per-user routes, source controls and overrides with W-029 and W-032. Migrate only after settings are qualified and separately approved. Verify fresh installs, existing mail routes and receipt or record explicit exceptions. |
| W-034 | AC-004 | Blocked | Notification to review ports 8000 and 8025 independently after W-029 and relevant consumer dispositions. Unknown use blocks restriction. High priority. Notification and Server Configs to confirm the [likely Pi 4 cron origin](RESULT.md#w-034-pi-4-attribution), apply the [offline qualification findings](RESULT.md#w-034-pi-4-offline-qualification) and verify delivery before narrowing port 8025. Close with a decision per listener and evidence of continuity after any separately approved change. [Caddy W-030](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-030-alert-dependencies) requires TCP 8000 from both proxies until independent outage delivery or an exception is accepted. [Readiness assessed](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-030-coordinated-readiness). [Revision 2 stopped before provisioning](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md#revision-2-admission). Confirm custody and recipient references with W-060 and await W-062 before another window. Notification to qualify the [reviewed sidecar transition and restoration](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#coordinated-review-package). Await Caddy W-061 disposition before restriction. W-060 and W-059 retain certificate coverage and queue recovery. |
| W-035 | AC-004 | Blocked | [Offline qualification](RESULT.md#w-035-shared-host-qualification) passed. After W-015 and W-022, Monitoring and Caddy need separately approved Kuma verifier staging, edge validation, confirmed delivery and timer recovery. |
| W-036 | AC-004 | In progress | [Read-only verification](RESULT.md#w-036-read-only-verification) complete. Use W-043 for existing channel evidence. Notification and Monitoring to reconcile six HTTP 424 responses, external grace and route security. Preserve direct checks until verified delivery or accepted exception. |
| W-037 | AC-004 | In progress | [Windows assessment](RESULT.md#w-037-windows-synchronization-assessment) complete. Scripts to reconcile endpoints and qualify queued, replay-safe authenticated delivery. Return receipt or accepted exception. |
| W-038 | AC-004 | In progress | [Assessment complete](RESULT.md#w-038-svmf-container-update-sender). Notification to qualify replay protection, verify effective local routing and reconcile existing receipt evidence before exception acceptance. |
| W-039 | AC-004 | In progress | [Local SMTP assessment](RESULT.md#w-039-munin-and-ntpviz-local-smtp) complete. Munin to verify effective contact binding and rebuild continuity. Notification to reconcile isolation and receipt or an explicit exception. |
| W-040 | AC-004 | In progress | Server Configs owns [Pi-hole enrollment](RESULT.md#w-040-pi-hole-enrollment-assessment). [Offline qualification](RESULT.md#w-040-offline-qualification) complete. [Host checks](RESULT.md#w-040-installed-profile-verification) found a guard dependency. W-008 cleared standby accounting. [Standby installed](RESULT.md#w-040-standby-deployment), [scheduled review complete](RESULT.md#w-040-december-21-review), [direct test passed](RESULT.md#w-040-controlled-needrestart-report), [standby routing accepted](RESULT.md#w-040-standby-routing-decision). [Preferred transaction and recovery passed offline](RESULT.md#w-040-preferred-qualification). [Bundle reviewed](RESULT.md#w-040-preferred-release-review). [Preferred installed and controlled routes accepted](RESULT.md#w-040-preferred-deployment). Verify scheduled pickup December 22 and return to W-033. |
| W-041 | AC-004 | Resolved | Storage [retired the Pi 4 SelfTest mail](RESULT.md#w-041-pilot-mail-retirement). Check natural events and revalidate on hook upgrade or disk replacement. Preserve other warnings and monitoring. |
| W-042 | AC-001 | In progress | [Nautobot assessment](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#w-042-application-update-assessment) complete. Per-choice alerts passed offline checks. Nautobot owns release qualification, approval, deployment and rehearsed recovery. W-015 owns transport. |
| W-043 | AC-006 | Complete | Notification owns the [Discord evidence adapter](RESULT.md#w-043-discord-evidence). Qualified recent and historical reads under two limited exceptions. Returned four channel matches to W-036. |
| W-044 | AC-007 | In progress | High. Notification reconciled [four cases](RESULT.md#w-044-delivery-evidence). Verify [safe recovery decisions](PLAN.md#w-044-delivery-uncertainty) with each owner. |

## Contact evidence

W-036 through W-039 retain their service obligations. W-043 supplies
channel evidence. W-044 owns the [shared recovery decisions](RESULT.md#w-044-delivery-evidence), also applied by [Caddy W-059](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md#tasks-and-findings).
[Monitoring W-045 and W-046](../../../homelab-monitoring-observability/changes/2026-12-20-munin-contact-assurance/WORK.md)
return contact integrity and rebuild evidence to W-039 before those
criteria close. W-034 retains listener ownership. None blocks W-040
offline qualification or changes W-015 sequencing.

## Portfolio

```json
{
  "schema": 1,
  "project": "fleet-notification-security",
  "owner": "homelab-notification",
  "status": "in-progress",
  "last_reconciled": "2026-12-21",
  "next_action": "W-040",
  "blocked_by": [
    "W-015 edge accepted, weekly client cutover requires separate approval",
    "W-022 awaits weekly acceptance",
    "W-035 Kuma cutover follows W-022",
    "W-026 next approved backend reboot",
    "W-034 unknown consumers"
  ],
  "decisions": [
    "W-027 Aaron to authorize empty auth file cleanup separately"
  ],
  "reviews": [
    {
      "task": "W-040",
      "due": "2026-12-22",
      "kind": "review",
      "resume": "2026-12-22T08:15-06:00",
      "reminder": "verified",
      "owner": "Aaron",
      "step": "Resume preferred Pi-hole scheduled mail review. No console required.",
      "evidence": "Webmin, cron, guard, relay and destination records. Review promptly if missed. Reconcile W-028.",
      "deadline": null
    }
  ]
}
```

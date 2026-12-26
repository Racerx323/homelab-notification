# Fleet notification security

## Current position

December 25 evening. [W-045 proxy candidate](RESULT.md#w-045-edge-registration) registered. No DNS or sender cutover.

December 25 evening. [Apprise renewal passed](RESULT.md#sidecar-renewal). W-029 verified both NTP host deposits. Keep both listeners.

December 25 evening. [Eight SMTP sources and both Kuma monitors verified](RESULT.md#december-25-caller-and-access-evidence). Keep both listeners.

December 25 evening. [W-034 filters passed in isolation](RESULT.md#w-034-isolated-ingress-checks). Keep both live listeners unchanged.

December 25 evening. W-029 [issued both NTP credentials](RESULT.md#w-029-first-issuance). Both host files subsequently passed readback.

December 25 evening. W-045. [Dual-stack Default LAN HTTPS and DNS](RESULT.md#w-045-default-lan)
passed isolated checks. Verify real source isolation, both proxy nodes
and Android on both families before migration.
Aaron controls optional login in Apprise. No phone credential is pending.

Earlier on December 25. [Mobile qualification passed](RESULT.md#december-25-evening-admission-review) in isolation. Both listener holds remain.

December 25. [Both scheduled receipts confirmed, both listeners still exposed on IPv4](RESULT.md#december-25-listener-and-receipt-review).

December 25. [Kuma subjects passed](RESULT.md#w-036-subject-verification).
[W-039 delivery confirmed](RESULT.md#w-039-confirmed-delivery). [Munin routing passed](RESULT.md#w-039-replacement-activation).

December 24. [Full mobile management](RESULT.md#w-045-full-management-qualification)
covers current and future configurations. Aaron initially selected [local Wi-Fi only](RESULT.md#w-045-network-decision). The backend observed the phone. Verify both proxy layers, private DNS and trusted TLS before migration.

December 24. [Windows hardening and sender custody](RESULT.md#windows-hardening-and-credential-custody). [Caddy activation passed](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-067-fleet-activation). [Clients migrated](RESULT.md#december-24-client-cutover). See the [December 25 scheduled reviews](RESULT.md#december-25-scheduled-reviews).

December 24. [Kuma weekly delivery verified](RESULT.md#w-035-checker-activation). [Fleet mail checks](RESULT.md#w-029-fleet-mail-cross-check) cover eight hosts. [Application checks and sender qualification](RESULT.md#december-24-application-checks) advanced. Application coverage remains open.

December 22. [W-022 solo delivery qualified](RESULT.md#w-022-solo-delivery-qualification). Test grants retired. No production incident authority remains.
Reassess delivery for a changed route, responder or escalation policy.
W-028 retired the three December 25 check-ins and verified Netdata W-059.

December 22. [svmf recovered manually after the approved reboot](RESULT.md#svmf-reboot-and-recovery). [Automatic startup passed on the second reboot](RESULT.md#december-22-automatic-backend-return). W-027 is complete. January 4 scheduler readback passed.

December 22. [Preferred jobs reviewed](RESULT.md#december-22-scheduled-review). Controlled acceptance stands. [Weekly sender accepted](RESULT.md#december-22-weekly-acceptance).

2026-12-21 CST. W-036 verified routing and assignments. Six December 18 submissions returned HTTP 424 with partial provider delivery. W-035 passed offline shared-host checks. The December 22 returns above supersede the earlier weekly and supervision prerequisites. See the December 24 checker activation below.
[Caddy edge accepted](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-015-attended-edge-acceptance). W-036 subsequently verified the migrated bindings.

[W-044](#contact-evidence) consolidates delivery uncertainty. Monitoring
owns the separate contact integrity and rebuild findings.

[W-040 offline profiles](RESULT.md#w-040-offline-qualification) passed
local routing and recovery checks. No package additions proposed.
[Corrected package installed on pihole00](RESULT.md#w-040-standby-deployment).
The [standby delivery routes passed](RESULT.md#w-040-standby-routing-decision).
[Preferred qualification passed](RESULT.md#w-040-preferred-qualification).
[Preferred bundle verified](RESULT.md#w-040-preferred-release-review). [Preferred deployed and controlled routes passed](RESULT.md#w-040-preferred-deployment). The cold-start observation remains separate.

## Next action

W-045. [Isolated forwarding passed](RESULT.md#w-045-composed-handoff). The [phone credential proposal](RESULT.md#w-045-credential-and-dns-handoff) is superseded. Verify both IP families and Default LAN isolation including routed and translated sources. Qualify both backend credentials and the edge before DNS publication. Verify the phone through both proxies.
Qualify internal DNS, TLS and full management from wired and Wi-Fi Default LAN clients before retiring HTTP.

W-029. [Eight defaults verified](RESULT.md#december-25-caller-reconciliation-and-separate-restrictions). [Current bridge identities checked](RESULT.md#evening-caller-and-handoff-checks). Verify the Kuma status replacement and correlate rare callers with natural events. W-034 has separate HTTP and SMTP proposals.

W-035. [Authenticated delivery and timer recovery passed](RESULT.md#w-035-checker-activation).
Aaron to review the first scheduled run December 28 at 10:15 CST.
W-040 still awaits natural report evidence.

W-034. [Guarded Pi 4 schedule installed](RESULT.md#w-034-guarded-pi-4-schedule).
[December 25 scan and Discord evidence](RESULT.md#december-25-scheduled-reviews) passed.

Preserve aliases and both listeners pending the separate caller decisions.
W-044 reconciled the four historical cases. Check W-038 at its scheduled run and retain W-039 isolation work.
W-039. Preserve the confirmed Munin loopback route. Prove allowed and denied SMTP paths with W-034 before restriction.
W-038 [installed and read back](RESULT.md#w-038-sender-installation). Include the natural run in the December 28 W-035 review.
W-037 closed. Keep the Windows DHCP drift check. No replay.

W-036. [Subjects verified](RESULT.md#w-036-subject-verification). Preserve the namespace and existing assignments.
W-042. Use the Nautobot recovery sequence after release selection.
W-029. [Both NTP handoffs passed](RESULT.md#evening-caller-and-handoff-checks) locally. Check the next attributable SMTP event and coordinate inactive pairing with W-018.

## Standing limits and handoffs

W-043 permits workstation setup and scoped read-only Discord verification.
Required test sends follow the [standing authorization](PLAN.md#fleet-notification-security).
The approved W-028 reminder procedure remains separate. No incident, publication, cutover, host operation, send,
reboot, retry or cleanup is authorized outside that scope. Keep W-021 activation and the NTP retry held.
Use the [plan](PLAN.md) for incoming dependencies and [results](RESULT.md)
for returned evidence. Preserve IDs from the [origin](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs).
Link proof back to each requesting owner for independent acceptance.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-015 | AC-001 | Resolved | [Weekly HTTPS accepted](RESULT.md#december-22-weekly-acceptance). Preserve the verified timer and history. W-031 remains separate. |
| W-022 | AC-002 | Resolved | [Solo delivery, attendance and silence verified](RESULT.md#w-022-solo-delivery-qualification). Evidence returned to W-021 and W-023. Preserve shared delivery risk and independent recovery requirements. |
| W-026 | AC-003 | Resolved | [Initial startup failed](RESULT.md#svmf-reboot-and-recovery). [Automatic guarded return passed](RESULT.md#december-22-automatic-backend-return). Retain the local tag and immutable service pin. |
| W-027 | AC-003 | Resolved | [Verified removal](RESULT.md#svmf-reboot-and-recovery) before reboot and absence after recovery. |
| W-028 | AC-005 | In progress | [Standing reminders](RESULT.md#standing-reminders) verified. [W-040 retirement verified](RESULT.md#w-028-december-21-retirement). [December 22 reminder retired](RESULT.md#w-028-preferred-retirement). The temporary W-008 recovery check-in was verified and retired on early restoration. All seven other definitions remained. The older test was absent. Its disposition is unknown. Review ownership only if it reappears. |
| W-029 | AC-004 | In progress | [Source inventory](RESULT.md#w-029-consumer-inventory) and [eight host mail checks](RESULT.md#w-029-fleet-mail-cross-check) recorded. Use the confirmed NTP aliases. The direct .51 entry remains stale. Notification owns the [consumer inventory](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#fleet-migration-tracking). Reconcile source and authorized usage evidence for ports 8000 and 8025, including rare jobs and internal dependencies. Close when every consumer has an owner, transport, evidence and migration or exception reference. W-045 owns Android. Check [historical bridge use](RESULT.md#w-029-caller-follow-up). Return separate HTTP and SMTP migration evidence to W-034. |
| W-032 | AC-004 | In progress | [Read-only assessment](RESULT.md#read-only-boundary-assessment) complete. Notification and Network to reconcile source controls, switch isolation and W-033 client needs before selecting changes. Close on accepted protection or documented exceptions and evidence that existing SMTP clients and downstream delivery remain compatible. |
| W-033 | AC-004 | In progress | [Client groups](RESULT.md#client-decisions) reviewed offline. [Both Pi-hole controlled routes passed](RESULT.md#w-040-preferred-deployment). Server Configs to reconcile effective per-user routes, source controls and overrides with W-029 and W-032. Migrate only after settings are qualified and separately approved. Verify fresh installs, existing mail routes and receipt or record explicit exceptions. |
| W-034 | AC-004 | Blocked | High. [Listener decisions](RESULT.md#w-034-listener-review) require W-029 consumer dispositions. [Pi 4 schedule verified](RESULT.md#december-25-scheduled-reviews). No alias change or replay. Aaron approved separate decisions after migration for HTTP 8000 and SMTP 8025. Require negative access, continuity and recovery checks per listener. No restriction yet. |
| W-035 | AC-004 | In progress | [Offline qualification](RESULT.md#w-035-shared-host-qualification) passed. W-015 and W-022 passed. Inactive pairing passed. [Checker activated](RESULT.md#w-035-checker-activation). Verify its first scheduled result. Apply [active-monitoring W-005](../../../homelab-monitoring-observability/changes/2026-11-23-uptime-kuma-active-monitoring/WORK.md) if an alert route changes. |
| W-036 | AC-004 | In progress | [Subject regression](RESULT.md#december-25-kuma-subjects). [Subjects confirmed](RESULT.md#w-036-subject-verification). [Kuma migrated](RESULT.md#december-24-client-cutover). Monitoring owns the replacement check. Preserve earlier partial results. |
| W-037 | AC-004 | Resolved | [Windows migrated](RESULT.md#december-24-client-cutover). [Scheduled delivery confirmed](RESULT.md#december-25-listener-and-receipt-review). Check source drift after address changes. |
| W-038 | AC-004 | In progress | [Assessment complete](RESULT.md#w-038-svmf-container-update-sender). [Installed](RESULT.md#w-038-sender-installation). Verify scheduled outcome and any due receipt before accepting the local exception. |
| W-039 | AC-004 | In progress | [Local SMTP assessment](RESULT.md#w-039-munin-and-ntpviz-local-smtp) complete. [Live binding passed once](../../../homelab-monitoring-observability/changes/2026-12-20-munin-contact-assurance/RESULT.md#w-045-december-24-check). [Scheduled detection passed](../../../homelab-monitoring-observability/changes/2026-12-20-munin-contact-assurance/RESULT.md#private-monitor-29). W-046 returned isolated rebuild proof. [Both .50 receipts confirmed](RESULT.md#w-039-confirmed-delivery). Reconcile listener isolation or an explicit exception separately. |
| W-040 | AC-004 | In progress | Server Configs owns [Pi-hole enrollment](RESULT.md#w-040-pi-hole-enrollment-assessment). [Offline qualification](RESULT.md#w-040-offline-qualification) complete. [Host checks](RESULT.md#w-040-installed-profile-verification) found a guard dependency. W-008 cleared standby accounting. [Standby installed](RESULT.md#w-040-standby-deployment), [scheduled review complete](RESULT.md#w-040-december-21-review), [direct test passed](RESULT.md#w-040-controlled-needrestart-report), [standby routing accepted](RESULT.md#w-040-standby-routing-decision). [Preferred transaction and recovery passed offline](RESULT.md#w-040-preferred-qualification). [Bundle reviewed](RESULT.md#w-040-preferred-release-review). [Preferred installed and controlled routes accepted](RESULT.md#w-040-preferred-deployment). [Scheduled review returned to W-033](RESULT.md#december-22-scheduled-review). Await attributable natural reports. |
| W-041 | AC-004 | Resolved | Storage [retired the Pi 4 SelfTest mail](RESULT.md#w-041-pilot-mail-retirement). Check natural events and revalidate on hook upgrade or disk replacement. Preserve other warnings and monitoring. |
| W-042 | AC-001 | In progress | [Nautobot assessment](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#w-042-application-update-assessment) complete. Per-choice alerts passed offline checks. Nautobot owns release qualification, approval, deployment and rehearsed recovery. W-015 owns transport. |
| W-043 | AC-006 | Complete | Notification owns the [Discord evidence adapter](RESULT.md#w-043-discord-evidence). Qualified recent and historical reads under two limited exceptions. Returned four channel matches to W-036. |
| W-044 | AC-007 | In progress | High. Notification reconciled [four cases](RESULT.md#w-044-delivery-evidence). Verify [safe recovery decisions](PLAN.md#w-044-delivery-uncertainty) with each owner. |
| W-045 | AC-004 | In progress | Notification and Aaron, high. [Android HTTP access](RESULT.md#w-045-android-access) blocks W-034 HTTP retirement. Qualify [full administration](RESULT.md#w-045-full-management-qualification) over HTTPS from VLAN 1 only, normal sends and scheduling. Return evidence to W-029 and W-034. |

## Contact evidence

W-036 through W-039 retain their service obligations. W-043 supplies
channel evidence. W-044 owns the [shared recovery decisions](RESULT.md#w-044-delivery-evidence), also applied by [Caddy W-059](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md#tasks-and-findings).
[Monitoring W-045 and W-046](../../../homelab-monitoring-observability/changes/2026-12-20-munin-contact-assurance/WORK.md)
returned contact integrity and rebuild evidence to W-039. W-034 retains listener ownership. None blocks W-040
offline qualification or changes W-015 sequencing.

### W-035 sender separation

Aaron requested the migration. Monitoring owns separate sender creation.
The earlier test covers the supervision account only. Exercise the real
sender helper in private scratch with both identities and refuse reuse
or replacement. Stop at the verifier handoff. Caddy owns paired admission,
edge selection and reversal before Monitoring changes the timer.

### December 24 replay checks

W-037 and W-038. Prior tests preserve success state on failure but cannot
exclude a duplicate after a lost reply. Exercise the real senders against
their existing isolated doubles. Stop after checking exclusion, partial
response, transport uncertainty, interrupted state and safe recovery.
Require separate production identity and receipt evidence.

### December 24 remaining sender qualification

W-036 and W-037. The original three-account fixture cannot check a
fourth host binding or distinguish the two Kuma identities. Extend the
isolated route test with a synthetic Windows source and dashboard
identity. The proxy test cannot establish the installed webhook payload.
Exercise that provider with synthetic credentials and an intercepted
request, covering both transitions, JSON quoting and a partial response.
Stop before a real message or dashboard change.

## Portfolio

```json
{
  "schema": 1,
  "project": "fleet-notification-security",
  "owner": "homelab-notification",
  "status": "in-progress",
  "last_reconciled": "2026-12-25",
  "next_action": "W-029",
  "blocked_by": [
    "W-034 HTTP retirement needs W-045 Android administration over Default LAN HTTPS and complete caller coverage. SMTP separately needs W-039 route and continuity evidence."
  ],
  "decisions": [],
  "reviews": [
  {
    "task": "W-035",
    "due": "2026-12-28",
    "kind": "review",
    "resume": "2026-12-28T10:15-06:00",
    "reminder": "verified",
    "owner": "Aaron",
    "step": "Resume Codex for Kuma W-035 and the W-038 sender run. No console needed.",
    "evidence": "Check each journal, pending state and timer promptly if missed. Verify any due receipts. If W-038 is active, follow to completion within its one-hour service limit. No replay.",
    "deadline": null
  }
]
}
```

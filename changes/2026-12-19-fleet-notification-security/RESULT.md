# Fleet notification security evidence

2026-12-19 transfer review. Partial. [Backend commissioning](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-backend-commissioned)
and [inactive staging](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-015-attended-credential-staging)
do not prove client delivery. [Isolated attendance](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-isolated-attendance-exercise)
passed. Apply the [receipt and escalation criteria](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-incident-delivery-and-escalation-review).
The [inventory starting points](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#fleet-migration-tracking)
are source observations only. Keep sender secrets and raw receipts private.

## Standing reminders

December 20. Aaron accepted unique Discord evidence plus a successful
matching run for routine reminder cleanup. Follow the [check-in procedure](../../supervision/README.md#timed-operator-check-ins).
[Netdata W-053](../../../homelab-monitoring-observability/changes/2026-12-14-netdata/RESULT.md#w-053-corrected-day)
provided both records. No duplicate confirmation needed. Incident
acknowledgement, personal attendance and ambiguous results remain separate.

December 19. Aaron granted standing authority for Codex engineering
one-offs on the existing destinations and protected route. Six local
tests passed, including daylight saving, sleep boundaries, ownership
and changed records. The scheduler was healthy. The private list showed
one completed legacy test and one pending W-051. Verified the 07:15
replacement before cancelling the unchanged 03:05 definition. Confirmed
absence and verified all three future occurrences. Four of 100 slots
are occupied including the legacy test, which predates ownership receipts.
Preserve it for manual review. No test message or route change.

Notification holds the private definitions, creation results and readbacks
under Monitoring reference `w051-20261219.fvUz5htt`. Keep through the
last individual delivery review and retirement. Each owner reconciles
the check before marking its receipt closed.

| Owner | Reminder in America/Chicago | Receipt stem |
| --- | --- | --- |
| [Monitoring W-051](../../../homelab-monitoring-observability/changes/2026-12-14-netdata/WORK.md) | December 20, 2026 07:15 | morning |
| [NTP OBS-05](../../../homelab-ntp/ntpsec/docs/PRODUCTION-READINESS.md) | December 31, 2026 11:00 | leap |
| [Nautobot rotation](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#operational-follow-ups) | January 6, 2027 09:00 | rotate |

## W-029 consumer inventory

December 19, 2026. The offline inventory is complete. Keep both published
listeners available. Four maintained workloads name the direct HTTP
notification endpoint on svmf. A fifth Windows template takes a URL at
installation. Kuma dashboard routing needs separate confirmation. Neither
a source match nor a past successful delivery proves current use.

Reviewed tracked working files in eight sibling checkouts. Base revisions
were Notification 1352f42, Monitoring b0034e5, Server Configs 3cb5331,
NTP 36f4041, Scripts 64d8dd4, DNS 6f816ba, Network be2fefa and Docs
0781117. Searched code, templates, manifests, automation, examples, guides
and workflows for both ports, notification paths, Apprise, Mailrise,
SMTP, sendmail, mail commands, aliases and cron recipients. Traced shared
workers and indirect submissions. Used change records for context only.
No host, dashboard, private settings, traffic, scheduled job or recipient
checks. These are workload groups, not counts of running instances.

### HTTP producers and control paths

Follow the [fleet procedure](../../apprise-api/docs/FLEET_SENDERS.md).
Give each migrating workload its own identity. Check certificate and
hostname validation, credential storage, rejected requests, fresh installs,
delivery, duplicate suppression and recovery before removing an old route.
Keep the [registry](../../apprise-api/configs/fleet-senders.json) limited
to reviewed HTTPS identities. No onboarding in this assessment.

| Owner and work | Maintained evidence | Dependency and disposition |
| --- | --- | --- |
| Nautobot W-015 | [Weekly checker](../../../homelab-server-configs/Nautobot/ansible/scripts/check-releases.py) | HTTPS candidate on j2-svpi4mf, staged identity. First cutover awaits Caddy acceptance. Reconcile installed version and route before assuming direct traffic stopped. |
| Monitoring W-022 | [Incident delivery](../../supervision/delivery.py) and [route policy](../../supervision/README.md) | Proposed HTTPS from j2-svpi3bmf after weekly acceptance. Verify authenticated receipt, observer loss and escalation. The STARTTLS branch is a capability, not evidence of an active SMTP client or approved fallback. |
| Caddy and Keepalived [W-030](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md) | [Transport selection](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-030-transport-selection) | Keep direct TCP 8000 on both hosts. [Offline authentication passed](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#authenticated-backend). [Current sidecar verified](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-030-coordinated-readiness). No new verifier mount. Keep 8000 until worker migration and obtain [W-061 retirement or exception](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#legacy-retirement) before restriction. The [review package](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#coordinated-review-package) includes the current and proposed unit and policy. Notification owns native mount validation, enforcement after both edges and restoration before credential withdrawal. Caddy W-060 owns certificate alert independence and W-059 owns queue recovery. |
| Nautobot [W-031](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#operational-follow-ups) | [Recurring delivery](../../../homelab-server-configs/Nautobot/ansible/scripts/recurring_delivery.py) and [contract](../../../homelab-server-configs/Nautobot/manifests/recurring-protection.yaml) | Direct HTTP on j2-svpi4mf. Change the pinned schedule bundle validator and manifest together. Preserve unattended protection and recovery. Keep separate from the weekly identity. |
| NTP [W-018](../../../homelab-ntp/changes/2026-12-09-source-upgrades/WORK.md#w-018-secure-release-notifications) | [Release check](../../../homelab-ntp/ntpsec/operations/source-upgrade/release_check.py) | Direct HTTP. Determine which NTP nodes run it and qualify the timer, failure and update notices with a dedicated credential. |
| Monitoring W-035 | [Kuma release check](../../../homelab-monitoring-observability/uptime-kuma/operations/application-upgrade/release.py) | Direct HTTP on j2-svpi3bmf. Migrate the weekly job separately from supervision. Exercise the update path even if normal checks are quiet. |
| Monitoring and Aaron W-036 | [Kuma alert assignments and probes](../../../homelab-monitoring-observability/uptime-kuma/docs/OPERATIONS.md) | Apprise Alert is documented. Provider URL, authentication and emitting address are unknown. Review dashboard configuration privately and preserve DOWN and UP alerts. External Healthchecks email is independent. |
| Scripts W-037 | [Windows sync handler](../../../homelab-scripts/windows/wsl-code-directory-sync/github_reposync_apprise_notify.ps1) and [task instructions](../../../homelab-scripts/windows/wsl-code-directory-sync/README.md) | [Installed tasks verified](#w-037-windows-synchronization-assessment). HTTP destinations differ. Confirm proxy-visible egress. Protect credentials outside task arguments and preserve event deduplication. |
| Notification W-038 | [Container update service](../../apprise-api/templates/apprise-container-update-check.service) and [sender](../../apprise-api/scripts/notify-container-updates.sh) | Pinned svmf loopback HTTP. Preserve update state and qualify a local exception or replacement that works during edge failure. |
| Notification W-028 and W-034 | [Check-in procedure](../../supervision/README.md#timed-operator-check-ins) | Protected SSH to svmf with loopback API access. Preserve scheduler management, readback and retirement separately from notification POST access. Existing reminder limits apply. |

### SMTP and internal dependencies

| Owner and work | Maintained evidence | Dependency and disposition |
| --- | --- | --- |
| Server Configs W-033 | [Fleet profile](../../../homelab-server-configs/msmtp/configs/msmtprc), [Jetson profile](../../../homelab-server-configs/msmtp/configs/j2-svnjn2gbdev.msmtprc) and [aliases](../../../homelab-server-configs/msmtp/configs/msmtp_aliases) | Default apprise account uses Mailrise 8025 without authentication or TLS. Inventory effective system and per-user defaults, root aliases and explicit accounts. Preserve separate Mailgun 587 and qualify older Jetson syntax. |
| Needrestart W-033 | [Schedule](../../../homelab-server-configs/Needrestart/scripts/needrestart_check) and [reporter](../../../homelab-server-configs/Needrestart/scripts/needrestart.sh) | sendmail through msmtp. Preserve ordinary reports and distinct cron failure mail. Check both NTP nodes, Kuma and other enrolled hosts individually. |
| SMART W-033 | [Mailer](../../../homelab-server-configs/smartmontools/scripts/mailrise-smartd) and [Pi-hole activation](../../../homelab-server-configs/smartmontools/operations/pihole-monitoring/enable.yaml) | Explicit msmtp apprise account. Preserve the restricted recipient and rare disk warnings. Verify actual enabled profiles separately from examples. |
| Monitoring W-033 | [Kuma APT policy](../../../homelab-monitoring-observability/uptime-kuma/operations/apt-updates/90kuma-updates) | Unattended upgrade change and error mail uses the host route. Check size handling and failed submissions independently of application alerts. |
| Munin W-039 | [Contacts](../../../homelab-monitoring-observability/Munin/master/configs/munin.conf), [sender](../../../homelab-monitoring-observability/Munin/scripts/ntp_mailrise.py) and [installer](../../../homelab-monitoring-observability/Munin/scripts/install_ntp_contacts.py) | NTP health, transport and ntpviz contacts use svmf loopback SMTP directly. Preserve contact gates, one-attempt semantics and qualification path. Changing msmtp alone misses these. |
| Notification W-032 | [Installer](../../apprise-api/install-apprise-podman.sh) and [relay example](../../apprise-api/configs/mailrise.conf.example) | Mailrise forwards to Apprise on private container port 8000. Review effective routing, allowed recipients, large reports, client TLS and auth support, isolation and restart ordering. |
| Notification and Caddy W-032, W-034 | [Sidecar](../../apprise-api/templates/apprise-sidecar.Caddyfile) and [mapping checks](../../apprise-api/scripts/sidecar_checks.py) | Caddy uses backend TLS 8443. The sidecar still needs internal HTTP 8000. Distinguish host publication from container reachability and update mapping checks before changing bindings. |

### Listener decisions and missing evidence

- **HTTP 8000.** Kuma checks remote status. Local consumers include
  [Netdata preflight](../../../homelab-monitoring-observability/netdata/parent_host.py),
  [Network continuity](../../../homelab-network/Ubiquiti/munin-master-profile/deploy.py),
  [service health](../../apprise-api/scripts/health-check.sh) and
  [upgrade checks](../../apprise-api/scripts/update-rootful-systemd-containers.sh).
  Reconcile status, ingress, restart, rollback and scheduling paths even
  after all notification POST senders migrate.
- **SMTP 8025.** Kuma checks TCP availability. Network, Netdata and
  Notification check local continuity. [Foundation](../../../homelab-server-configs/foundation/ansible/accept.yaml)
  uses greeting and QUIT. [DNS](../../../homelab-dns/Unbound/configs/pihole-local-zone.conf)
  advertises the relay. Update probes, installer assertions, discovery and
  recovery with any endpoint change. A greeting does not prove delivery.
- **Shared sources.** Compare the [host groups](../../../homelab-server-configs/inventory/prod/hosts.yaml)
  with the registry. Weekly and recurring Nautobot share j2-svpi4mf.
  Kuma and supervision share j2-svpi3bmf. The HA pair combines three
  alert sources per node. Local svmf probes, the update job, Munin,
  forwarded SSH and internal containers require separate attribution.
  Check actual IPv4 and IPv6 sources at both proxies and the backend.
  NAT, loopback and shared accounts prevent attribution by address alone.
- **Unproven use.** Check local overrides, cron output, APT listchanges,
  timers, manual API examples, appliances and clients outside these repos.
  The [watchdog proposal](../../../homelab-server-configs/watchdog/docs/FLEET-POLICY.md)
  and disabled Netdata notifications do not establish active senders.
  Exclude fixture servers, sample commands and DNS records from sender counts.
- **Return for W-029.** With separate authority, compare sanitized installed
  settings, enabled jobs and retained access or relay metadata by listener,
  source, time, method and outcome. Cover weekly, maintenance, event-only
  and failure paths through configuration and historical evidence. Do not
  provoke failures or send tests to fill gaps. Assign unmatched traffic
  to Notification until identified. Record each migration, retirement
  or accepted exception with its owner. Silence cannot retire a route.
  W-034 stays blocked independently for both listeners.

### W-029 offline validation

Workspace verification covered both edited records and named no additional
tests. Checked relative links and anchors, Markdown, secret scanning,
the two sender registrations and three registry tests. Portfolio audit
reported zero errors and selected W-032 for Notification. These checks
cover source consistency only.

## W-032 Mailrise security review

December 19, 2026. **Keep current service available during migration.**
The read-only assessment supersedes the initial blanket recommendation
for remote SMTP authentication and TLS. Select controls by network path,
message sensitivity and the need to identify a sender. No exception or
change to production was approved.

### Read-only boundary assessment

December 19, 16:27 CST onward. The operator authorized a bounded
inspection of notification and network settings. Used pinned SSH,
the inventory hostname and boot continuity on svmf. Used verified
TLS and GET-only [controller access](../../../homelab-network/Ubiquiti/UNIFI_ACCESS.md).
Only sanitized observations are retained. No message, test connection
to a delivery provider, packet capture or service change.

**LAN submission.** The host publishes SMTP 8025 and HTTP 8000 on
all IPv4 interfaces. Neither port had an IPv6 listening socket at
inspection. IPv4 forwarding and Podman destination translation are
active. The forward chain defaults to accept. The observed nftables
guard limits 8443 to the two proxies and drops direct LAN access to
that bridge port. No equivalent source restriction was found for 8025
or 8000. Legacy IPv4 filter tables were empty. The active relay file
has one route, no configured SMTP login or TLS and a read-only mount.
The file mode is 0644. Do not add credentials to it as configured.

UniFi identifies the server LAN as a corporate /22 in the Internal
zone with VLAN tagging disabled for that network. The host route
lookups for the two proxies and the Kuma and Nautobot hosts select
on-link paths. Their traffic need not traverse the gateway. The
Internal policy set has network-specific rules and a final allow.
No explicit matching service ports appeared in the policy, traffic
list or NAT review. Neither that review nor a lack of port literals
establishes effective isolation. Switch ACLs, wireless client isolation,
direct bridge reachability, other networks and Internet exposure remain
unproven. No active reachability tests were performed.

**Local forwarding.** The configured relay uses the Apprise container
name and port 8000. The IPv4 Podman bridge has DNS enabled, three
attached interfaces and three observed containers, Mailrise, Apprise
and its TLS sidecar. All three run without the privileged flag.
The network is not internal-only. External delivery requires egress.
The same API and relay are also published by the host. Limiting peers
on the bridge cannot by itself protect those host entry points.

**Provider delivery.** The active API configuration directory and
saved route selected by Mailrise contain three provider entries.
The email route selects the native Mailgun API. The running image's
Mailgun, Discord and Pushover plugins use HTTPS and pass the certificate
verification setting to the client. The URL base defaults verification
on and none of the three entries overrides it. No outbound proxy
override was found in the checked container environment. Retain these
settings. This establishes configured transport to the providers only.
It does not prove a negotiated session, delivery, receipt or encryption
from Mailgun to the recipient's mail server. The separate msmtp Mailgun
account does not determine this route.

### Transport decisions

| Path | Recommendation and decision trigger |
| --- | --- |
| Remote SMTP | The present evidence does not justify trusting the entire LAN. First identify legitimate sources under W-029. Prefer existing host or switch controls that restrict submission to those sources. Accept plaintext only on a demonstrated trusted path with acceptable disclosure and impersonation risk, bounded recipients, named owner and review trigger. A gateway rule alone is insufficient here. |
| Remote confidentiality | Require verified TLS where sensitive reports cross shared or untrusted paths or interception risk remains material. If TLS is selected, require certificate and hostname validation without downgrade. Prefer mandatory STARTTLS where compatible. Never expose login credentials in plaintext. |
| Sender identity | Require authenticated submission when untrusted clients can reach the listener, several callers share an address and need separate attribution, or revocation must be per sender. Server TLS alone cannot identify the sender. Use scoped credentials only at the granularity needed. |
| Local Munin and internal HTTP | Retain loopback and same-host container paths without adding certificates if local users and peers are trusted and nonlocal bypass is controlled. Review on changes to peers, routing, host trust or publication. If isolation fails, address the exposed entry point first. A shared unauthenticated listener cannot grant a loopback-only exception by itself. |
| Direct API | Prioritize removal of the LAN bypass after consumer acceptance. Protecting SMTP alone leaves direct HTTP access. Preserve loopback clients, scheduling, status checks, internal forwarding and independent failure alerts. Keep the existing authenticated HTTPS standard for remote API clients. |

### Where protection ends

```text
Remote mail and local Munin -> Mailrise SMTP 8025 -> Apprise HTTP 8000 -> destinations
Authenticated fleet HTTPS  -> Caddy -> sidecar 8443 -> same Apprise HTTP 8000
Legacy LAN HTTP 8000 -------------------------------> same API while reachable
```

SMTP bypasses Caddy. Both container paths depend on the API. Preserve
local delivery if the proxy pair fails. Stop migration for an unidentified
caller, an unverified route or a failed recovery check.

| Boundary | Source finding and consequence | Required disposition |
| --- | --- | --- |
| Host ingress | The [production installer](../../apprise-api/install-apprise-podman.sh) fixes ports 8025 and 8000 and publishes without a host address. The [backend guard](../../apprise-api/templates/apprise-ingress.nft) filters 8443 only. The [DNS records](../../../homelab-dns/Unbound/configs/pihole-local-zone.conf) advertise SMTP. | Treat both publications as potentially reachable. Establish effective IPv4 and IPv6 exposure, interfaces, forwarded traffic and direct bridge access. Check controls before destination translation and confirm the effective result. DNS and the proxy allowlist cannot establish SMTP isolation. |
| SMTP acceptance | The [starter route](../../apprise-api/configs/mailrise.conf.example) and [client defaults](../../apprise-api/docs/CONFIGURATION.md#smtp-client-settings) provide no TLS or sender authentication. A reachable client could submit misleading alerts to configured destinations. Reports can disclose host and maintenance details in transit. | Restrict intended sources and recipients. Apply the transport decisions above. Verify rejection of unauthorized sources, unassigned routes and invalid credentials where configured. Neither the From header nor a shared source proves workload identity. There is no evidence here of unrestricted Internet mail relay. |
| Routing | The installer generates one simple configuration name and preserves an existing file. The [production inputs](../../apprise-api/configs/svmf-production.env) select notify. The generated route alone does not establish how the deployed version handles dotted failure recipients. | Check both ordinary and failure recipient semantics, including tags and destination selection, on fresh installation and upgrade. Reconcile preserved configuration privately. Do not assume an additional route is needed or drop the failure suffix. |
| Internal forwarding | Mailrise forwards by container name over HTTP on the shared Podman network. The [sidecar](../../apprise-api/templates/apprise-sidecar.Caddyfile) also targets that API and strips edge credentials. The saved configuration ID selects destinations. It cannot authenticate a caller. | Verify network membership, container DNS, API access from other peers, host bypass and egress. Restrict unneeded access to management, configuration and scheduling endpoints. Keep the Mailrise path independent of the edge. W-034 owns eventual loopback-only host HTTP after W-029 clearance. |
| Configuration and recovery | The installer mounts the relay file read-only but writes generated configuration or example mode 0644. It reuses the route ID for the container update checker. The [updater](../../apprise-api/scripts/update-rootful-systemd-containers.sh) snapshots the file and checks service state and port publication. | Never place passwords or private keys in generated examples, arguments or installation output. Before adding secrets, qualify restricted files, container read access, backup handling, rotation and restoration. Preserve W-038 routing. A running container and mapped port do not prove forwarding. |

### Client requirements for W-033

| Client or check | Compatibility and migration requirement |
| --- | --- |
| Server Configs fleet and Jetson | Both [profiles and callers](#smtp-and-internal-dependencies) use plaintext today. The [account helper](../../../homelab-server-configs/msmtp/scripts/add-msmtp-account.sh) supports TLS modes. Check the actual binaries, trust store, service-user access and credential renewal on each platform. Preserve the default and explicitly named apprise account, root failure alias, ordinary default alias and separate Mailgun route. Do not use Mailgun as silent fallback. |
| Foundation | [Configuration checks](../../../homelab-server-configs/foundation/ansible/configure.yaml) explicitly require TLS and authentication off at port 8025. Update inventory, rendering and assertions by enrollment group before switching the default. [Acceptance](../../../homelab-server-configs/foundation/ansible/accept.yaml) only greets and quits. Add a non-sending protected-session check for enrolled hosts. Keep credentials out of diagnostics. |
| Needrestart, cron, Kuma APT and SMART | Exercise normal and failure recipients, unattended users, long reports and the [explicit SMART account check](../../../homelab-server-configs/smartmontools/operations/pihole-monitoring/enable.yaml). A default-account change alone misses SMART. Check existing scripts for host and port assertions before moving either. |
| Munin W-039 | [Runtime](../../../homelab-monitoring-observability/Munin/scripts/ntp_mailrise.py) and [installation](../../../homelab-monitoring-observability/Munin/scripts/install_ntp_contacts.py) submit directly to loopback without STARTTLS or login. Preserve problem and recovery routing and single attempts. A global auth requirement breaks these paths unless both clients change or a verified local exception applies. |
| Monitoring and service owners | Preserve Kuma TCP, network banner, local health, Netdata and mapping checks from W-029. An implicit TLS listener changes greeting behavior. A TCP check alone cannot establish secure submission. [Supervision](../../supervision/delivery.py) has a STARTTLS branch without SMTP login. It is outside the chosen HTTPS incident route and cannot be counted as an authenticated replacement. |

### Exceptions and migration order

1. **Identify the gap.** W-033 should classify each caller by actual
   path, payload sensitivity, effective source controls and identity
   needs. Record which clients can keep their settings and why.
   Verify switch or host enforcement before relying on segmentation.
2. **Qualify only needed controls.** Where encryption or authentication
   is warranted, verify support in the deployed build, trust and renewal
   ownership, credential handling and coexistence with local submissions.
   Prefer existing protected routes for compatible clients. If a temporary
   exception is needed, name the sources, owner, expiry and exit test.
   Do not add another proxy or certificate lifecycle solely for uniformity.
3. **Pilot by client group.** W-033 can compare maintained profiles and
   enrollment checks offline now. Before a separately approved pilot,
   reconcile W-029 usage and ensure old clients can continue securely
   during transition. If mixed operation is impossible, prepare a
   coordinated window with verified recovery. Preserve existing settings,
   certificate and credential references and a compatible client/server
   pair for authorized restoration. Recheck installer, update, reboot,
   rollback and [mapping invariants](../../apprise-api/scripts/sidecar_checks.py).
4. **Prove delivery separately.** After non-sending checks, obtain exact
   send authority for ordinary, failure and long-report cases. Correlate
   SMTP acceptance, internal request outcome and receipt at Pushover,
   Discord and email. Check the final Discord segment. A prior oversized
   report had partial delivery. The reported splitting change remains
   unverified. On partial or uncertain delivery preserve results and
   reconcile each destination before considering another send.
5. **Decide each listener independently.** W-034 requires known callers,
   migrated or accepted exceptions, negative access checks and recovery
   evidence per port. Keep W-032 open for the actual protection decision,
   compatibility proof and downstream receipt. General SMTP migration
   remains independent of the NTP trial.

### W-032 offline validation

Workspace verification covered WORK and RESULT with no additional tests
identified. All 13 sidecar checks passed locally. Relative links, anchors,
Markdown, secret scanning and whitespace checks passed. The portfolio
reported zero audit errors and selected W-033. No live service checks,
external requests, configuration changes or messages occurred.

### W-032 revision checks

Workspace verification covered PLAN, WORK and RESULT and named no
additional tests. All 13 sidecar and three sender registry tests passed.
Links, anchors, Markdown, whitespace and secret checks passed. Portfolio
audit found no errors and retained W-033 as the next offline action.

## W-033 SMTP client assessment

December 19, 2026. **Preserve current routes. Prioritize controls on
shared LAN submission.** The [W-032 inspection](#read-only-boundary-assessment)
established the relay settings and on-link paths for the proxy pair,
Kuma and Nautobot hosts. It did not establish who can submit, which
processes actually send or which switch restrictions apply. No remote
group has demonstrated enough isolation for permanent plaintext acceptance.
No source finding requires every host to acquire an SMTP credential.

This offline review follows the [Server Configs audit procedure](../../../homelab-server-configs/msmtp/docs/FLEET_AUDIT_STANDARDIZATION_PROMPT.md).
The [production inventory](../../../homelab-server-configs/inventory/prod/hosts.yaml)
and [shared defaults](../../../homelab-server-configs/inventory/prod/groups/all.yaml)
establish scope. The rows below distinguish maintained intent and earlier
owner observations from current evidence. No client settings were read live.

### Client decisions

| Owner and clients | Route and evidence | Disposition |
| --- | --- | --- |
| NTP, j2-svntp and j2-svntp1 | [Readiness](../../../homelab-ntp/ntpsec/docs/PRODUCTION-READINESS.md) records the hostname sender and distinct report and failure paths. The [root schedule](../../../homelab-server-configs/Needrestart/scripts/needrestart_check) submits reporter mail through sendmail and exposes failures to cron. | Preserve both paths. Inspect each node separately. Diagnostic reports can reveal versions and service state. Require verified TLS for such data unless source controls and confidentiality on the path are demonstrated. Keep the HTTP release checker under W-018. |
| Monitoring, j2-svpi3bmf | [Kuma maintenance](../../../homelab-monitoring-observability/uptime-kuma/docs/OPERATIONS.md) includes Needrestart and APT reports. [APT admission](../../../homelab-monitoring-observability/uptime-kuma/ansible/apt-updates.yaml) checks the sendmail frontend. | Prioritize encrypted submission for package and error details on the shared LAN. Check the actual unattended job identity, root cron and any listchanges hook separately. Preserve long reports and failure routing. W-035 and W-036 own the separate application paths. |
| Server Configs, pihole0 and pihole00, W-040 | [Storage owner](../../../homelab-server-configs/smartmontools/docs/ALERT_DELIVERY.md#pi-hole-native-nvme-alerts) documents a legacy Mailgun default and an explicit apprise account for SMART. Both hosts await fleet enrollment. | Migrate both hosts to the fleet default, then assess each consumer. Preserve the explicit SMART path and move legitimate external mail to explicit selection. Check Needrestart, cron, aliases, APT and other installed jobs. Do not treat earlier SMART success as fleet acceptance. |
| Storage pilot, W-041 | [Repair record](../../../homelab-server-configs/msmtp/docs/FLEET_AUDIT_STANDARDIZATION_PROMPT.md#handoff-from-the-smartd-repair) describes an inherited Debian mail hook and recipient override. | Operator selected retirement. Exclude this notification from migration. Identify and disarm only the pilot notification before removing its dedicated setting. Retain device monitoring, unrelated alerts, shared routes and both Pi-hole SMART senders. |
| Nautobot, j2-svpi4mf | [Host qualification](../../../homelab-server-configs/Nautobot/ansible/playbooks/qualify-host.yaml) includes mail packages. Package presence alone cannot identify a sender or its effective route. | Verify system jobs, service users and any storage hook before changing defaults or assigning credentials. Keep weekly HTTPS and recurring HTTP work separate under W-015 and W-031. |
| Server Configs, j2-svnjn2gbdev | [Jetson onboarding](../../../homelab-server-configs/changes/2026-12-18-jetson/RESULT.md) and [Focal instructions](../../../homelab-server-configs/Needrestart/msmtp-mailrise.md#jetson-nano-on-focal) record a root-only profile, literal sender and parser limitation. | Retain the host profile. Confirm actual network path and permitted senders. The envelope can be overridden, so do not use it for identity. Qualify native parser, trust store and service access separately if encryption or authentication is selected. |
| Munin, svmf | [Contact installation](../../../homelab-monitoring-observability/Munin/scripts/install_ntp_contacts.py) and [runtime](../../../homelab-monitoring-observability/Munin/scripts/ntp_mailrise.py) use direct loopback SMTP as Munin, outside msmtp. | Retain local transport under W-039 subject to trusted local callers and effective remote controls. Do not issue an msmtp credential. Verify problem and recovery recipients and preserve single submissions. Other svmf jobs require their own route check. |
| Notification and Monitoring probes | W-029 lists connection, greeting and status checks. W-022's optional SMTP branch does not establish an active sender. | Leave non-sending probes credential-free. Adjust greeting checks if the listener changes. Do not make the SMTP branch a fallback or treat port availability as delivery. |

### Enrollment and verification sequence

1. **Resolve effective routes before editing.** Server Configs should
   reconcile the [fleet account and aliases](../../../homelab-server-configs/msmtp/docs/msmtp-secrets-configuration.md#fleet-default-route)
   with each invoking user. Record OS, binary versions, mail and sendmail
   alternatives, service identity, user overrides, selected account,
   aliases, allowed sender, endpoint class and secret-reader permissions.
   Keep explicit external mail on its protected account. Preserve non-fleet
   accounts. Match W-029 source evidence to W-032 network controls. A
   missing job needs no new identity.
2. **Choose the smallest control.** Where an approved source boundary
   prevents unauthorized submission and disclosure risk is acceptable,
   retain the client settings with owner and review trigger. Source
   filtering cannot encrypt reports. Require verified TLS for material
   interception risk. Add authentication over protected transport when
   filtering cannot reliably identify trusted callers or independent
   revocation is needed. If those conditions cannot be met, keep the
   gap open. Reassess after network, payload or service-user changes.
3. **Prepare only affected profiles.** If a protected group is needed,
   parameterize [foundation assertions](../../../homelab-server-configs/foundation/ansible/configure.yaml)
   by approved profile and retain strict checks for each group. Cover
   system-wide and per-user configuration, explicit SMART selection,
   Jetson parsing, recipient aliases and trust renewal in fresh installs
   and upgrades. Check account helper compatibility before using it on a
   different OS release. Avoid a global default flip or shared password.
4. **Pilot conditionally.** Choose a single non-HA client with verified
   recovery and independent alert coverage after evidence review. Require
   a reviewed diff, package impact, private backup and matched rollback.
   Check parsing and routing without sending first. Test actual reports,
   failures and downstream receipt only with separate send authority.
   Preserve prior routing on drift. Stop on unexpected recipient, loss
   or ambiguous delivery and reconcile before replay. Expand serially
   only after acceptance. W-034 remains blocked for both ports.

W-033 remains open for per-host evidence and approved dispositions.
Return verified differences and remaining exposure to W-029 and W-032.
No client change, host contact, test message or migration approval occurred.

Workspace verification covered both edited records and identified no
additional tests. Relative links, anchors, Markdown, whitespace and secret
checks passed. Portfolio audit returned zero errors and selected W-035.

## W-033 scope corrections

Aaron clarified that neither Pi-hole host has completed fleet migration.
The [fleet default](../../../homelab-server-configs/msmtp/docs/msmtp-secrets-configuration.md#fleet-default-route)
is the target. The legacy default is a recovery input only. W-040 must
first identify dependencies on implicit external mail and preserve the
explicit SMART account. Under an approved migration, verify HA health
and current roles, start with the standby and assess it before changing
the peer. Check account selection, root and unmatched aliases, actual
Needrestart report and cron failure routes, SMART warnings, APT, user
overrides and other enrolled jobs. Keep Caddy and Keepalived queue
delivery under W-030. Verify recipient evidence under applicable send
authority. Stop on routing drift or loss of coverage.

W-041 records the decision to disarm and delete the storage pilot
notification. The historical recipient is shared. It cannot identify a
unique target. Reconcile the current host, device scope and active hook
with the storage owner. Preserve the original setting for recovery,
remove only the pilot-specific alert and verify monitoring continues
without that alert. Hold if the hook also covers unrelated devices.
No live retirement or deletion occurred.

## W-035 Weekly release checks

December 19. Offline review of maintained source. Preserve Kuma's
scheduled discovery and operator-approved upgrade path. Resolve shared
source authentication and duplicate delivery before replacing the sender.
No installation, schedule, registry, credential or service changes.

### Kuma implementation and migration

- **Discovery.** The [timer](../../../homelab-monitoring-observability/uptime-kuma/operations/application-upgrade/kuma-release-check.timer)
  schedules Monday 09:00 Chicago with up to an hour of jitter and catches
  up missed runs. The [checker](../../../homelab-monitoring-observability/uptime-kuma/operations/application-upgrade/release.py)
  reads stable release metadata, selects the slim-rootless ARM64 image,
  verifies the platform manifest and compares the installed image. Keep
  same-version image changes and suppress identical alerts for six days.
  The [upgrade launcher](../../../homelab-monitoring-observability/uptime-kuma/operations/application-upgrade/kuma-upgrade)
  remains separate. Discovery must never install the candidate.
- **Exposure.** The checker posts directly over HTTP 8000 using the
  same general URL helper as discovery. Split delivery from upstream
  fetches. Use the approved HTTPS origin and exact notification path,
  system trust and hostname validation, a bounded timeout, no redirects
  and no downgrade. Keep credentials out of upstream requests, candidate
  preparation, logs, messages and state. A dry run still contacts
  upstream services. Confirmation sends a real message and bypasses
  reminder state.
- **Shared host.** The [registry](../../apprise-api/configs/fleet-senders.json)
  already reserves j2-svpi3bmf for proposed Monitoring supervision.
  The [validator](../../apprise-api/scripts/fleet_senders.py) rejects
  overlapping active source addresses. Do not register duplicate
  addresses, reuse the supervisor password or widen the network.
  Caddy and Notification should first assess binding multiple distinct
  approved accounts to this host while rejecting cross-host credentials.
  Demonstrate independent revocation and unchanged Nautobot access on
  both proxies. Confirm actual proxy-visible source families separately.
  Preserve weekly Nautobot first and supervision second.
- **Credential lifecycle.** Reuse the [weekly credential pattern](../../../homelab-server-configs/Nautobot/docs/OPERATIONS.md#weekly-checker-transport)
  with a dedicated Kuma account and private systemd credential.
  Match file access to Kuma's actual service identity. Stage the client
  secret separately from the two proxy verifiers. Validate ownership,
  permissions, value shape and service isolation before use. Keep
  preparation and preview independent of delivery credentials. Pause
  delivery for rotation, check both edges and resume only after approved
  verification. Never reactivate revoked credentials.

### Recovery and acceptance

The [service](../../../homelab-monitoring-observability/uptime-kuma/operations/application-upgrade/kuma-release-check.service)
restarts the entire check after failure at 15-minute intervals with a
four-start hourly limit and three-minute execution timeout. A lost reply,
partial provider failure or failed state write after acceptance leaves
the old success record in place. Restart can repeat an accepted message.
The six-day suppression key protects only completed state writes.

1. Restrict automatic retries to proven transient failures before request
   transmission. Avoid stacked service and application retries. Fit
   attempts within the service timeout. Fail closed on credential, trust,
   redirect or policy errors. Record a pending attempt durably before
   submission so a crash or later timer cannot silently replay it.
   Reconcile uncertain outcomes with retained evidence before retrying.
2. The [playbook](../../../homelab-monitoring-observability/uptime-kuma/ansible/application-release-check.yaml)
   copies files, runs discovery, sends confirmation and starts the timer.
   Separate staging from send authorization. Before replacing an existing
   checker, capture prior files, state and timer settings, prevent overlap
   and account for persistent catch-up. Verify fresh installation and
   replacement independently. On failure retain evidence and restore
   compatible files and state under approved recovery. Keep delivery
   paused if restoration would silently re-enable plaintext or replay.
   Do not roll back the Kuma application for a checker failure.
3. Qualify successful and rejected authentication, TLS failure, redirect,
   wrong source, missing secret, no update, digest change, suppression,
   lost response and interrupted state write offline. Verify no secret
   enters upstream calls. Later require approved confirmation, receipt
   and scheduled readback before W-034 can count this migration. An
   accepted HTTP result alone cannot establish recipient delivery.

### Nautobot weekly update handoff

W-015 already covers the first weekly fleet sender on j2-svpi4mf.
The [roadmap](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#accepted-scope-and-remaining-gates)
records prior HTTP receipt. The [maintained checker](../../../homelab-server-configs/Nautobot/ansible/scripts/check-releases.py)
implements credentialed HTTPS and restricts retries to transient connection
failures before POST. The registered identity is staged. Installed parity
and HTTPS delivery remain unproven. The commissioning playbook refuses
existing installations. Prepare a separate replacement procedure that
preserves timer and reminder state. Keep recurring backup alerts under
W-031 and avoid adding another weekly scheduler.

W-042 tracks the remaining [application upgrade workflow](../../../homelab-server-configs/Nautobot/docs/OPERATIONS.md#application-upgrades).
The combined check covers Nautobot core, DNS Models, PostgreSQL and
Redis. Web, scheduler and worker share the custom application image.
Database and Redis checks follow configured image lines. Discovery
produces some dependency details in the journal, but the message omits
those details and directs the operator to review compatibility.

Return one assessment per available core-only, plugin-only and combined
choice, plus separate PostgreSQL and Redis results. Check Python
requirements, ARM64 artifacts, pinned image changes and unresolved
migration risks. Distinguish compatible, incompatible and manual review
with reasons in the alert. Qualify the custom build and migrations on
a disposable copy. Retain exact candidate approval, verified backup,
data-compatible rollback and post-upgrade service checks. Automated
discovery and notification do not authorize unattended updates.

### W-035 offline checks

Seven Kuma tests and nine Nautobot tests passed. The Nautobot runner
handoff test skipped because the Caddy manifest registers another
operation. Preserve that registration. The existing tests do not qualify
a future Kuma HTTPS sender. Workspace verification covered WORK and
RESULT with no additional test files. Links, anchors, Markdown, whitespace,
secret checks and portfolio audit passed.

### W-042 offline return

December 19. The [Nautobot roadmap](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#w-042-application-update-assessment)
records the component matrix and stage gaps. The current Python
compatibility warning can disappear from the alert. A missing core
requirement can interrupt otherwise useful discovery. Resolve these
locally before coupling candidate selection to notification results.
Keep W-015 independent and preserve the installed timer.

Endpoint syntax passed. Nine release tests and six documentation tests
passed. One staging handoff test skipped because another Caddy operation
is registered. No live release lookup, send or operation occurred.

Workspace verification covered both Notification records and the Nautobot
roadmap. No further tests were identified. Portfolio audit, formatting,
whitespace and secret checks passed.

December 20. The [W-042 checker review](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#w-042-application-update-assessment)
now records offline qualification of all five choices. The combined
alert preserves known updates and exposes conflicts and missing evidence.
The six-day reminder key accounts for changed assessments. W-015 still
owns authenticated delivery and replacement of the installed checker.
No live discovery, send, release selection or deployment occurred.

Fifteen release checks and six documentation tests passed. The existing
Caddy registration skipped one staging handoff. The server repository
hooks passed for the four reviewed Nautobot files. Nautobot retains
the private hook summary and exit status under `w042-offline.ZOxP3wMw`
until superseded by the next checker qualification.

## W-035 shared host qualification

December 20, 2026. This supersedes the initial source and replay findings
for the repository candidates. Installed senders have not changed.
The [registry](../../apprise-api/configs/fleet-senders.json) adds Kuma as
proposed. The [selection rule](../../apprise-api/docs/FLEET_SENDERS.md#shared-monitoring-host)
keeps independent accounts within the same host boundary. No changes
were made to the registered Caddy proposal, runner or Nautobot inputs.

### Edge and credentials

The registry cannot prove how Caddy evaluates two accounts. The
[offline listener](../../apprise-api/tests/qualify_shared_edge.py)
used the cached Caddy 2.11.4 application validation image with networking
disabled, ephemeral bcrypt verifiers and locally trusted TLS. Run the
script only in that disposable image. Mount the weekly proposal read-only
at `/weekly.caddy` and preserve the relative layout of the script, registry
and validator. Use `--pull=never --network none` and no host credentials.

The first run failed to bind the IPv6 test source through the default
localhost resolver. Explicit loopback sockets preserved hostname checks.
The corrected runs accepted each assigned account and rejected missing,
wrong and cross-host credentials, unrelated sources, GET, another path,
encoded variants and query strings. Removing either Monitoring import
independently preserved the other account and Nautobot. The listener
used a local response in place of forwarding. This proves the matching
pattern only. Production releases must retain header removal, upstream
TLS, health checks and zero retries. Verify the observed source families,
verifier bindings, revocation, peer health and backend behavior on both
proxies and the VIP before cutover.

### Client and recovery checks

- [Kuma](../../../homelab-monitoring-observability/uptime-kuma/docs/OPERATIONS.md#enable-release-notifications)
  uses a private systemd credential and fixed HTTPS target. Offline tests
  cover no change, digest changes, dry discovery, confirmation, six-day
  suppression, wrong file mode, missing password, TLS failure, redirects,
  rejection, concurrent starts, lost replies and failed state replacement.
  No automatic retry remains. A pending attempt requires reconciliation.
- The [playbook](../../../homelab-monitoring-observability/uptime-kuma/ansible/application-release-check.yaml)
  passed syntax validation and a localhost rehearsal. Temporary files
  replaced deployment paths. Inert commands replaced hostname, unit
  state, reload, send and start. Initial and repeat staging were separate
  from confirmation and activation. Old invocation, missing credential,
  missing receipt review, pending state and changed files blocked progression.
  Actual Pi replacement, unit loading, timer catch-up and rollback remain
  unverified. Rehearse the approved recovery with retained state before
  enabling any replacement.
- [Supervision](../../supervision/README.md#fleet-transport-and-recovery)
  keeps the approval and sender password separate. Offline tests covered
  the approved target, rejection, credential isolation, lost response,
  one-attempt claims, signed responses and the independent backup boundary.
  The timer rehearsal used simulated transport. An API response cannot
  establish attendance. Keep the existing W-021 and NTP holds.

### Validation scope

The two repositories passed 43 offline tests across registration,
delivery, application upgrade, observer and handoff suites. Scoped hooks,
whitespace checks, systemd verification, portfolio audit and a redacted
scan of the 19 affected files passed. Workspace structural verification
covered 15 files. Direct JSON, YAML and unit checks covered the four
omitted configuration files. No release lookup, production connection,
credential provisioning or live notification was part of this work.

### Remaining sequence

1. Retain the registered Nautobot W-015 operation and require its accepted
   delivery first. No other sender may use its credential staging path.
2. W-022 must review its separate handoff and successor with Caddy. Require
   native dispatcher credential, failure, receipt and escalation evidence.
3. W-035 then needs its own reviewed verifier, client replacement and
   separately authorized delivery confirmation. Verify the scheduled run
   and recovery before retiring the previous route. Preserve W-034 holds.

## W-036 Dashboard alerts and heartbeat

December 20, 2026. Offline assessment of maintained sources and dated
receipts only. Keep the existing checks, alert assignments and direct
Healthchecks email. No route change, scheduled test or suppression
is justified by the available evidence.

### What the evidence establishes

- The [November inventory](../../../homelab-monitoring-observability/changes/2026-11-23-uptime-kuma-active-monitoring/WORK.md#november-24-inventory-and-backup-review)
  associated eight service checks and six host checks with notification
  ID 1. A private monitor with a deliberately changed response expectation
  exercised UP to DOWN to UP. Aaron confirmed both messages through
  Discord, email and Pushover. That proves delivery for that test.
- The [December 9 restore](../../../homelab-monitoring-observability/changes/2026-11-26-kuma-application-upgrades/RESULT.md#december-9-scheduled-restore)
  counted 25 monitors and 24 assignment rows. The [upgrade inventory](../../../homelab-monitoring-observability/uptime-kuma/operations/application-upgrade/upgrade.py)
  compares ID pairs. Counts alone cannot identify uncovered monitors,
  multiple assignments or provider settings. The post-upgrade check
  accepts a fresh completed result and reports DOWN IDs separately.
  Page visibility and a fresh heartbeat do not establish delivery.
- [Nautobot IDs 25–27](../../../homelab-monitoring-observability/changes/2026-12-14-netdata/RESULT.md#kuma-correlation)
  recorded DOWN then UP on December 16. During December 20 protection
  five pending checks preceded UP with no DOWN row. Neither history
  proves a notification arrived. Do not infer a daily outage, assume
  three individual container probes or mute the backup window.
- [External heartbeat evidence](../../../homelab-monitoring-observability/changes/2026-11-23-uptime-kuma-active-monitoring/WORK.md#activation-and-review-history)
  records a five-minute period and ten minutes of grace. Aaron received
  direct DOWN and UP emails during the November 23 pause and resume.
  DOWN was reported about 15 minutes after the pause. The
  [operations guide](../../../homelab-monitoring-observability/uptime-kuma/docs/OPERATIONS.md#external-heartbeat)
  says ten minutes of silence. Monitoring should distinguish grace from
  the full interval, approximately 15 minutes from the last accepted
  ping under the recorded settings, plus delivery delay. Confirm current
  settings before relying on a deadline. Keep the ping URL private.

### Failure and coverage map

| Failure | Evidence still available | Blind spot and response |
| --- | --- | --- |
| Caddy pair, VIP, certificate or dashboard DNS | The Pi can continue polling. Direct IP checks and external pings can continue if their routes work. | Dashboard and status page share the proxy. Proxy and other proxied targets can fail together. Check Pi service and local dashboard separately. Dashboard alert delivery depends on the unverified provider path. |
| Apprise or svmf | Kuma can record a failed API probe while its external heartbeat remains healthy. A relay TCP connection may still succeed. | If alerts traverse this API, its own DOWN message and unrelated alerts can be lost. Mailrise also depends on Apprise. Recovery cannot establish receipt of the earlier failure. |
| Mailrise or outbound delivery | The API can answer status while SMTP, a provider or one recipient fails. | Check listener, API acceptance and downstream receipt separately. Multiple recipients share infrastructure. |
| Kuma process, Pi power or host network | External silence can trigger direct Healthchecks email. | The weekly sender and proposed supervision dispatcher share this Pi. Neither independently covers its loss. A short interruption within grace may produce no email. |
| Resolver, WAN or shared LAN failure | Direct IP probes may continue through DNS loss. The external service can detect missing pings. | Named checks, upstream submissions and pings may fail together. External email gives a symptom, not a diagnosis. A local email client may also lose connectivity. |
| Individual paused monitor, lost assignment or wrong expectation | Other probes and the external heartbeat can stay green. | Review per-monitor enablement, retries, maintenance and assignment. A green heartbeat cannot certify alert coverage. |

The [probe inventory](../../../homelab-monitoring-observability/uptime-kuma/docs/OPERATIONS.md#monitor-ownership-and-coverage)
distinguishes exact DNS answers over each family, proxy HTTP 204, Munin
content, UDP/123 responses and management TCP/22. A failed SSH listener
can look like a host failure. Keep the API status probe on IPv4 port 8000
and relay TCP probe on 8025 in the [W-034 dependency list](#listener-decisions-and-missing-evidence).
Neither exercises an authenticated POST or provider delivery. The
[weekly Caddy route](../../../homelab-server-configs/Caddy/proposals/20-apprise.caddy)
permits only the exact POST. Redirecting the status GET there would
break the check. Keep each listener until its equivalent coverage is
verified. A direct status GET does not imply an alert POST on that port.

### Proportionate next steps

1. **Monitoring and Aaron, read-only review.** Reconcile enabled IDs with
   notification assignments, especially later additions and the heartbeat.
   Check group dependencies, maintenance, retries, resend settings and
   recovery behavior. Record provider type, transport, destination class,
   authentication mode, TLS verification, observed source and whether
   Caddy or svmf is required. Use sanitized fields only. Never collect
   tokens, full URLs, headers, recipient values or raw provider records.
2. **Notification and Caddy.** Return proxy dependencies to
   [Caddy W-030](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md).
   If the provider uses the fleet API, assess native authentication and
   a separate workload identity. Never reuse W-035 or W-022 credentials.
   Preserve a functioning independent route when demonstrated. If a
   circular dependency is confirmed, consider a direct independent
   provider only for critical proxy and notification-stack failures.
   Otherwise record the accepted gap. Avoid another relay or blanket
   duplication. Preserve the W-015 sequence.
3. **Acceptance.** For a changed route, separately authorize a private
   test monitor and the exact messages and destinations. Verify stable
   UP, a genuine DOWN after configured retries and recovery UP. Compare
   both transitions with per-destination receipt and duplicate counts.
   Preserve previous settings and restore them under recovery authority
   if receipt fails. Check heartbeat continuity separately. Deliberate
   missed-ping testing requires its own authorization. Respect the
   [decision to defer recurring delivery tests](../../../homelab-monitoring-observability/changes/2026-11-23-uptime-kuma-active-monitoring/RESULT.md).
   Close with verified current routing and applicable receipt evidence
   or an explicit accepted exception. W-036 does not qualify incident
   supervision or authorize listener retirement.

## W-036 Read-only verification

December 20, 2026 around noon CST. This supersedes the offline routing
unknowns. Pinned SSH and hostname checks covered the Kuma Pi and the
Apprise host. Read-only SQLite queries, installed provider inspection,
route lookups and bounded journal filters returned sanitized results.
No provider record, private URL, raw log or recipient data was retained.

### Delivery finding

The seven-day query returned 27 important DOWN and 27 important UP
events for nine assigned monitors. Apprise logged 54 notification POSTs
from the Pi. Ordered timestamps were 2 to 50 seconds after the events.
Of those requests 48 returned HTTP 200 and six returned HTTP 424. Timing
and source support correlation, not unique matching for concurrent
requests or proof of recipient delivery.

On December 18 from 10:11 to 10:15 CST, two management SSH probes
(21 and 17) and an internal HTTP content check (18) went DOWN then UP.
The six-minute backend window contained only six notification POSTs,
all from the Pi, all HTTP 424. Provider diagnostics recorded six Pushover
and six Mailgun connection errors. Discord logged two connection errors
and four sends. Some submissions therefore reached only part of the
route. [W-043](#w-043-discord-evidence) subsequently confirmed four channel posts.
Individual human receipt remains unknown. Neither a complete
blackout nor a specific WAN, DNS or gateway cause is established.
Do not replay the six requests.

### Active checks and transitions

All 26 monitors were enabled and last UP. Exactly 25 had one assignment
each to the sole active default Apprise provider. Only heartbeat ID 16
had none. No maintenance definitions, maintenance bindings, monitor
parents or configured HTTP proxies were present. Repeat notification
intervals were zero. A failed initial message can leave a silent outage.

| IDs | Probe | Interval / retries / retry spacing in seconds |
| --- | --- | --- |
| 1, 2, 5–14, 17–19 | Proxy 204, DNS, API status, SMTP port, Munin, SSH and HTTP probes | 60 / 2 / 30 |
| 3, 4 | NTP | 300 / 0 / none |
| 16 | External HTTPS heartbeat, exact 200, no redirects, 15-second timeout | 300 / 0 / none |
| 21–24 | Two SSH and two TCP/80 checks | 60 / 0 / none |
| 25–27 | Nautobot HTTPS, content and JSON checks | 60 / 5 / 60 |
| 28 | SSH | 60 / 2 / 60 |

The current settings cannot establish when retry policies changed.
Nautobot had six DOWN/UP pairs per monitor on December 14–19. On
December 20 each accumulated five pending checks and recovered without
a DOWN transition. Preserve coverage for overruns. Do not blanket-mute
backups. Review whether immediate alerts on 21–24 are deliberate before
changing sensitivity. No maintenance rule explains the December 20 result.

### Transport and independent detection

The embedded Apprise provider uses direct plaintext HTTP on svmf port
8000 with the shared configuration and all tags. No user credentials
were present. The on-link route and service journal support the Pi
source. Caddy is outside this submission path. A proxy outage can still
break dashboard access and proxied probes. Loss of Apprise or svmf can
silence its own alert. W-034 must preserve both this POST and the separate
status GET on 8000, plus the TCP check on 8025. None proves downstream
delivery. Three plaintext web checks had no configured authentication,
custom headers or query strings. HTTPS verification was enabled.

The installed Kuma adapter passes the provider URL to a verbose child
process. The installed plugin supports secure transport and authentication,
but credentials embedded in its URL could appear in process arguments
or diagnostics. Do not insert passwords or reuse W-035 accounts. Before
migration qualify secret-safe delivery and verify that the native request
matches Caddy's exact path, method and redirect policy. Keep an independent
way to report Caddy failure. Existing HTTP is an unresolved exposure,
not an approved exception.

ID 16 bypasses Apprise. The 24-hour sample held 288 successful results
with at most 301 seconds between them. One retained timeout at 22:50 CST
December 17 recovered at 22:55. Older routine rows were sparse. Never
infer continuous downtime from missing rows. Historical direct email
receipt and the recorded five-minute period plus ten-minute grace remain
the external evidence. Current external grace, recipient enablement and
inbox receipt could not be established from Kuma. Do not request the
ping URL or pause the sender to verify them.

### Disposition

1. Notification to compare the incident with existing egress, DNS and
   network maintenance evidence before proposing another route. Check
   current recipient history privately if available. Keep API errors
   visible separately from probe state. Avoid blind retries after partial
   success. All local senders can share the same egress failure.
2. Monitoring to preserve the direct external heartbeat and verify its
   external settings through an approved signed-in view. Consider a
   separate external check of notification-stack health only if the
   residual gap warrants it. No recurring test messages are authorized.
3. Keep W-036 open for provider disposition and applicable receipt evidence
   or explicit exception. Retain W-015 sequencing and W-034 listener holds.
   Use a separately approved private DOWN/UP exercise after a route change.

## W-043 Discord evidence

December 20. The directory search did not surface a dedicated reader.
Reviewed the public package descriptions for
[mcp-discord 1.5.4](https://www.npmjs.com/package/mcp-discord/v/1.5.4),
[codex-discord-mcp 0.1.2](https://www.npmjs.com/package/codex-discord-mcp/v/0.1.2)
and [discord-mcp-server 1.0.1](https://www.npmjs.com/package/discord-mcp-server/v/1.0.1).
All include sends or replies. No package was installed or executed.
A direct REST reader has the narrowest interface. Wrap it in a single
local stdio MCP tool for discovery without another runtime dependency.
Offline substitutes cover redaction, protocol, permission drift and
denial without contacting a second channel. Only existing messages can
establish effective access. No new message or notification is permitted.

[Setup and recovery](../../discord/README.md) cover the dedicated bot,
permission inheritance, Doppler, installation and fallback. Installed
the standard-library reader with one allowlisted tool. Verified all
13 previous server definitions and unrelated Codex settings were unchanged.
A fresh ephemeral Codex session advertised only `notification_history`
for Discord and refused the read when Doppler inputs were unavailable.
No Discord request was needed for that refusal.

Six offline tests cover the exclusive UTC boundary, embedded markers,
redaction, argument rejection, channel and role drift, denial, transport
errors and recovery on a fresh credential lookup. They establish adapter
behavior only. No production service, subscription or sender changed.

AC-006 remains open pending Aaron’s bot setup. Under the existing approval,
Codex will confirm a readable recent item and compare the December 18
16:10–16:17 UTC window with [W-036](#w-036-read-only-verification).
Check access metadata before history and compare known timestamps.
Return only sanitized matches and gaps. No second-channel reads, token
rotation, replay or notification tests. Human acknowledgement and
external heartbeat verification remain separate.

Workspace verification covered all eight intended files. The linked
reader suite passed, as did both scoped pre-commit runs, portfolio
audit and tests, diff checks and the scoped Gitleaks scan. The installed
helper matched source. The evidence audit found no Git metadata or
coverage errors. No raw Discord data was retained.

December 20 follow-up. Doppler lookup and bot authentication succeeded.
The installed reader refused inherited Create Expressions and Create
Events rights before history. Read-only metadata showed no bot-specific
overrides on either category, the target or the voice channel. The sole
target override was neutral for everyone. The bot could send in the
target and view the voice channel. An additional visible type 20 entry
requires identification. Aaron to apply member overrides. Codex to
recheck effective rights and assess type 20 and inherited server rights
before retrieval. Preserve shared permissions and the refusal on
unresolved scope. No messages read or sent.

After saving without category sync, the target allowed view and history
with no detected write grants. The voice channel disappeared from the
bot’s server channel listing. The other entry matched the sidebar’s
Server Hub (type 20, no parent, no overrides or message fields).
No other channel history was requested. The original guard still
refuses the two inherited creation rights and visible Hub entry.

### W-043 acceptance and return to W-036

December 20. Aaron approved only the inherited Create Events and Create
Expressions grants and the observed Server Hub metadata. The adapter
rejects those grants on assigned roles, changed Hub metadata, additional
visible channels and target writes. A stolen token could exercise inherited
rights outside the tool. No shared settings changed. Seven offline tests
passed including denial and recovery, role drift and Hub changes.
No live token rotation or destructive recovery was performed.

The installed helper matched tested source. A fresh Codex session exposed
one reader. A single latest item lacked readable text. Four of the latest
five were readable, including the known 07:15 CST Netdata check-in.
All 25 items before the historical cutoff had readable text. Within
the December 18 window the channel contained four Kuma matches (CST).

| Time | Marker |
| --- | --- |
| 10:14:11.301 | DOWN |
| 10:14:22.758 | UP |
| 10:14:58.164 | UP |
| 10:14:58.192 | UP |

The count agrees with four provider sends. Two expected DOWN posts
were absent from the window. No per-monitor attribution or human receipt
is inferred. W-036 retains egress diagnosis and external heartbeat checks.
AC-006 accepted for scoped reads. No raw messages retained, sends,
production changes or new subscriptions.

## W-037 Windows synchronization assessment

December 20, 2026. Keep the working Windows mirror and notification
tasks in place pending a dedicated sender migration. The current task
overrides the installed script’s URL with a different host. Both are
plain HTTP on port 8000 with the standard notification path. The task
uses an IPv4 literal without URL credentials, query or fragment. The
handler posts without authentication. Do not infer the intended target
from the fallback or remove the task argument in isolation.

### Installed evidence

Read-only Windows Task Scheduler, local route selection, script comparison,
Operational events and processed state established the following. No
task was run, endpoint contacted or delivery attempted for this assessment.

| Check | Observed on the workstation |
| --- | --- |
| Sync | Daily 04:00 Windows local time, catch-up enabled, IgnoreNew. December 20 start 04:00:01, result 0. Installed wrapper matches maintained source. |
| Notification | Enabled Event 201 subscription for the sync task with EventRecordID binding. December 20 start 04:02:05, result 0. Only the URL default differs in the installed handler. |
| Shared conditions | Both Ready, one PowerShell 7 launcher name per task, same interactive principal, highest privileges, one-hour limit. Verify sign-in and avoid assuming unattended coverage after logout. |
| Overlap and retries | Installed notifier uses IgnoreNew instead of the template’s Queue. Three one-minute restarts remain configured. Distinct completions during an active handler can be skipped. A failed handler can retry a partially delivered event. |
| Evidence availability | Operational logging enabled. Oldest retained entry December 16 at 18:50 local. Neither the documented optional repair task nor a matching direct repair action was found. A disabled log can silence the trigger. |
| State | 153 distinct processed keys. One per day December 14–20. All four retained sync completion records matched by record ID and UTC ticks, latest December 20 at 04:02:04. Earlier keys lack retained events for independent comparison. |
| Network | Local route selects private IPv4. Actual source seen at Caddy, NAT, IPv6 path, Windows trust and destination ownership remain unverified. No Windows sender in the [registry](../../apprise-api/configs/fleet-senders.json). |

The [handler](../../../homelab-scripts/windows/wsl-code-directory-sync/github_reposync_apprise_notify.ps1)
uses a 15-second request timeout. It suppresses saved keys and replaces
the state file after HTTP 200. HTTP acceptance does not prove delivery.
A timeout, HTTP 424 or failure after acceptance but before saving state
can leave a deliverable event unrecorded. Queuing alone cannot prevent
replay. Existing failure diagnostics are bounded but can still include
hostnames, paths and incident details. Cross-host confidentiality and
sender attribution justify authenticated HTTPS.

### Migration and recovery

1. Scripts owns the [handler, wrapper, tests, templates and embedded instructions](../../../homelab-scripts/windows/wsl-code-directory-sync/README.md).
   Reconcile the two destinations against the intended backend privately.
   Use one validated endpoint source and refuse missing or unexpected
   destinations. Keep the scheduler’s record binding, existing state
   and log correlation. Leave the mirror schedule and data untouched.
2. Follow the [fleet procedure](../../apprise-api/docs/FLEET_SENDERS.md)
   after W-015 edge qualification. Identify actual Windows egress for
   each supported family. Notification and Caddy to register one distinct
   account and source policy on both proxies. Verify Windows hostname
   and CA trust under the task identity. Use the existing HTTPS route
   with Basic authentication, no redirects, retries or automatic fallback.
   Evaluate Windows user-scoped DPAPI with restrictive file permissions
   under the same principal. Keep credentials out of arguments, XML,
   source, sync paths, logs and exception text. Check script and state
   ACLs before granting access. Reprovision after profile replacement.
3. Qualify offline with the existing Pester suites. Cover the installed
   versus template settings, queuing two distinct events, duplicate keys,
   event-log reset, malformed state and denied credentials. Reconcile
   ambiguous delivery durably before any resend, including state-write
   failure after HTTP 200. Disable scheduler retries for ambiguous sends.
   Test redaction, refusal of redirects and wrong destinations, and
   recovery without a second send. Assess the existing log repair option
   separately. Its absence does not justify installing it during review.
4. For a separately authorized cutover preserve the old XML, scripts
   and state privately. Switch one notifier without parallel sends.
   Confirm event continuity, denial paths, HTTP acceptance and actual
   destination receipt separately. On failure preserve new keys and
   unresolved attempts. Reconcile outcomes before restoring the previous
   definition under the approved recovery limits. Never roll back the
   deduplication file, clear history or rerun the mirror to test delivery.

Assessment complete. W-037 remains open for qualification, deployment
and receipt or an explicit exception. No Pester execution or live
transport tests were needed to compare existing definitions.

## W-038 svmf container update sender

December 20 offline assessment. Recommend retaining the local HTTP route
without a new Caddy account or certificate. Routing a same-host warning
through DNS and the proxies adds failure dependencies and leaves direct
API exposure unchanged. This recommendation applies only to the rootful
svmf checker under trusted local administration. Keep W-034 open for
the separate LAN bypass. Reassess if the process moves off host, peers
or local trust change, sensitive data enters alerts, or sender attribution
becomes necessary.

### Transport and identity

The [service](../../apprise-api/templates/apprise-container-update-check.service)
runs the [sender](../../apprise-api/scripts/notify-container-updates.sh)
after the local units in startup order. Ordering cannot establish readiness.
The [installer](../../apprise-api/install-apprise-podman.sh) renders the
saved route name from the Mailrise setting into a root-owned 0600 file.
That name selects destinations without authenticating the caller. The
payload includes host, image identifiers and maintenance instructions.
Keep provider secrets with Apprise. The rootful checker needs no copy.

The sender pins the IPv4 loopback base, but curl still inherits default
configuration and proxy settings. Verify the effective route privately.
For the next revision disable default curl configuration and proxies
explicitly for this POST, preserve redirect refusal and reject remote
overrides. W-032 found host-wide IPv4 publication of 8000 and no equivalent
to the 8443 source guard. Local access cannot establish listener isolation
or distinguish local callers. W-034 must preserve the host loopback mapping
and internal container paths while addressing remote access. No change
to provider transport or other consumers follows from this exception.

### What the existing checks establish

The [weekly policy](../../apprise-api/docs/CONTAINER_LIFECYCLE.md#weekly-update-notification-timer)
compares images without deploying them. The offline
[notification policy suite](../../apprise-api/tests/container-update-notification-policy.sh)
passed with its substitute comparator and curl. It covers initial silence,
digest changes, suppression, due reminders, comparison failure, recovery
and state preservation on simulated 503 exhaustion. The dry run skips
prior state and cannot verify actual suppression. No live host inspection,
registry comparison, API request or recipient check was performed.

| Condition | Consequence and recommended action |
| --- | --- |
| Same pending digest or persistent failure | Six-day reminder threshold evaluated on each run. Preserve the sorted digest signature, status and timestamp. A return to current after a recorded pending or failed comparison sends recovery once on successful persistence. |
| HTTP 200 | Treat the journal delivery label as API acceptance only. Match provider results and an existing destination timestamp separately. A successful comparison alone proves neither. |
| HTTP 424, timeout after submission or lost reply | Four attempts 15 minutes apart can repeat successful destinations. W-036 demonstrated partial success elsewhere on this API. There is no evidence of a duplicate from this checker. Retry automatically only on proven pre-submission failure. Hold uncertain attempts across runs for reconciliation. |
| API unavailable | Exhaustion leaves prior state intact. Exit 75 follows otherwise successful comparisons, while comparison failure retains its own status. The next weekly check recomputes current conditions and can miss a transient failure entirely. The one-hour unit budget includes lock wait, comparison and retries. |
| State write fails after acceptance or runs overlap | Atomic replacement protects file integrity. The comparator lock ends before delivery. No sender lock or durable attempt record prevents a second POST. Avoid concurrent manual runs. Serialize the decision through persistence and preserve unresolved attempts across interruption. |

### Decision and recovery

Notification to qualify the smallest replay safeguard in the existing
sender before introducing a queue. Extend the policy test for partial
success, ambiguous transport failure, interrupted persistence, subsequent
run and recovery. Preserve safe connection retries and the comparison
exit status. Reconcile the lifecycle guide’s retry table and delivery
wording with the resulting policy. Keep independent outage supervision
separate. A checker that depends on Apprise cannot report its own host loss.

Before final acceptance, use a separately authorized read-only review
of installed timer and overrides, route and proxy behavior, file modes,
state and recent journal outcomes. Match one existing transition to
provider and destination evidence if available. If evidence is missing,
record the gap and use the next natural event. Preserve the latest state
and journal on failure. Check API health and provider outcomes before
any resend. Never erase state, restore an older acknowledgement, rerun
the updater or trigger a notification to manufacture proof. Reconcile
a damaged state file against retained evidence before resumption.

## W-039 Munin and ntpviz local SMTP

December 20 offline assessment. Retain direct loopback SMTP on svmf
under the W-032 local trust criteria. No dedicated msmtp account,
additional ntpviz sender, Caddy dependency or local TLS rollout is
justified for this path. Keep exception acceptance open until effective
access controls and current contact integrity are verified. W-034 owns
remote exposure independently.

### Delivery path and scope

[Munin configuration](../../../homelab-monitoring-observability/Munin/master/configs/munin.conf#L93)
defaults to no contacts. Eight selected j2-svntp1 graphs plus the
master’s original transport and ntpviz health graphs select one gated
contact. The replacement transport and node remain excluded. Preserve
the explicit unknown limits, six-field input and one-message limit.
[ntpviz policy](../../../homelab-ntp/ntpsec/ntpviz/PERMANENT.md#L301)
relies on Munin state transitions. The message limit bounds a batch.
It does not deduplicate separate invocations.

The [gate](../../../homelab-monitoring-observability/Munin/scripts/ntp_contact_gate.py)
checks protected inputs under lock. A missing enable marker suppresses
delivery without backfill. The [helper](../../../homelab-monitoring-observability/Munin/scripts/ntp_mailrise.py)
validates state, graph, host and bounded field names. WARNING, CRITICAL
and UNKNOWN use the problem route. OK uses recovery. The Munin account
makes one SMTP attempt to IPv4 loopback port 8025 with a ten-second
socket timeout. Mailrise forwards to Apprise on the local Podman network.
This path depends on the relay, API and external providers. It requires
neither an off-host submission hop nor the fleet proxies.

The gate controls this caller only. Other reachable processes can submit
to an unauthenticated listener. W-032 observed IPv4 publication beyond
loopback without a matching source guard. Restrict or separately protect
remote ingress after consumer reconciliation. Preserve the local mapping
and verify that other local users and bridge peers remain trusted.
Reassess if the master moves, sensitive content is added, trust changes
or per-client attribution becomes necessary. Global SMTP AUTH or mandatory
STARTTLS would break both Python callers. Changing msmtp cannot fix them.
Keep provider credentials out of Munin and the shared relay configuration.

### Installer and recovery

- The [original installer](../../../homelab-monitoring-observability/Munin/scripts/install_ntp_contacts.py#L75)
  accepts an inactive baseline and selects nine origins. Its separately
  controlled exact sender drops privileges and consumes a receipt before
  SMTP. Preserve both sender paths on a rebuild. Never reuse prior sends.
- The [ntpviz addition](../../../homelab-monitoring-observability/Munin/scripts/prepare_ntpviz_contacts.py#L15)
  expects the original five-field marker and no existing ntpviz selection.
  It rejects a later identity-bound marker. Treat this as a staged addition,
  not a current repair procedure. For a fresh build qualify the ordered
  nine-to-ten transition and subsequent binding. For an existing publication
  reconcile the actual protected inputs. Never strip identity fields to
  force the old preparation through.
- The [December incident](../../../homelab-monitoring-observability/Munin/master/configuration-lifecycle.md#L48)
  showed that graph collection can continue with broken contacts.
  Follow the [binding procedure](../../../homelab-monitoring-observability/Munin/docs/ntp-contact-reviews.md#contact-integrity-after-incremental-master-registration)
  for registration and rollback. Withdraw the marker under lock, preserve
  publisher proof, restore the matched set and verify the approved link
  count, inode, digests and gate as Munin before accepting recovery.
  Hold on drift. Do not restore an obsolete marker or replay suppressed alerts.

### Evidence and acceptance

The [historical review](../../../homelab-monitoring-observability/Munin/README.md#L105)
records confirmed problem and recovery arrivals even though the problem
attempt returned SMTP 450. Preserve single attempts after uncertain
outcomes. Reconcile provider and destination evidence before considering
another send. The [transport plugin](../../../homelab-monitoring-observability/Munin/master/plugins/ntp_transport_j2#L88)
reads a shared last-attempt flag. A later result can replace a failure.
Neither that flag nor its timestamp identifies a specific notification,
proves receipt or independently supervises the same failed route.

All 21 offline cases passed across `test_contacts.py`, `test_ntp_master.py`
and `test_ntpviz_health.py`, including refusal without retry, status,
scope, candidate integrity and partial publication recovery. No live
inspection or send. Current binding, isolation, full rebuild continuity
and specific ntpviz receipt remain unverified.

Munin to return a read-only check of the effective graph selection,
marker and protected inputs, suppression evidence, last submission and
an existing problem/recovery pair if available. Notification to correlate
the relay and downstream records and return listener constraints to W-034.
If history is insufficient, retain the gap for a natural transition or
explicit exception. Any controlled send requires separate approval.

## W-040 Pi-hole enrollment assessment

December 20, 2026. Migrate pihole00 first, then pihole0 after acceptance.
Aaron confirmed that Needrestart and Webmin package reports on both
hosts must use the fleet default apprise account through Mailrise.
Their observed external recipients are legacy settings. Change both
recipients with the default account so neither report goes to Mailgun.
Preserve SMART’s explicit apprise selection.
Neither host has completed fleet enrollment.

### Read-only inventory

Pinned SSH verified both inventory hostnames. Inspected package state,
service and listener status, mail directives and permissions, cron,
APT hooks, local scripts, service definitions and bounded journal counts.
No secrets or recipient values retained. No mail, endpoint probes, DNS
queries, jobs, package changes or service actions. Script searches cover
maintained and installed system locations. Dynamically selected callers,
actual recipient delivery and every possible user program remain unproven.

| Observation | pihole00 | pihole0 |
| --- | --- | --- |
| Inventory role and observed Keepalived addresses | Standby, 0 of 4 | Preferred, 4 of 4 |
| FTL, Unbound, Keepalived, Caddy, cron and smartmontools | Active, TCP and UDP 53 listening | Active, TCP and UDP 53 listening |
| Root Needrestart at 05:30 local | `/etc/cron.d/needrestart_check` | `/etc/cron.d/needrestart` |
| Root Webmin package report | 07:51 local | 03:57 local |
| sendmail links | Both sbin and lib resolve to msmtp | sbin resolves to msmtp, lib absent |

Both run Debian 12.15 ARM64 with msmtp 1.8.23-1. Neither has msmtp-mta,
mailutils or bsd-mailx installed. The sbin link lacks a package owner.
Preserve it and inventory its target before any package transaction.
No standard per-user msmtp overrides, forwarding files or mailrc were
found. The root-owned 0644 system configuration references a separate
0640 root-owned Mailgun secret with a dedicated group including the
operator. Retain protected lookup and verify required readers without
expanding membership. Do not blindly copy a root-only configuration over
a shared one. No configured msmtp log or recent tagged journal outcome
established delivery.

### Routing and exceptions on both hosts

| Consumer | Observed selection and disposition |
| --- | --- |
| System mail | Mailgun is the authenticated TLS default on 587. Root aliases to a Mailrise report address, other local names to external mail. Alias expansion cannot select the Mailrise account. Resolve external dependencies first, then use the [fleet default and aliases](../../../homelab-server-configs/msmtp/docs/FLEET_AUDIT_STANDARDIZATION_PROMPT.md) with root failures and unmatched local reports. |
| SMART | One active device entry per host invokes the [maintained mailer](../../../homelab-server-configs/smartmontools/scripts/mailrise-smartd) by explicit exec. Both mailers matched source. They select apprise directly, bypassing mailx and the default. Preserve device configuration, report recipient and account. Never enable startup tests as a side effect. |
| Needrestart | Both installed reporters differ from the maintained script, use an external address and call sendmail without a named account. Neither root job sets the fleet recipient, failure MAILTO or overlap lock. Replace the reporter and its one existing job together with the [rendered reporter](../../../homelab-server-configs/Needrestart/scripts/render-mailrise-reporter.py) and [guarded schedule](../../../homelab-server-configs/Needrestart/scripts/needrestart_check). Remove the older filename only as part of a verified single-job transition. Keep direct reports separate from cron errors. |
| APT | Both daily timers active. The pre-install apt-listchanges 3.24 hook uses the pager profile, text email to root and sbin sendmail. Classify normal change reports explicitly to avoid marking them as root failures. Qualify large and split reports. The separate post-invoke hook calls Needrestart 3.6. Its optional 600-mail session hook requires missing /usr/bin/mail. Determine whether user-session mail is wanted before adding a frontend. No active unattended-upgrades mailer observed. |
| Cron and administrative mail | Pi-hole maintenance, Munin node (explicit root), PHP, e2scrub and system run-parts can produce cron output. Root also schedules Webmin. Preserve job identities, deliberate suppression and root error handling. Sudo mail_badpass is configured. Check its effective mailer path on each host without inducing an authentication failure. |
| Webmin | Scheduled package mail targets the same external destination as the legacy fallback. Installed mailboxes mode 3 resolves sendmail through PATH. No explicit account selection was established. Set the scheduled report recipient to the fleet report address. Verify Webmin resolves sendmail through the default apprise account under its runtime identity. Preserve the schedule and avoid global wrappers. |
| HA and proxy alerts | Keepalived invokes its queue hook. Caddy worker path and timer, certificate and web health timers and sync failure hooks belong to W-030. [W-030 found the legacy hook outside the active configuration](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#legacy-callers). Do not change these HTTP paths, queues or virtual addresses during mail enrollment. |

The named apprise account already uses the fleet hostname-based sender
and unauthenticated Mailrise SMTP on port 8025. This crosses hosts.
The same-host exceptions proposed for W-038 and W-039 do not apply.
W-032 and W-034 must account for both source hosts and remote submission
controls. Preserve Mailgun TLS and its secret reference. Never put
passwords on an unprotected Mailrise connection.

### Serial migration and recovery plan

1. Server Configs to qualify both host variants offline with captured
   deliveries to a substitute only. Check account and alias precedence,
   report versus failure, real external recipients, SMART, large APT
   messages, cron errors, missing mail frontend and recovery. Confirm
   one schedule, one submission per intended event and no blind replay.
   Check for unrelated external callers. Review package impact
   separately if a package proves necessary.
2. Before each authorized change recheck identity, current roles, peer
   service and independent DNS answers over both families. Confirm
   console recovery and no conflicting package, cron or HA work. Stop
   on role drift or degraded redundancy. Preserve each host’s original
   files, links, ACLs, secret references, jobs and absence of files in
   protected recovery storage. Do not copy credentials between hosts.
3. On standby pihole00 stage the Webmin report recipient, Needrestart
   reporter and job, APT destination, aliases and default as a reviewed
   set outside active jobs. Validate effective routes without delivery
   under the actual sender identities. No DNS, proxy or HA restart or
   forced failover is required. Verify SMART still selects apprise.
4. Reassess every consumer after enrollment. Check DNS and HA continuity,
   next genuine scheduled execution, local submission, relay/provider
   outcome and destination receipt separately. Verify both Webmin and Needrestart reports reach the fleet report
   route through the default account. Verify cron failures use the failure
   route. Reserve explicit Mailgun selection for unrelated external mail. Use existing evidence or separately approved
   controlled sends. Hold pihole0 until standby acceptance and restored
   redundancy. Repeat against the preferred host’s own baseline.
5. On misrouting, duplicate jobs, failed acceptance or lost redundancy,
   halt the wave. Under approved recovery restore only the changed
   host’s matched mail configuration, links and schedules in reverse
   order. Recheck peer health, DNS, alias selection and a single job.
   Keep ambiguous deliveries for reconciliation. Do not replay messages,
   roll back the healthy peer or trigger package maintenance to test mail.

W-040 returns to W-033 after both post-enrollment reviews. The assessment
does not approve deployment, secret access expansion, test sends or
listener restrictions.

## W-040 offline qualification

December 20, 2026. Server Configs prepared [both Pi-hole profiles](../../../homelab-server-configs/msmtp/docs/PIHOLE.md)
using the maintained account, aliases, cron, guard and reporter.
Aaron requested an installation review on both hosts. The comparison
uses the retained inventory above. No further host access or delivery.
The protected lookup, installed files and runtime behavior still need
individual confirmation. These are candidates, not live bundles.

| Fleet expectation | Both hosts unless noted | Disposition |
| --- | --- | --- |
| Package-owned sendmail frontend on new foundation installs | Client installed, locally managed sbin link. Only standby has the lib link. | Preserve working links pending integrity, ownership, PATH, sudo, alternatives, listener and confinement checks. No msmtp-mta, mailutils or bsd-mailx addition. Recheck after package changes or rebuild. Do not enable session mail. |
| Named apprise and protected Mailgun | Apprise exists. Default and aliases differ. Exact Mailgun identities and lookup equivalence unverified. | Switch default and aliases together only after resolving external callers, account differences and protected reader access. Preserve Mailgun for explicit external use and SMART on named apprise. |
| Needrestart and Webmin reports via default | Both legacy destinations external. | Render one guarded root job, fixed report recipient, failure MAILTO and targeted Webmin change. Preserve Webmin action and schedule. |
| APT, cron and system mail | Package changes go to root. Root currently resolves to reports. | Change only apt-listchanges destination, route root failures and other local reports through fleet aliases. Preserve separate APT hooks, cron suppression and job identities. |

Existing templates alone could not show which SMTP envelope a sender
would use or whether an interrupted filename transition was reversible.
The [isolated check](../../../homelab-server-configs/msmtp/tests/pihole_offline.py)
uses two disposable Debian 13 x86-64 roots with msmtp 1.8.28, a loopback
capture server, synthetic baselines, substitute scan and no external network.
It stops at local submission. Installed Debian 12 ARM64 msmtp 1.8.23,
actual application runtimes, systemd limits and remote delivery remain
outside this proof.

- Both hostnames passed sender expansion, default selection, explicit
  SMART, report versus failure aliases, representative Webmin and cron,
  large APT input and two pre-split parts. This does not prove provider
  splitting or delivery. A plain external recipient still selected Mailrise.
- A first named Mailgun pretend check failed because it invoked the
  missing password lookup. The isolated repeat with a disposable value
  selected Mailgun with TLS. Never exercise that lookup with host
  credentials during a metadata review.
- Quiet and actionable scans, direct failure, missing frontend, cron
  error output and drift refusals passed. The reporter can submit one
  direct failure and cron can separately report a failed guard. Review
  both outcomes under [W-044](WORK.md#contact-evidence) before any replay.
- The standby ran first. Unhealthy pair and premature preferred admission
  were rejected. Reversing every applied prefix restored original bytes,
  modes and absence across seven standby and eight preferred transitions,
  including the old filename. SMART stayed intact. DNS state and standby
  acceptance were test inputs. This proves neither live HA nor restoration
  of host ACLs, ownership or concurrent edits.

**Next check under W-040.** Server Configs owns the pre-deployment review
of both clients and remaining sender dependencies. Require sanitized
comparisons, actual guard support, one job, explicit exceptions, confirmed
peer readiness and a reviewed per-host recovery set before deployment.
Hold the preferred host for standby acceptance. W-033 needs both delivery
reviews. W-034 retains listener decisions and W-030 retains HA alerts.
No additional package or service action, publication or test send approved.

## W-044 Delivery evidence

December 21 offline reconciliation. Retry a proven pre-submission failure
with bounded attempts and the same event identity. Once a request may have
left the sender, retain it across restarts and compare provider and destination
evidence. An API status, durable local marker and human acknowledgement answer
different questions. No automatic resend on ambiguity. Aaron decides any
exception or separately scoped recovery with the owning service.

| Case | Evidence and recovery decision |
| --- | --- |
| [Kuma W-036](#w-036-read-only-verification) and [W-043](#w-043-discord-evidence) | Six HTTP 424s. Four Discord posts (one DOWN and three UP), two DOWN absent in the window. Pushover and Mailgun each logged six connection errors. No unique monitor mapping or human acknowledgement. Monitoring must preserve the original events and verify independent coverage. No replay of the six or inferred per-monitor resend. |
| [Windows W-037](#w-037-windows-synchronization-assessment) | The [handler](../../../homelab-scripts/windows/wsl-code-directory-sync/github_reposync_apprise_notify.ps1) saves the processed key after HTTP 200. A failed save or scheduler restart can repeat an accepted event. Installed keys do not prove downstream receipt. Scripts must persist an attempt before submission, reconcile the same key after restart and distinguish a new completion, including overlap. No task rerun to recover a missing key. |
| [Container updates W-038](#w-038-svmf-container-update-sender) | The [sender](../../apprise-api/scripts/notify-container-updates.sh) retries non-200 and transport errors alike. A delivery label records API success only. Notification must distinguish a failed connection from timeout or partial delivery and preserve unresolved identity across scheduled runs. No provider receipt inferred from the label. |
| [Munin W-039](#w-039-munin-and-ntpviz-local-smtp) | The [sender](../../../homelab-monitoring-observability/Munin/scripts/ntp_mailrise.py) makes one SMTP submission. The problem returned 450 despite confirmed arrival. Recovery also arrived. Preserve both, do not resubmit. Monitoring must keep distinct problem and recovery evidence because the last-attempt flag can be overwritten. |

[Caddy W-059](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-059-offline-engineering)
applies the same rules to a separate queue. It supplies no missing receipt
for these four cases. Keep W-044 open until the owners verify handling or
Aaron accepts an explicit exception. W-045 and W-046 cover failures before
a submission exists. No production action, send or retry authorized here.

## W-040 installed profile verification

December 20. [Foundation W-001](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/RESULT.md#december-20-paired-verification)
verified both hosts over pinned SSH. The mail configuration fits the
legacy input expected by the [offline profile](../../../homelab-server-configs/msmtp/docs/PIHOLE.md).
Do not deploy it yet. Neither host can currently enforce the guarded
Needrestart schedule. Foundation W-002 owns that prerequisite.

| Path | Verified on both hosts | Required disposition |
| --- | --- | --- |
| msmtp | Installed 1.8.23 binary matched local package checksum. Sbin sendmail links resolve to it without package ownership, diversion or observed alternative. Only standby has the lib link. No msmtpd unit. AppArmor profile present, module reports disabled. | Preserve links and package set. Do not depend on profile enforcement or install an additional MTA. Recheck after package or confinement changes. |
| Accounts | Active directives matched the expected legacy order and protected lookup exactly. System configuration and aliases root-owned 0644. Secret directory 0750 and file 0640 under the expected group with only pi explicitly listed. No extended access ACL on checked paths or standard user overrides found. | Retain reader permissions and named Mailgun. No lookup executed or credential read. Switch default and both aliases only with consumer corrections. External callers must explicitly select Mailgun. |
| Webmin | Mail system 3. Configured PATH resolves to msmtp through sendmail on both. One external package recipient, action 2. | Change only sched_email to the fleet report address. Preserve root ownership, group ID 2, mode 0600, TLS settings, schedule and action. Runtime invocation and receipt remain open. |
| Needrestart | One root job per host, expected filename and command, legacy recipient and sendmail invocation. No fleet observer. | Qualify 2712 list-only and actual guard limits. Preserve a single 05:30 job and failure capture. No mail frontend addition. |
| APT and system mail | Pager, text, root email, listchanges and separate post-invoke hook. Sudo compiled sbin mailer, mail_badpass and no observed mailer override. Root and fallback aliases match the legacy shape. | Change APT report recipient. Direct root failures and other local reports through fleet aliases. Preserve suppression. Do not provoke failures or run package jobs. |
| SMART | One registered NVMe, matching mailer and explicit report destination, no startup test. | Preserve named apprise and device policy. Verify actual delivery separately. |

The bounded local script and service scan identified the two known
direct senders. It cannot exclude dynamic recipients or prove runtime
selection. Verify effective sender context before cutover. No credential
evaluation, test mail or deployment occurred. Use the [serial plan](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/PLAN.md#serial-remediation-and-recovery-proposal)
and retain the W-033 return after both real delivery reviews.

## W-040 standby package

December 20, 2026. W-008 supersedes the earlier controller hold for
pihole00 only. Server Configs owns the [attended transaction](../../../homelab-server-configs/msmtp/docs/PIHOLE.md#w-040-standby-transaction).
Aaron authorized preparation only. No host contact or real delivery.
No dependency, Webmin access, update policy, SMART or DNS change.

The original in-memory exercise could not establish backup integrity,
ownership, interruption recovery or protection against repeat deployment.
Use the existing disposable mail lab for those questions and stop at
file and envelope checks. Keep the separate Bookworm lab for systemd.

- Networkless Podman with synthetic legacy files and a substituted kernel
  release exercised the actual prepare, apply, verify and recover paths.
  All nine prefixes from zero through eight replacements restored originals
  or absence, including root group 2 mode 0600 for Webmin. Wrong boot,
  bad receipt, unexpected mode, alternate cron symlink, concurrent edit
  and replay refused. Preferred simulation remains profile-only.
- Local SMTP capture with Debian 13 msmtp verified fleet routing, explicit
  SMART, cron, reports, failure handling and the named external account
  selection with a dummy secret. No external transport exercised.
- Observer suite passed 25 tests. Isolated Debian 12 systemd 252.39
  exercised the guarded schedule command with a substitute scan and file
  mail sink. Healthy was silent, pending produced one report and exit 7
  produced one direct failure plus cron diagnostics. Guard recovery and
  cleanup passed. Neither lab proves target behavior.

Notification retains the private W-040 reference
`pihole-w040.fP5V9aZH` for candidate verification and recovery through
acceptance and explicit retirement review. It contains no original host
mail files. The helper renders recipient edits on the admitted standby.
Require fresh local comparison and recheck absence, parents, metadata,
effective sender context, package state, pair health and recovery before
the switch. Hold on drift. Runtime consumption, actual delivery and DNS
continuity require separate live evidence. W-040 retains those checks
before Foundation W-011. Return both host results to W-033. W-044 owns
uncertain delivery handling. No reminder is due before deployment.

## W-040 standby preparation stop

December 20 CST. Aaron approved the reviewed first package for attended
pihole00 enrollment and conditional recovery. Console coverage confirmed.
Two local quoting failures occurred before remote staging. Checked the
archive and both parsers and used one argument vector for the transfer.
All 11 runtime files verified on standby. Boot continuity, 0/4 standby
and 4/4 preferred VIPs, services, memory, package window, SMART and mail
baseline checks passed. The five-minute Munin APT entry has no enabled
plugin. Both direct resolvers and VIP passed UDP and TCP checks. HTTPS
checks passed on both families. All 34 paths passed before and after.

Prepare rejected the full APT file before writing a backup. No apply,
recovery, producer, test, restart or peer write. The old job remains.
The original inventory filtered five active lines out of nine. Treat
this as an assessment defect. No evidence of an operator change.
The revised check binds the exact nine lines. The lab verified only the
recipient changes, rejected changed news selection and an extra directive,
and restored all nine prefixes. The original guard tests still cover
unchanged runtime sources. Native prepare, application, rollback if
needed and delivery remain unproved.

Server Configs owns the protected first runtime and empty host state
under the [successor procedure](../../../homelab-server-configs/msmtp/docs/PIHOLE.md#december-20-preparation-stop).
Keep the first runtime through explicit retirement. Notification retains
private receipts under `pihole-w040-live.6GPC3Myu` and the corrected
candidate under `pihole-w040b.oCXcqlIW` through acceptance and explicit
retirement. No active observation or reminder is due. Schedule the
waking review only after a successful switch. Preserve W-011 hold.

## W-040 standby deployment

December 20, 2026, 16:25 CST. Aaron approved the corrected standby
package, reconciliation, empty state removal, ordinary scheduled
notifications and conditional recovery. Console coverage confirmed.
Both archives matched their review identities. The original staged
runtime matched the first manifest. Retained it unchanged. Removed
only the empty verified state directory. Staged all 11 corrected
runtime files separately and verified them. Rechecked the admitted
boots, role, package window, capacity, SMART and full mail settings.

Verified the protected backup receipt, seven input files and missing
helper directory before one apply. All eight installed identities and
permissions passed. The 2712 list-only profile and fleet recipient
changes preserved the other APT settings, direct Webmin configuration,
07:51 action 2, automatic update timers, SMART hook and sendmail links.
No credential evaluation, test send, service restart or recovery.
The preferred node received no changes.

- All 34 DNS and HTTPS checks passed before, around and after the switch.
  Preferred held four VIPs and standby held none. Both remained healthy.
  These samples cover HTTPS endpoints, not authenticated browser sessions.
- Cron logged a reload and one guarded 05:30 job remains. The installed
  non-producing diagnostic passed with KSTA 1, 31,948,800 bytes peak,
  zero swap and no residual transient units. The producer was not forced.
- Notification retains private reference `pihole-w040b-live.Ar742iks`
  for admission, execution, native checks and reminder receipt. Server
  Configs retains both protected runtimes and /var/lib/pihole-w040
  originals and diagnostic through acceptance and explicit retirement.
  Execution consumed. Never replay the operation.

### Retained review

Aaron to resume Codex December 21 at 08:15 CST after both scheduled
events. No console attendance needed. Persistent journal and prior
daily job records support this interval. Apprise accepted one check-in
through the approved destinations. Definition, capacity and exact UTC
occurrence verified. Delivery remains unconfirmed. If missed, check
retained records promptly, record gaps and await the next natural event.
Use the [reminder procedure](../../supervision/README.md#timed-operator-check-ins)
to reconcile scheduler and Discord before cleanup. The reminder cannot
resume Codex. Continue read-only verification within scope. No job replay,
test or preferred change. Keep W-011 held until standby acceptance.

## W-040 December 21 review

**Partial. Standby delivery not accepted.** Notification returned the
[hold to Foundation W-011](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-standby-delivery-decision).
December 21, 2026 CST. Pinned SSH confirmed standby and relay identities.
Both resolvers returned the expected standby A and AAAA records over
IPv4 and IPv6 in eight current lookups. These do not establish continuous
DNS health during the jobs.

| Event | Evidence | Limit |
| --- | --- | --- |
| Needrestart 05:30 | Cron launched the guarded producer at 05:30:01. The transient unit finished and deactivated successfully. No residual guard directory. | The failure text in the cron command is conditional. No retained producer receipt or attributable SMTP result. Five shared Apprise successes and five Discord posts cannot identify this sender. |
| Webmin 07:51 | Cron invoked the update job at 07:51:01. The session closed at 07:51:05. Action 2 and the fleet recipient were present. | No job exit or report decision established. No Mailrise or Apprise entries in the 07:50–08:01 window and no matching Discord post. |
| Check-in 08:15 | Unchanged receipt fields, one successful scheduler run at the expected due time, no next occurrence or competing run. One Discord DNS check-in at 08:15:00 matched the receipt. | Routine channel delivery confirmed. Human reading and other destinations unverified. [W-028 verified retirement](#w-028-december-21-retirement) after this review. |

Mailrise logged one unconfigured legacy recipient at 05:30:05. It
matched neither standby fleet route. No sender was identified. W-034
owns source attribution from existing records before listener changes.
Do not assign the rejection to either Pi-hole by timing alone.

W-040 remains open. At the next naturally generated report, correlate
the producer decision, SMTP result, relay and destination separately.
A quiet run cannot qualify delivery. SMART, APT and failure routes
remain unobserved here. No replay, send, scheduler edit or host change.
Notification retains private markers and readback under
`pihole-w040-review.PQ81lLgO` through delivery disposition and W-028
retirement. Preserve the original creation receipt.

## W-028 December 21 retirement

The initial preview used the response envelope instead of its limits
object and stopped before deletion. After checking the response shape,
Notification preserved the creation receipt and recorded closure in a
private copy. The cleanup preview matched only the W-040 receipt.
The host boot, definition, successful execution and full scheduler
snapshot matched again immediately before the exact-ID deletion.
The scheduler returned HTTP 204. Readback confirmed absence, unchanged
boot and three unchanged other definitions. Usage fell from four to
three of 100. Retain the preview and retirement receipt with the W-040
review through delivery disposition. No further action for this check-in.

## W-034 recurring recipient rejection

Mailrise rejected the same legacy destination at 05:30:05 CST on each
of December 18–21. Three occurrences predate standby enrollment on
December 20 in the afternoon. The error has no peer marker. Neither
timing nor the recipient identifies a sender. The standby producer
unit finished before the last rejection. Its configured report and
failure recipients differ from the rejected address.

Notification owns attribution. Compare existing sender-side 05:30
receipts with the effective recipient and selected transport, starting
with the [fleet sender inventory](../../apprise-api/docs/FLEET_SENDERS.md). Require a
matching rejection and source before assigning a correction. If those
records are unavailable, scope the smallest observation of a natural
submission with the sender owner. No retry or listener change.
Keep the private comparison with the W-040 evidence through W-034
disposition. This finding neither proves nor disproves standby delivery.

## W-040 controlled Needrestart report

December 21, 2026, 11:10:48–49 CST. Aaron authorized one labeled
standby test. The installed reporter matched the fleet renderer and
the account configuration matched source. Verified the sendmail link,
root override absence and running relay services. The installed
`--test-notification` branch exited zero with no stderr. It bypasses
the scan and uses the reporter’s normal send function. No retry.

One Apprise request in the surrounding window returned HTTP 200.
Apprise reported Discord and Pushover sends. Discord history showed
one matching Mailrise and Apprise post within the invocation. The reader
does not expose the subject. No Mailrise error appeared. Accept the
direct Needrestart test path through Discord. No human acknowledgement
or independent device receipt established. This cannot identify a
05:30 message or exercise cron error handling.

Webmin's installed package updater exposes debug handling, with no
equivalent test-only option found. Never invoke it as a mail probe.
[Foundation W-011](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-controlled-report-return)
still needs the remaining delivery and HA evidence.

## W-034 Pi 4 attribution

**Probable source of the recurring rejection: cron on j2-svpi4mf.**
The December 21 comparison covered both Pi-holes, both NTP nodes,
svmf, the Pi 3 and Pi 4 monitoring hosts and the Jetson. Pinned reads
compared the exact rejected address privately with active Needrestart
settings and aliases. The Pi 4 has two distinct paths.

- The reporter targets the fleet address directly. Its bare root cron
  entry has no MAILTO or successful-output suppression. The reporter
  prints routine diagnostics. Cron can mail that output to root even
  when the direct report succeeds.
- Sendmail resolves to msmtp. Its default selects Apprise via Mailrise.
  The only active alias is a fallback to the exact rejected recipient.
  The schedule, reporter, aliases and account files predate December 18.
  The preferred Pi-hole also uses the legacy recipient but defaults
  to Mailgun. The relay host has a matching fallback but its Needrestart
  schedule specifies fleet recipients.

On December 19, 20 and 21 the longer root cron session ended within
four milliseconds after each Mailrise rejection by recorded clocks.
December 18 had no matching Pi 4 journal records. No source address,
message ID, clock offset measurement or sender transaction log links
the events conclusively. Do not attribute by timing alone.

Notification owns correlation. Seek a source-tagged SMTP rejection
or an independently recorded sender result at the next natural event.
Server Configs owns qualification against the [fleet schedule](../../../homelab-server-configs/Needrestart/scripts/needrestart_check)
and [alias policy](../../../homelab-server-configs/msmtp/docs/FLEET_AUDIT_STANDARDIZATION_PROMPT.md).
Review other alias users before changing shared defaults. Verify routine
output suppression, direct delivery and failure reporting separately.
No change to the listener, alias file or cron job was made.

Notification retains private comparisons and test markers under
`notification-w034-w040.WLRaK4st` through both dispositions.

## W-034 Pi 4 offline qualification

The Pi-hole fixture changes the default account and replaces a legacy
reporter. The Pi 4 already selects Apprise and has a fleet report address.
Reuse the isolated SMTP sink to compare the bare job with the fleet cron
shell and vary aliases independently. Stop after observing envelopes,
success suppression, failure output, overlap and reversal. This cannot
identify a historical SMTP peer or certify installed consumer settings.

December 21. **Pass for the standalone candidates.** The
[Pi 4 procedure](../../../homelab-server-configs/msmtp/docs/PI4.md)
used real msmtp 1.8.28-3 in an isolated container. The bare reporter
produced routine output that the simulated cron submission routed to
the legacy fallback. With the fleet shell and unchanged fallback, a
quiet scan produced no mail and a failure preserved status 7 and both
failure signals. With the proposed aliases, the report case produced
one direct envelope and no cron output. Contention returned nonzero
with a diagnostic and no producer mail.

Root moved to failures and another local user to reports. Explicit
report envelopes for representative APT, SMART and Webmin callers
stayed on the report route. An explicit external address remained
external at the default relay. Named Mailgun selected TLS in pretend
mode with a dummy secret. Alias restoration recovered the old routing.
Both Pi-hole regression profiles passed.

The sink records addresses and accepts them. It cannot reproduce the
actual rejection or establish consumer delivery. No installed user or
application audit, daemon scheduling, guard acceptance or target change
occurred. Prioritize the schedule independently. Before changing aliases,
Server Configs must reconcile each consumer, especially ordinary reports
addressed to root. Notification retains attribution and delivery checks.

## W-040 Webmin GUI test

The earlier review checked only the package updater. Webmin 2.680 in the
retained package includes the [GUI mail test](../../../homelab-server-configs/msmtp/docs/PIHOLE.md#webmin-mail-transport-check).
The form invokes test_sendmail.cgi, which calls send_text_mail and then
send_mail. The package updater calls send_mail separately. Verify the
installed GUI and transport, then reconcile a labeled report with the
relay and destination. Keep scheduled report and cron failure evidence
separate. The offline review did not contact Webmin or send a message.

## W-040 standby access hold

December 21, 2026, 11:30 CST. **Live checks blocked before submission.**
The shell could not resolve the standby or relay names and denied the
standby SSH socket before connection. The isolated browser tab request
required unavailable tool approval. No login or send occurred. Discord
history was readable but there was no new submission to correlate.
The [prior Needrestart test](#w-040-controlled-needrestart-report) stands.
The [offline checks](#w-040-offline-qualification) cover failure output
and representative envelopes only. Neither a service outage nor a failed
delivery was established.

Resume with existing access from a network-enabled workstation session.
Verify the standby identity and current routes before sending. Use the
[Webmin form](../../../homelab-server-configs/msmtp/docs/PIHOLE.md#webmin-mail-transport-check)
and a distinct labeled cron diagnostic. Correlate each with the relay
and destination. Distinguish a synthetic MAILTO submission from an
observed daemon-generated diagnostic. Do not force an update or a scan
failure. Keep package reporting separate. Reconcile ambiguous results
before retrying. [Foundation W-011 remains held](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-standby-access-hold).

## W-040 standby routing decision

December 21, 2026 CST. **Pass for standby mail routing.** Return to
[Foundation W-011](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-standby-routing-return).
This resolves the access hold. Retain the earlier scheduled launch
observations and direct Needrestart test. The December 21 check-in
remains retired.

Pinned SSH confirmed the standby identity. The installed Webmin 2.680
test and package updater share the mail delivery function. Verified the
package recipient, active guarded job, report and failure destinations,
sendmail link, Apprise default and relay services. The browser connector
lacked Chrome. Aaron signed in privately using isolated Chromium.
Direct page navigation returned a security warning. Navigation through
the authenticated Webmin Configuration menu worked. Verified the
standby hostname, used only the test form, logged out and closed the browser.

| Controlled send | Local result | Relay and channel |
| --- | --- | --- |
| 11:35:12 Webmin | Sending Email reported the labeled message sent to the configured fleet report destination. | One Apprise HTTP 200 with Discord and Pushover send markers. One matching DNS and Mailrise Discord post at 11:35:13.080. |
| 11:36:17 cron diagnostic | Root invoked the installed sendmail link once with the cron binary’s arguments and the actual job MAILTO. Exit zero, empty stderr. | One Apprise HTTP 200 with Discord and Pushover send markers. One matching DNS and Mailrise Discord post at 11:36:17.570. |

No Mailrise errors appeared in either window. The second post's FAILED
marker is consistent with the synthetic failure text. It does not prove
provider severity. Discord evidence covers time and topic correlation.
No human reading or independent Pushover device receipt was established.
The attempts to locate Mailrise parser code did not establish its suffix
implementation. The actual failure address delivered successfully.

Current paired checks found six active services per host, all four VIPs
on preferred and none on standby. Both nodes and shared DNS returned the
expected proxy records in all 24 UDP/TCP and IPv4/IPv6 checks.
This is point-in-time evidence. No failover or recovery exercise occurred.

No job was added, replayed or forced to fail. The test covers cron mail
routing, not native daemon generation. The GUI test does not attribute
the earlier scheduled package event. Reconcile actual events when
available. Keep SMART, APT and other unobserved consumers separate.
Notification retains private timing, routing and continuity markers in
`w040-live.GzHiW6RM` until both host reviews and W-033 disposition.

## W-040 preferred handoff

December 21. [Foundation W-011](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-preferred-guard-acceptance)
accepted native guard enforcement. Cold return remains with W-016.
Server Configs can qualify mail without interrupting either peer. Check
the preferred original /etc/cron.d/needrestart, both sendmail paths,
aliases, APT and Webmin producers. Preserve SMART and external Mailgun
routing. Prove exact recovery and one job under the [Pi-hole procedure](../../../homelab-server-configs/msmtp/docs/PIHOLE.md).
The standby installer excludes preferred. No preferred deployment approved.

## W-041 Pi 4 notification still active

December 21, 2026. Aaron reported an Apprise SelfTest notification at
13:09 CST. The j2-svpi4mf journal records the matching JMicron NVMe
log count increase at 13:09:33 and successful hook submission one second
later. On December 19 the same count returned to zero at the next poll.
That cleared the warning state. The alert rule remained enabled.

Read-only inspection confirmed the inherited DEVICESCAN mail rule,
Debian runner and 10mail hook. One physical USB disk was visible. The
retained journal did not establish the full registered device list.
The installed 7.5 package matches the [pilot baseline](../../../homelab-server-configs/smartmontools/docs/PRODUCTION_BASELINE_REVIEW.md).
No matching kernel storage errors appeared from 13:00 through inspection
and the ext4 error count was zero. The [bridge log caveat](../../../homelab-server-configs/smartmontools/docs/JMICRON_NVME_PROFILE.md#self-test-log-interpretation-on-affected-bridges)
remains relevant. Neither disk failure nor a parsing artifact is confirmed.
No self-test, device command, send or configuration change occurred.

Storage owns retirement. DEVICESCAN covers more than this warning class.
Verify device and alert scope before changing it. Preserve other warnings,
disk monitoring, the shared recipient and both Pi-hole senders. Check the
next natural poll for persistence independently. Retain private Pi 4
journal and configuration evidence through retirement verification.

## W-041 pilot mail retirement

December 21. Aaron requested retirement of the reported Pi 4 notification
while retaining monitoring and unrelated warnings. Storage matched the
reported drive to the private smartd state and confirmed the sole active
Debian mail hook. The [pilot exception](../../../homelab-server-configs/smartmontools/docs/ALERT_DELIVERY.md#pi-4-pilot-exception)
now suppresses only SelfTest for this host, recipient and drive. This
includes genuine increases of that class. Review the journal separately.

The first apply saved the original but compared the hook inode with
the configuration inode. Independent readback confirmed the unchanged
hook and matching private backup. The corrected check bound the actual
hook. Atomic replacement and readback passed. The service retained its
PID, start time and boot. Policy and runner identities were unchanged.
Seven checks on the actual hook substituted the final mail command.
Only the selected warning was quiet. Health, error count, log read
failure, another address, another disk and missing identity still reached
the mail command. No send, disk command, restart or reload was needed.

The next natural event provides live confirmation. No new recipient
receipt is claimed. Storage retains private Pi 4 inspection, decision,
backup and readback evidence through the next hook upgrade or reversal.
The underlying JMicron log interpretation remains a storage question.

## W-040 preferred qualification

December 21. Server Configs qualified the
[preferred transaction](../../../homelab-server-configs/msmtp/docs/PIHOLE.md#preferred-transaction)
after standby delivery and [native guard acceptance](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/RESULT.md#w-011-preferred-guard-acceptance).
The earlier preferred test copied files directly. It could not verify
that the real installer would restore the old cron name after interruption.
The shared standby helper now requires explicit preferred selection,
binds receipts to host, boot and kernel and handles a removed file.

Read-only inspection of j1-svpihole0 confirmed one legacy 05:30 job,
the 2712 kernel, the expected account directives and alias shape,
APT news to root, Webmin action 2 at 03:57 and the SMART hook.
The msmtp binary matched its package. Webmin and crontab search paths
resolve to msmtp. Sudo uses the sbin mailer. There is no lib link.
The first Webmin check used the general configuration. The mailboxes
configuration confirmed selector 3. Munin cron explicitly uses root,
so its diagnostics will follow the failure alias. No conflicting external
caller appeared in the inspected paths. Dynamic callers remain possible.
No credential contents were read or password lookups executed on the host.

The [network-isolated suite](../../../homelab-server-configs/msmtp/tests/pihole_offline.py)
exercised the nine preferred changes at ten recovery boundaries, including
the gap between filenames. It restored originals, metadata and prior
absence. Wrong host, boot drift, conflicting files, concurrent edits and
replay were rejected. Standby passed nine boundaries. Pi 4 regression
passed. Local SMTP envelopes covered reports, failures, aliases and SMART.
Explicit Mailgun selection used a dummy credential in pretend mode.

This qualifies the transaction against the inspected layout. No host
writes, live sends or deployment occurred. Server Configs retains the
private December 21 preferred inspection and test receipts through
enrollment review. Review the exact bundle, pair, original files and
quiet window before seeking deployment approval. After deployment check
the installed guard, one loaded job, actual routes and delivery. Preserve
the separate natural report review. W-016 does not block this mail change.

## W-040 preferred release review

December 21, 2026 CST. Server Configs prepared one preferred-only
candidate for j1-svpihole0. Both Pi-holes share the
[fleet target](../../../homelab-server-configs/msmtp/docs/PIHOLE.md#fleet-target).
Compared with the deployed standby bundle, only the transaction helper
changed among the eleven runtime sources. The live standby account,
aliases, policy, reporter, guard, cron file and SMART hook matched the
seven shared outputs by content. Webmin and APT report recipients
matched. Keep maintenance times staggered. Preferred retires the old
cron name and installs the same guarded 05:30 job. No new local link.
[Foundation W-005](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/WORK.md#mail-frontend-convergence)
retains package ownership on both hosts. Caddy cold start remains independent.

At 15:29–15:31 both pinned hosts had stable boots, active services,
successful sync results and expected four/zero ownership. Direct and
shared dual-stack DNS and HTTPS passed. No conflicting writer appeared.
Webmin runs at 03:57 and 07:51, and the next APT timers were after 21:00.
The initial default SSH account failed. The documented pi account worked.
A quoting error interrupted the first writer check. A clean read confirmed
the writer and baseline results. Repeat admission at execution.

The private December 21 W-040 preferred review archive binds the
preferred baseline, runtime list and execution review. Server Configs
retains it with the inspection receipts through acceptance and recovery
review. Foundation verification passed before and after sealing for 21
manifest entries. The verifier checks provenance and integrity. It cannot
establish live safety or delivery. Reviewed phase commands invoke the
bound helper with explicit preferred selection. The transaction tests
covered interrupted recovery and all 25 guard tests passed.

Aaron owns one attended deployment decision. Before staging verify the
retained identity, console fallback, both peers, current boot continuity
within the operation, originals and at least 30 minutes clear of writers.
Follow the [transaction and recovery procedure](../../../homelab-server-configs/msmtp/docs/PIHOLE.md#preferred-transaction).
Check one loaded job, guard diagnostic, protected external mail,
Webmin, Needrestart and cron submission, relay and receipt. Reconcile
uncertain delivery before retry. Return evidence to W-005 and W-033.
Natural reports remain event-triggered. No host changes or sends occurred.

## W-040 preferred deployment

**December 21, 2026 CST. Preferred mail installed and controlled routing
accepted. Scheduled execution remains open.** Aaron approved one attended
release and conditional recovery. Server Configs consumed the
[reviewed candidate](#w-040-preferred-release-review) on j1-svpihole0
at 15:38. No recovery, replay, package operation, restart or HA change.
The private seal, admission and standby comparison passed. The saved
receipt matched the original and candidate checks. All nine changes
verified. Both hosts now use the same seven fleet files and report
destinations. Webmin maintenance stays staggered.

The installed diagnostic accepted the kernel and guard with a 29.36 MiB
scan peak under the 96 MiB limit. All 221 rounds per target passed for
preferred, standby and shared DNS and HTTPS. Final checks confirmed
stable boots, healthy synchronization and four preferred VIPs. Cron
was active with one canonical job at 05:30. No explicit reload marker
was found. Confirm daemon pickup from the next launch.

| Controlled check | Preferred result | Discord correlation, CST |
| --- | --- | --- |
| Webmin 2.680 test form | Report address confirmed, GUI reported sent | 15:40:15.951 |
| Needrestart built-in test | Exit zero, empty stderr, no producer scan | 15:40:31.709 |
| Synthetic cron diagnostic | Installed sendmail and actual MAILTO, exit zero, empty stderr | 15:40:40.077 |

Each window contained one Apprise HTTP 200, Discord and Pushover send
markers and a single matching Discord timestamp. No Mailrise errors
appeared. Only Needrestart had topic markers. The synthetic diagnostic
carried a failure marker. Correlation does not prove exact message
content, Pushover device receipt, a natural failure or scheduled output.
Return both controlled routing results to W-033 and
[Foundation W-005](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/WORK.md#mail-frontend-convergence).
Package ownership and Caddy cold start remain separate.

Server Configs retains the December 21 preferred review archive and
private W-040 live receipts under `w040-preferred.XRhLSNDi/live`
through acceptance and explicit disposition. Preserve root-only
`/var/lib/w040-preferred-source` and `/var/lib/pihole-w040` on preferred
for verification and recovery review. Do not replay. The browser connector
lacked Chrome. W-040 used isolated Chromium, signed out, closed it and
retired `.local-workspaces/w040-preferred-browser` after receipt readback.

### December 22 preferred review

Aaron to resume Codex at 08:15 CST without console attendance. Notification
to inspect retained Webmin 03:57 and Needrestart 05:30 evidence, including
cron launch, guard outcome and any submissions. Match relay and destination
only for generated mail. Persistent journal history covers the interval.
If missed, inspect promptly and retain any gap for the next natural event.
No replay. Return results to W-005 and W-033.

W-028 verified one enabled Apprise check-in, full readback, capacity
and exact 14:15 UTC occurrence. The private creation receipt is in the
live evidence directory. Delivery remains unconfirmed. Reconcile the
scheduler and Discord before [retirement](../../supervision/README.md#retire-completed-codex-reminders).
The reminder does not start Codex.

## December 22 scheduled review

W-040 returned to W-033 and [Foundation W-005](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/WORK.md). Preferred Webmin launched at 03:57:01 CST and cron closed at 03:57:05. No Mailrise entry in 03:56–04:08. One shared Apprise 200 cannot prove a package report. At 05:30:01 the guarded command launched and the transient measurement unit completed. Cron closed at 05:30:02 with no residual guard directory at inspection. Neither a producer exit nor a mail decision survived. Five shared API successes and five Discord posts do not identify this sender. W-034 retains one unattributed Mailrise rejection. Correlate the next natural report and any actual cron failure separately. Do not replay.

W-028 check-in review closed. The unchanged preferred definition had one successful execution at 08:15 CST, no next run and no competing definition at that time. Discord recorded one check-in at 08:15:00.315. This verifies the channel only. Notification retains private portfolio-dec22 scheduled, relay and retirement evidence through acceptance and authorized disposal.

### W-028 preferred retirement

The private preview found one qualifying ID out of four. The bound svmf boot, full list, limits and execution record matched immediately before the exact deletion. HTTP 204, three of 100 slots used and all three other definitions unchanged. Preserve the older test for manual ownership review.

## Weekly sender DNS return

December 22. [Nautobot](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#weekly-sender-readiness) confirmed NXDOMAIN through the normal resolver. The direct TLS control passed on both proxy VIPs. Both DNS owners returned NXDOMAIN through Unbound and Pi-hole. [DNS candidate and recovery](../../../homelab-dns/Unbound/docs/host-record-deployment.md#apprise-weekly-sender-readiness) prepared. Network-disabled Unbound validated the exact baseline plus the two additions, returned both expected answers with TTL 300 and preserved both canonical proxy PTRs. DNS acceptance precedes sender replacement. Do not repeat the inactive credential operation. The [Caddy W-062 assessment](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#administrative-access-qualification) identifies possible verifier exposure. Resolve that risk before client activation. Keep W-022 and W-035 sequenced behind confirmed weekly delivery. Notification retains private portfolio-dec22 weekly and DNS readbacks through service acceptance and authorized retirement.

## December 22 incident handoff

W-022 reviewed the maintained runner against [Monitoring W-021](../../../homelab-monitoring-observability/changes/2026-12-19-independent-operation-supervision/RESULT.md#december-22-coverage). The dispatch unit loads monitoring-supervision and the operation-specific incident grant separately. The adapter validates scope, claims once and requires authenticated replies. Retain unknown submissions and reconcile by operation, role, reason and challenge. HTTP success cannot clear an incident. Six local delivery tests passed.

The [account registry](../../apprise-api/docs/FLEET_SENDERS.md#shared-monitoring-host) is review-only. The weekly pairing helper accepts only the Nautobot username and filename. Do not reuse its staging command or broaden its wildcard. The next wave needs a separate exact monitoring-supervision.users import on both edges, only the approved Monitoring source pair and the dispatcher credential. Keep Kuma absent. Verify rejection of wrong accounts and sources and preservation of weekly access before controlled incident delivery. Require DNS return, weekly acceptance, administrator reply verification and separate authority first.

## Weekly DNS acceptance

December 22. [DNS acceptance](../../../homelab-dns/Unbound/HISTORY.md#december-22-apprise-proxy-dns) cleared NXDOMAIN. The Nautobot service account verified the expected A and AAAA and TLS 1.3 without an HTTP request. Credential pairing, administration protection, replacement and actual delivery remain separate.

## Weekly replacement handoff

December 22. DNS and service-user TLS are accepted. The Nautobot replacement playbook passed syntax validation. Caddy W-062 [stopped in isolated recovery](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#recovery-reassessment). W-015 remains on the installed sender. No dispatch or timer change. W-034 receives only offline provisioning evidence until W-030 completes native acceptance.

## W-062 recovery return

December 22. [Isolated systemd recovery passed](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#native-recovery-result). Keep the W-015 sender and W-034 migration holds until the production administration boundary is accepted. No credentials or deliveries changed.

## Paired administration qualification

December 22. Caddy [passed isolated standby-first activation and recovery](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#paired-integration-result). W-015 and W-034 still await production administration protection. No send, provisioning, migration or listener authorization follows from these tests.

## Weekly sender replacement qualification

December 22. The current weekly checker can suppress duplicate alerts or
find no release changes. Neither outcome proves delivery. Use a single
labeled transport check through the installed checker and credential
without discovery or state changes. Test its success and ambiguous failure
locally. Use the same playbook admission against the real target without
pausing or changing any unit. Reserve actual activation and delivery for
the approved operation. Do not simulate the fleet.

## svmf reboot and recovery

December 22 CST. W-027 verified the original December 16 boot, exact
receipt path and creation interval. The single-link regular file was
root-owned, mode 0600, with exactly an empty JSON auth map. Removed it
under Aaron’s approval and verified absence before and after reboot.

W-026 failed. Apprise and Mailrise returned automatically. At 13:50:42
the Podman event and system journal attributed removal of the previously
running local image to podman-auto-update.service. Sidecar startup exited
125 with the configured image missing. Preserve the startup failure.
The initial preflight timer listing closed a pipe early and status required
explicit JSON negotiation. Completed both reads before reboot.

Aaron separately approved one offline rebuild. The cached platform digest
and ARM64 identity matched. The maintained recipe removed the binary
capability without changing its checksum. Version 2.11.4, isolated
authenticated validation and actual read-only mounts passed. Under the
lifecycle lock retained the new image with a local tag, saved the prior
image.conf in the root-only W-026 backup, changed only that pin and started
the sidecar at 13:55 CST. The old pin alone cannot restore a missing image.
No weakening of the runtime, new pull, queue replay or second reboot.

Both proxies verified TLS status 200, method denial 403 and anonymous
denial 401. The guarded publication remained restricted to the backend
address. Installed guard, policy and service files matched. All previous
services returned, system state was running, both production queues were
clear and three preexisting scheduler definitions matched before creating
the new reminder. No end-to-end message was sent. W-026 requires a future
automatic start and post-boot validation. Preserve the tag and check it
after maintenance. No automatic update policy was changed.

Notification retains private fleet-dec22.XsfyJ3dS receipts through startup
acceptance, reminder retirement and retention review. The January 4
Webmin W-010 check-in was created once. The scheduler returned all four
definitions in its bounded response. Only the matching ID had the requested
occurrence. Exact fields, next time and the single occurrence matched.
Keep the creation receipt for W-028 retirement after the review.

## Weekly replacement review

W-015 follows the accepted W-030 edge. W-034 retains both listener decisions. The weekly identity remains distinct from worker identities. Both service-user address families resolved and passed TLS and denied-path checks. The [replacement procedure](../../../homelab-server-configs/Nautobot/docs/OPERATIONS.md#attended-replacement-of-the-weekly-sender) binds the reviewed working files and six installed predecessors in the private fleet-dec22 weekly record. The launcher passed native inspection with nine successful checks and zero changes. Preserve the record and receipts through acceptance. The timer was active with its next run December 28. No timer pause, installation, credential loading, test submission or live restoration was exercised. Return delivery and recovery evidence to Code Registry W-008.

W-040 and Foundation W-005 retain the next natural package-report check. Match a real report-producing job to submission, relay and receipt. A quiet schedule proves neither loss nor delivery. Keep the separate 05:30 rejection with W-034.

The later read-only check found active Caddy on both HA nodes, the same selected release, identical weekly route content matching the reviewed source and a single Caddy-readable verifier per node with root and caddy ownership and mode 0640. No credential bytes were collected. The launcher rejected an incorrect review identity before SSH. Local tests passed for the helper, portfolio and checker. Repository YAML rules passed after the workspace parent applied unrelated default line lengths. The private weekly record is for one operation only.

## December 22 weekly acceptance

Aaron approved the sealed W-015 stage on j2-svpi4mf. The 14:24–14:54 CST window covered one installation and one check. The launcher verified the reviewed revision and working files, six predecessors, boot, timer and credential metadata. Both address families returned the expected denial. The play saved both files, paused the timer, replaced only the checker and service, reloaded the manager and verified the sole typed credential. All 21 tasks passed. No rescue ran.

At 14:26:23 the installed checker ran once as Nautobot with the protected credential and returned HTTPS 200. Aaron confirmed Discord, Pushover and email. The bounded journal and six final file checks matched. The timer resumed enabled and active, with the service idle and next trigger December 28 at 09:59:25 CST. The timer randomizes within one hour. Neither manifests nor delivery history changed. No restart of the host was necessary. Keep root-only predecessor backups through normal weekly review. Do not replay the consumed record or resume HTTP. Recovery was available and unused.

Return AC-001 to methodology W-015 and Code Registry W-008. W-022 may proceed with separate verifier engineering. Keep W-031 recurring protection separate and preserve W-034 listener holds. No application upgrade. The fresh installer shares the reviewed checker and unit. This operation exercised replacement only.

## December 22 automatic backend return

W-026 passed after Aaron explicitly approved one additional reboot. The first startup failure remains recorded above. The new boot ran Podman auto-update successfully. The retained tag and the running container matched the pinned image. The sidecar, API and Mailrise started automatically with zero restarts. The original running services, unit, configuration, network guard and restricted publication matched. The scheduler was healthy with the unchanged reminder list. Both proxies returned 200 for status, 403 for a denied method and 401 for anonymous POST. The same checks passed again after proxy reboots. No manual service start, pull, policy change or replay. Retain the tagged build as documented in [installation guidance](../../apprise-api/docs/CONFIGURATION.md). Notification owns private fleet-dec22 weekly and sv2 receipts through acceptance review.

## Supervision pairing review

December 22. Both live edges matched the accepted W-030 fragment and had one protected weekly file. Monitoring and Kuma were absent. The [Monitoring review](../../../homelab-monitoring-observability/changes/2026-12-19-independent-operation-supervision/RESULT.md#w-021-pairing-review) records the separate dispatcher gap and isolated check scope. No shared verifier or change to weekly staging.

## Supervision pairing accepted

December 22. [Caddy W-065](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-065-inactive-pairing-accepted) returned two exact inactive readbacks. The fleet registry records accepted weekly transport and staged supervision. Kuma remains proposed. Six Notification tests and four registration checks passed. [Monitoring W-021](../../../homelab-monitoring-observability/changes/2026-12-19-independent-operation-supervision/RESULT.md#w-021-qualification-and-staging) returned the corrected offline receipt and escalation behavior. No live challenge or incident was sent. Separate edge and dispatcher acceptance remain necessary. Preserve the 180-second exit-to-receipt requirement, five-minute attendance limit and independent recovery obligations.

## Supervision edge readiness

[Caddy W-065](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-065-edge-approval-candidate)
qualified the isolated paired replacement and recovery. Wait for paired
edge acceptance. Monitoring W-021 and Notification W-022 still require
separate dispatcher and evaluator deployment, delivery, authenticated
attendance and escalation under silence. No incident or live POST occurred.

## Supervision edge accepted

December 22. [Caddy W-065](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-065-live-edge)
returned paired edge acceptance. No POST occurred. Coordinate dispatcher
and evaluator deployment with W-021 under separate authority before
testing receipt, authenticated attendance and escalation under silence.

## W-022 inactive installation

December 22. [Monitoring W-021](../../../homelab-monitoring-observability/changes/2026-12-19-independent-operation-supervision/RESULT.md#w-021-inactive-installation)
verified the installed adapter, service and evaluator on j2-svpi3bmf.
The protected password stayed in place. No dispatcher was armed. The next
controlled exercise must distinguish submission from actual receipt,
verify challenge-bound attendance, and time escalation under silence
including observer loss. Keep Kuma, NTP retry and live dispatch held.

## W-022 first controlled dispatch

December 22. TEST-ACK/A used the installed timers. No heartbeat followed
arming. The alert became due after 60 seconds, detection followed one
second later and the adapter recorded failure another second later.
The solo incident entered escalation and hold immediately. No attendance
or successful receipt was recorded. Both timers stopped and the grant
was retired. TEST-SILENT/B was never armed. Do not reuse either grant.

The network-disabled reader check reproduced a PermissionError on the
root-owned 0440 systemd projection. The protected source remained 0400.
The existing tests use caller-owned credentials and cannot distinguish
a named read ACL from group access. Add a focused test for the approved
reader, an extra reader and ordinary group access. Require native
non-sending validation before any new test. Notification owns the
correction and Monitoring owns [requalification](../../../homelab-monitoring-observability/changes/2026-12-19-independent-operation-supervision/RESULT.md#w-021-first-controlled-dispatch).

## W-022 corrected credential reader

Aaron authorized a fresh 20-minute two-case exercise and correction after
the initial failed submission. The reader now accepts a root-owned 0440
projection only with an exact Linux ACL granting read to root and the
service UID. An ordinary group-readable file, another UID, extra readers
and missing ACL evidence fail closed. The installed source remains 0400.
The network-disabled service confirmed the native ACL and successful
reader before installation. Delivery.py alone changed on j2-svpi3bmf.
The previous adapter remains under the protected W-022 backup. Preserve
the grant and attempt records. Restoring that adapter would again reject
this projection. Thirty Monitoring and joint checks and seven Notification
checks passed.

For TEST-ACK2/C a test reporter sent one heartbeat and exited. The
observer-loss alert became due after 60 seconds. Detection took one
additional second. The API accepted the send three seconds after it became
due. Aaron confirmed Pushover, Discord and Mailgun receipt. His independent
laptop login supplied the correct challenge and recorded receipt and
attendance together after 21 seconds. The incident did not escalate.
The installed confirmation function rejected the consumed reply on a
read-only snapshot without changing state. No second live attendance
submission was made. The observer-loss hold remained intact.

## W-022 solo delivery qualification

December 22. Aaron confirmed all three destinations for both corrected
test incidents through the existing authenticated edge. TEST-SILENT2/D
used a separate one-attempt grant. Apprise accepted the request four
seconds after the event. Aaron confirmed delivery in chat only. No session
reply was submitted or credited. At exactly 30 seconds the incident
escalated to the solo hold. One claim and one accepted submission per
corrected case. [C attendance and reader correction](#w-022-corrected-credential-reader)
and [initial failure](#w-022-first-controlled-dispatch) remain separate.

The C stop check first returned nonzero after stopping the timers. Both
services and timers were inactive on readback. The automatic stop timer
remained armed until explicit retirement. Subsequent closeout waited for
in-flight services before retiring grants. Final readback verified no
active test timers or services and no active grants. B was never armed.

AC-002 is satisfied for the approved solo path. All three channels share
Apprise and one responder. No backup response, independent transport,
separate five-minute acknowledgement trigger or signed reply was exercised.
A new operation requires its own approval. Keep the test databases, retired
grants, local reader backup and private q22 receipts until Monitoring and
NTP finish review. Return this result to [W-021](../../../homelab-monitoring-observability/changes/2026-12-19-independent-operation-supervision/RESULT.md#w-021-live-observer-loss)
and [W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md).
No production operation was armed.

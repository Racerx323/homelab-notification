# W-015 — Secure notification infrastructure and final acceptance

Establish the shared HTTPS endpoint before completing W-018. Independent
NTP source review can proceed while operational approval is pending.

```text
Use $change-control to resume W-015 from:

/home/aaron/code/homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md

Use the original methodology record for historical W-015 evidence and scanner closure only.
/home/aaron/code/personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md

Read the existing PLAN.md, WORK.md, RESULT.md and referenced private
evidence before proceeding.

Objective

Complete the secure notification infrastructure, Nautobot weekly
release checker migration, GitHub Actions publication and Code Registry
acceptance requirements associated with W-015.

Scope

1. Review the existing notification architecture across
   homelab-notification, homelab-server-configs, homelab-dns,
   homelab-network and homelab-docs.

2. Establish the existing Apprise deployment, network topology,
   authentication, certificate management, reverse proxy capabilities,
   DNS ownership and supported secure transport options.

3. Use the W-015 Apprise Caddy onboarding intake in RESULT.md and
   homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md.
   Use the local Caddy TLS sidecar design in apprise-api/docs/CONFIGURATION.md.
   Review the guarded backend unit, nft rules and Caddyfile in
   apprise-api/templates. Verify both proxy sources, port ownership and
   network independence before staging. Confirm the private weekly sender
   handoff and both Caddy verifier files without including values.
   Include the production installer and systemd lifecycle in the review.
   Confirm the service name, certificate trust, approved callers and
   access controls for POST /notify/apprise. Keep administration private.
   Stop for review if the existing infrastructure cannot protect both hops.

4. Consider the requirements of other existing notification consumers,
   including W-018 and W-022, so the secure endpoint can support subsequent
   migrations without redesign. Inventory affected consumers but do not
   silently expand deployment scope.

5. Implement the approved architecture in maintained repository sources,
   including fresh installation, configuration, upgrades, certificate
   renewal, access restrictions, validation, monitoring and recovery.

6. Complete the Nautobot weekly release checker HTTPS configuration.
   Preserve authentication, certificate and hostname verification,
   HTTP 200 acceptance, reminder state, pre-POST retry limits, timer behavior
   and existing recipient routing. Never retry a started POST within
   the check or at the proxy. Prevent plaintext fallback.

7. Review the existing W-015 GitHub Actions pinning, governance audit
   correction and Gitleaks exception changes against current source.
   Revalidate affected repositories.

8. Prepare separately authorized deployment operations using existing
   component procedures. Include prerequisites, execution order,
   acceptance, bounded corrective authority and recovery.

9. Following explicit authorization, deploy and verify the approved
   infrastructure and Nautobot checker. Confirm actual notification
   receipt through email, Discord and Pushover under applicable
   send-approval requirements.

10. Prepare the reviewed repository changes for publication. Obtain
    separate publication authorization, then verify remote revisions,
    hosted CI and Code Registry rescans against the original findings.

11. Reconcile every W-015 finding and acceptance requirement. Record
    any remaining gaps with their owner and concrete closure condition.

Follow the global engineering methodology, including fail-forward,
proportional validation, fixture engineering restrictions, fresh-install
reproducibility and bounded operational authorization.

Make no assumptions about live infrastructure, supported features,
host ownership or network reachability. Verify them within authorized
scope.

Preserve existing architectural ownership, security controls, deployment
safeguards, historical evidence and recovery requirements.

Use existing change records. Keep private evidence outside Git.
Do not weaken scanner rules or introduce broad exceptions.

Repository implementation and local qualification are authorized.
Obtain separate authorization for live inspection, production changes,
notification delivery, external publication and account configuration
changes as applicable.

If authenticated Code Registry access is required, open a dedicated
browser session and allow me to authenticate.

Continue through all authorized work. Present consolidated approval
requests when required. Do not mark W-015 resolved until its acceptance
requirements are satisfied.
```

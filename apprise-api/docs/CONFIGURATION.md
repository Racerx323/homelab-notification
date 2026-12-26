# Apprise API Configuration Guide

Complete reference for configuring Apprise API after installation.

## Table of Contents

- [Environment Variables](#environment-variables)
- [Persistent Data Storage](#persistent-data-storage)
- [Network Configuration](#network-configuration)
- [Mailrise SMTP Relay](#mailrise-smtp-relay)
- [SSL/TLS Setup](#ssltls-setup)
- [Advanced Configuration](#advanced-configuration)
- [Notification Service Integration](#notification-service-integration)
- [Configuration Keys and Tags](#configuration-keys-and-tags)

## Environment Variables

### Setting Environment Variables

#### For a New Flexible Systemd Installation

The generated unit passes these settings to Podman as explicit `-e` arguments.
Set them in the environment that generates a new flexible-mode unit:

```bash
sudo APPRISE_STORAGE_DIR=/config APPRISE_STORAGE_MODE=auto \
  ./install-apprise-podman.sh --systemd
sudo systemd-analyze verify /etc/systemd/system/apprise-api.service
sudo systemctl enable --now apprise-api
```

Adding only a systemd `Environment=` drop-in does not override a literal value
already embedded in `ExecStart`. Do not rerun the installer against an active
systemd deployment: it directly reconciles containers while generating the
unit. Change an accepted deployment through a reviewed unit replacement or
migration that preserves CID tracking, `ExecStop`, and `ExecStopPost`.

The production profile fixes its supported runtime values. Its controlled
container updater changes image identity only; it does not change application
configuration or regenerate units. Extend the repository desired-state
contract and plan a separate migration if production needs another value.

#### For Direct Podman Run

```bash
sudo podman run -d \
  --name apprise-api \
  --user 1000:1000 \
  -p 8000:8000 \
  -e APPRISE_STORAGE_DIR=/config \
  -v /var/lib/apprise/config:/config \
  -v /var/lib/apprise/plugin:/plugin \
  -v /var/lib/apprise/attach:/attach \
  docker.io/caronc/apprise:latest
```

### Common Environment Variables

| Variable | Default | Description |
| ---------- | --------- | ------------- |
| `APPRISE_IMAGE` | `docker.io/caronc/apprise:latest` | Flexible-mode image tag |
| `APPRISE_STORAGE_DIR` | `/config` | Storage directory inside the container |
| `APPRISE_STORAGE_MODE` | `auto` | Apprise storage mode |
| `APPRISE_STATEFUL_MODE` | `simple` | Stateful mode |
| `APPRISE_WORKER_COUNT` | `1` | Worker count |
| `APPRISE_ADMIN` | `y` | Enable admin mode |
| `APPRISE_INTERPRET_EMOJIS` | `yes` | Interpret emoji shortcodes |
| `PUID`, `PGID` | `1000`, `1000` rootful | Container user/group |
| `APPRISE_USER` | derived | Override container user as `uid:gid` |
| `TZ` | OS timezone | Container timezone |

### Reproducible Production Inputs

Production image identity is supplied with the installer options
`--apprise-digest` and `--mailrise-digest`, not with an image-tag environment
override. Both values must be exact reviewed platform digests in
`sha256:HEX` form. Production mode deliberately requires the canonical local
tags because the comparator and rollback-capable updater manage those tags.

J1-SVMF stores these inputs in the reviewed non-secret
[`svmf-production.env`](../configs/svmf-production.env) file and passes it with
`--production-config`. The installer parses a six-key allowlist and never
sources the file as shell code. Keep notification URLs and credentials out of
this file.

The same file records the environment-specific container UID/GID, timezone,
and Mailrise account name. This prevents a fresh installation from silently
inheriting different values from another host. The reviewed J1-SVMF values are
`1000:1000`, `America/Chicago`, and `notify`.

Production mode also fixes the lifecycle-coupled ports and runtime policy:

- Apprise API host port `8000`
- Mailrise host port `8025`
- Apprise stateful mode `simple`, one worker, admin enabled
- `/config` storage with `auto` mode and emoji interpretation enabled
- numeric `APPRISE_USER` in `UID:GID` form
- a non-placeholder Mailrise Apprise configuration key

Production mode uses that configuration key for both the generated Mailrise
route and `/etc/apprise-container-update-check.conf`, keeping both notification
producers aligned with the same saved Apprise configuration.

The saved configuration's notification URLs remain protected runtime data in
`/var/lib/apprise`; they are restored from backup or created through the API.
They do not belong in `svmf-production.env` or any repository example.

Use the flexible rootful or rootless installer modes for deliberate deviations.
Those modes are not the reproducible J1-SVMF production profile.

## Persistent Data Storage

### Default Configuration

- **Rootful data directory**: `/var/lib/apprise`
- **Rootless data directory**: `~/.apprise`
- **Container paths**: `/config`, `/plugin`, `/attach`
- **Permissions**: `755` (rwxr-xr-x)

When Mailrise is enabled:

- **System Mailrise Config**: `/etc/mailrise.conf`
- **Rootless Mailrise Config**: `~/.config/mailrise/mailrise.conf`
- **Existing Config Behavior**: existing configs are preserved; generated starter configs are written to `mailrise.conf.example`
- **Container Path**: `/etc/mailrise.conf`

### Directory Structure

```text
/var/lib/apprise/
├── config/                 # Apprise configuration and state
├── plugin/                 # Custom Apprise plugins
└── attach/                 # Attachments
```

### Backup and Restore

#### Backup Configuration

```bash
BACKUP_DIR="$HOME/backups"
mkdir -p "$BACKUP_DIR"
./scripts/backup-config.sh "$BACKUP_DIR"
```

#### Restore Configuration

```bash
cd "$HOME/backups"
sha256sum -c apprise-backup-YYYYMMDD_HHMMSS.tar.gz.sha256

sudo systemctl stop mailrise apprise-api
sudo tar xzf apprise-backup-YYYYMMDD_HHMMSS.tar.gz -C /
sudo systemctl start apprise-api mailrise
```

Omit Mailrise commands when it is not installed. For rootless restore, stop and
start user services with `systemctl --user` and extract as the rootless user.

### Change Storage Location

To use a different storage directory:

1. Create the new directory:

    ```text
    sudo mkdir -p /mnt/apprise-storage/{config,plugin,attach}
    sudo chmod 755 /mnt/apprise-storage /mnt/apprise-storage/{config,plugin,attach}
    ```

2. Stop the systemd-managed services, then migrate data:

    ```text
    sudo systemctl stop mailrise apprise-api
    sudo cp -a /var/lib/apprise/. /mnt/apprise-storage/
    sudo chown -R 1000:1000 /mnt/apprise-storage
    ```

3. Update systemd service:

    ```text
    sudo nano /etc/systemd/system/apprise-api.service
    ```

4. Change only the three volume source paths in the generated `ExecStart`.
   Preserve the generated CID tracking, conmon notification, detached mode,
   `ExecStop`, and `ExecStopPost` lifecycle directives:

    ```text
    ExecStart=/usr/bin/podman run ...
        -v /mnt/apprise-storage/config:/config ...
        -v /mnt/apprise-storage/plugin:/plugin ...
        -v /mnt/apprise-storage/attach:/attach ...
    ```

5. Reload, validate, and start:

    ```text
    sudo systemctl daemon-reload
    sudo systemd-analyze verify /etc/systemd/system/apprise-api.service
    sudo systemctl start apprise-api mailrise
    ```

   Omit Mailrise when it is not installed. This manual path is not represented
   by `svmf-production.env`; add storage-path support to the desired-state
   contract before using it for reproducible production.

## Network Configuration

Review [fleet sender onboarding](FLEET_SENDERS.md) before changing HTTP or SMTP access.

### Access from Network

#### Find Pi's IP Address

```bash
# Get all network interfaces
hostname -I

# or using ip command
ip addr show

# or using ifconfig (if installed)
ifconfig
```

#### Test Network Connectivity

```bash
# From another machine on network
curl http://SERVER_IP:8000/status

# From the Pi itself
curl http://localhost:8000/status
```

### Firewall Configuration

#### If using UFW

```bash
# Allow port 8000
sudo ufw allow 8000/tcp

# Allow from specific IP only
sudo ufw allow from 192.168.1.100 to any port 8000

# Check rules
sudo ufw status
```

#### If using Firewalld

```text
# Add port
sudo firewall-cmd --permanent --add-port=8000/tcp

# Reload firewall
sudo firewall-cmd --reload

# Check rules
sudo firewall-cmd --list-all
```

### Port Configuration

For a new, unaccepted flexible installation, generate the service with the
desired host port so all installer-managed runtime options remain intact:

```bash
sudo ./install-apprise-podman.sh --systemd --port 9000
sudo systemctl restart apprise-api
curl http://localhost:9000/status
```

Include the original Mailrise options when Mailrise is installed.
Do not use this regeneration workflow against any active systemd deployment.
Production mode requires ports `8000` and `8025`; a port change requires a
separately reviewed configuration migration, not the image updater.

### Shared Podman Network for Mailrise

When the installer runs with `--mailrise`, it creates a Podman network named `notify-network`:

```bash
# Rootful
sudo podman network inspect notify-network

# Rootless
podman network inspect notify-network
```

Both containers join this network so Mailrise can call Apprise API by container name:

```text
apprise://apprise-api:8000/your_apprise_config_key
```

The Apprise API container always listens on port `8000` inside the container. The `--port` option only changes the host port mapping.

## Mailrise SMTP Relay

Mailrise is optional and installed with:

```bash
sudo ./install-apprise-podman.sh --systemd --mailrise --mailrise-apprise-key your_apprise_config_key
sudo systemctl enable --now apprise-api mailrise
```

Rootless:

```bash
./install-apprise-podman.sh --rootless --systemd --mailrise --mailrise-apprise-key your_apprise_config_key
systemctl --user enable --now apprise-api mailrise
```

### Generated Mailrise Configuration

System-wide installs write `/etc/mailrise.conf`. Rootless installs write `~/.config/mailrise/mailrise.conf`. If the config already exists, the installer leaves it unchanged and writes the generated starter config as `mailrise.conf.example` in the same directory.

Default generated config:

```yaml
configs:
  notify:
    urls:
      - apprise://apprise-api:8000/your_apprise_config_key
```

The repository's [Mailrise configuration example](../configs/mailrise.conf.example)
shows the same starter structure. It is reference input for review and is not
read by the installer; the installer generates the deployed file from its
arguments while preserving any existing configuration.

Send email to `notify@mailrise.xyz` to use this config. You can edit the config name or add more configs later:

```yaml
configs:
  notify:
    urls:
      - apprise://apprise-api:8000/your_apprise_config_key
  critical:
    urls:
      - apprise://apprise-api:8000/critical-alerts
```

Restart Mailrise after editing:

```bash
sudo systemctl restart mailrise

# Rootless
systemctl --user restart mailrise
```

### Mailrise Ports

Mailrise listens on container port `8025`. Use `--mailrise-port` to change the host port:

```bash
sudo ./install-apprise-podman.sh --systemd --mailrise --mailrise-port 2525 --mailrise-apprise-key your_apprise_config_key
```

Point SMTP clients at:

- Host: `SERVER_IP`
- Port: `8025` or your `--mailrise-port`
- Recipient: `notify@mailrise.xyz`

### Configure Local Applications and Services

Configure each self-hosted application as an SMTP client of Mailrise. A local
DNS name is optional, but it is easier to remember and allows the Mailrise host
to move to a different IP address without reconfiguring every application.

#### Optional Local DNS Record

Add a record to your local DNS server, such as Pi-hole, AdGuard Home, or your
router:

| Setting | Example |
| ---------- | --------- |
| Record type | `A` |
| Name | `mailrise.home.arpa` |
| Address | `10.0.0.10` |

Use an `A` record when pointing directly to the Mailrise server's IP address.
If the server already has a DNS name, you can instead create a `CNAME` that
points `mailrise.home.arpa` to that hostname. Ensure the sending applications
use your local DNS server and can resolve the name. Otherwise, use the server's
IP address directly.

`home.arpa` is reserved for home-network naming. You can instead use a
subdomain of a domain you own if your local DNS server resolves it internally.

Mailrise accepts SMTP connections directly and converts messages to Apprise
notifications; it does not deliver these messages to public email providers.
An internal-only deployment therefore does not require public MX, SPF, DKIM,
or DMARC records. The `mailrise.xyz` recipient domain is a Mailrise routing
convention and does not need to resolve to your server.

#### SMTP Client Settings

Use the following settings in each sending application:

| Setting | Value |
| ---------- | --------- |
| SMTP server or host | `mailrise.home.arpa` or the Mailrise server's IP address |
| SMTP port | `8025` or your `--mailrise-port` value |
| Connection security | None |
| SMTP authentication | None |
| Username and password | Leave blank |
| From address | Any valid address, such as `notifications@home.arpa` |
| Recipient | `<config-name>@mailrise.xyz` |

These security settings match the default generated Mailrise configuration.
If you manually enable TLS or SMTP authentication in `mailrise.conf`, configure
the application to use the same settings. Do not use basic authentication over
an unencrypted connection.

The recipient username selects a key under `configs` in `mailrise.conf`. For
example, this configuration defines the recipients `notify@mailrise.xyz` and
`critical@mailrise.xyz`:

```yaml
configs:
  notify:
    urls:
      - apprise://apprise-api:8000/your_apprise_config_key
  critical:
    urls:
      - apprise://apprise-api:8000/critical-alerts
```

If a config key is a complete email address, send to that exact address instead
of appending `@mailrise.xyz`.

Because the default SMTP listener has no encryption or authentication, expose
the Mailrise port only to trusted hosts and networks. If applications are on a
different VLAN, allow the configured SMTP port through the firewall between
that VLAN and the Mailrise server.

### Test Mailrise with curl

Create a simple email body:

```bash
printf 'Subject: Mailrise curl test\n\nHello from curl via Mailrise\n' > /tmp/mailrise-test.eml
```

Test the default generated Mailrise account:

```bash
curl -v smtp://127.0.0.1:8025 \
  --mail-from test@localhost \
  --mail-rcpt notify@mailrise.xyz \
  --upload-file /tmp/mailrise-test.eml
```

For a custom Mailrise host port, change the SMTP URL:

```bash
curl -v smtp://127.0.0.1:2525 \
  --mail-from test@localhost \
  --mail-rcpt notify@mailrise.xyz \
  --upload-file /tmp/mailrise-test.eml
```

If you changed the config name to a full address, use that exact address:

```yaml
configs:
  notify@localhost:
    urls:
      - apprise://apprise-api:8000/your_apprise_config_key
```

```bash
curl -v smtp://127.0.0.1:8025 \
  --mail-from test@localhost \
  --mail-rcpt notify@localhost \
  --upload-file /tmp/mailrise-test.eml
```

Successful SMTP delivery shows `250 OK` after `MAIL FROM`, `RCPT TO`, and `DATA`. Then check delivery logs:

```bash
# Rootful
sudo podman logs --tail 50 mailrise
sudo podman logs --tail 50 apprise-api

# Rootless
podman logs --tail 50 mailrise
podman logs --tail 50 apprise-api
```

### Mailrise Service Management

```bash
sudo systemctl enable --now mailrise
sudo systemctl status mailrise
sudo journalctl -u mailrise -f
```

Rootless:

```bash
systemctl --user enable mailrise
systemctl --user start mailrise
systemctl --user status mailrise
journalctl --user -u mailrise -f
```

## SSL/TLS Setup

### Option 1: Reverse Proxy with Nginx

1. Install nginx:

    ```text
    sudo apt-get install -y nginx
    ```

2. Create SSL certificate:

    ```text
    sudo apt-get install -y certbot python3-certbot-nginx
    sudo certbot certonly --standalone -d your-domain.com
    ```

3. Configure nginx reverse proxy:

    ```text
    sudo nano /etc/nginx/sites-available/apprise
    ```

4. Add configuration:

    ```nginx
    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

        # Security headers
        add_header Strict-Transport-Security "max-age=31536000" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-Frame-Options "DENY" always;

        location / {
            proxy_pass http://localhost:8000;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }

    # Redirect HTTP to HTTPS
    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$host$request_uri;
    }
    ```

5. Enable site and test:

    ```text
    sudo ln -s /etc/nginx/sites-available/apprise /etc/nginx/sites-enabled/
    sudo nginx -t
    sudo systemctl restart nginx
    ```

### Option 2: Caddy Reverse Proxy

1. Install Caddy:

    ```bash
    sudo apt-get install -y caddy
    ```

2. Configure Caddyfile:

    ```bash
    sudo nano /etc/caddy/Caddyfile
    ```

    Add:

    ```text
    your-domain.com {
        reverse_proxy localhost:8000 {
            header_up X-Forwarded-For {http.request.remote}
            header_up X-Forwarded-Proto {http.request.proto}
            header_up Host {http.request.host}
        }
    }
    ```

3. Enable and restart:

    ```bash
    sudo systemctl enable caddy
    sudo systemctl restart caddy
    ```

### W-015 shared route through the Caddy pair

Use the [application onboarding procedure](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md)
for the fleet. The standalone example above does not protect a remote
HTTP upstream. The planned edge uses HTTPS to the proxy VIP, verified
HTTPS from either proxy to a local Caddy sidecar on svmf, then HTTP
only over a private Podman network to apprise-api. Leave the upstream
image unchanged. Both proxies verified backend HTTPS. Edge publication and sender acceptance remain open.

| Boundary | Proposed contract |
| --- | --- |
| Front end | `apprise.local.theama.co:443` on the existing VIPs. Authenticate approved callers and allow only `POST /notify/apprise`. Reject other paths and methods. |
| Backend | `apprise-backend.local.theama.co:8443` on svmf. Bind the actual listener to 8443. Verify the approved Sectigo wildcard covers this identity. Match the backend Host, SNI and certificate name on both proxies. |
| Trust | Use the [verified HTTPS upstream](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md#https-backend) procedure. Keep the issuer key off the sidecar. For externally supplied certificates, mount the leaf key privately and read-only. Verify renewal and reload on both hops. |
| Access | Admit only the two proxies at the backend on both address families. Verify effective source restrictions before Podman forwarding. Use client certificates if access controls cannot reliably distinguish the proxies. Keep admin, reminder and configuration APIs private. |
| Local hop | Join the sidecar to the application network. Use the container name `apprise-api` on port 8000. Retain outbound connectivity for delivery and the existing Mailrise connection. Publish 8000 only on loopback after consumer migration. |

Confirm DNS, certificate handoff, port availability,
caller authentication and effective sources before preparing a release.
Do not assume a configuration ID authenticates callers. Verify that a
private, non-sending health check works from each proxy. Bound response
time to the caller's budget and prevent redirects and POST replay.
Exclude sensitive paths and bodies from logs.

Production uses [the installer](../install-apprise-podman.sh) and generated
systemd units. At implementation, cover initial creation, unit regeneration,
updates, reboot and recovery. Keep [Compose](../podman-compose.yml) consistent.
Preserve host-local health and update checks. Inventory port 8000 users
including Caddy alerts, Kuma, Nautobot and the NTP checker. Provide a
separate path for Caddy's own failure alerts before moving that consumer.
Verify replacements before withdrawing LAN access. Until direct HTTP
access is closed, record the residual exposure and keep acceptance open.

Verify Node A, managed replication to Node B and VIP continuity before
DNS publication. Check wrong-name and untrusted-certificate rejection,
direct backend denial and existing routes. Preserve the prior immutable
release and backend configuration. Stop on drift or delivery uncertainty.
Never fall back to plaintext. Live tests and sends require separate scope.

#### Restrict backend access to the two proxies

Use the [Kuma prerouting pattern](../../../homelab-monitoring-observability/uptime-kuma/ansible/templates/ingress.nft.j2)
for a separate Notification-owned guard on svmf. The commissioned sidecar loads this guard
before publishing its port. Keep the published
backend IPv4-only even though the proxy VIP serves both address families.

| Boundary | Required behavior |
| --- | --- |
| Host publication | Bind only 10.1.3.83 TCP 8443. No wildcard, IPv6 or additional published sidecar ports. |
| Direct bridge traffic | Drop TCP 8443 arriving on eth0 with an original IPv4 destination in 10.89.0.0/24. This includes both proxies. They must use the published host address. |
| Before container DNAT | In a dedicated inet prerouting filter before destination translation, permit traffic to that exact socket from 10.1.0.53 and 10.1.0.54 only, via the approved LAN interface. Drop other inbound traffic to local TCP 8443, including IPv6. Confirm port ownership first. Leave unrelated traffic and Netavark tables untouched. |
| Sidecar | Check the actual socket peer against the same two addresses. Ignore forwarded client headers for this decision. Deny other peers and paths. A private health check must not send. |
| Edge | Authenticate each sender over verified HTTPS and strip the credential before forwarding. Deny other methods and paths. No POST replay. The backend allowlist does not authenticate application callers. |

The direct rule runs before destination translation. A proxy request
to the host still has the host destination at this point. The two
existing counters measure published-address decisions only. Verify
the direct rule through complete table readback. Do not infer a direct
bridge drop from the published-address counters.

Reserve direct LAN TCP 8443 across the Notification bridge. Check
ownership before deployment, including unpublished services that rely
on direct access. The rule leaves ports 8000 and 8025 unchanged. It does
not isolate traffic generated on the host or between containers. Revisit
the rule if the LAN interface, bridge prefix, address families or port
ownership changes. The reviewed bridge is IPv4 only.

Apply the complete guard file in one nft transaction before publication.
The initial add ensures that deletion works on a fresh host. The batch
replaces only the owned table and avoids the newer destroy command.
Never split the batch into individual commands. Verify first load and
repeat load against the target parser before activation. Require it at boot, restart
and upgrade. Block startup if it cannot load. Stop publication before
removing protection. If the runtime masks source addresses, or direct
container routing bypasses the guard, hold the route. Do not expand the
allowlist to a bridge, subnet or VIP. Review authenticated proxy client
certificates if the actual path cannot enforce the two identities.

During authorized qualification check the published port from each proxy
with backend SNI and a non-sending probe. Confirm denial from an independent
LAN client over IPv4 and IPv6, including alternate host addresses. Check
the actual forwarding path and counters. A listener listing or an INPUT
rule alone cannot establish isolation. Verify persistence at the next
approved restart. On failure withhold publication or isolate only the
sidecar under the approved recovery plan. Keep existing port 8000 users
until migrated. Require direct LAN denial on 8000 before final acceptance.

#### Verify and retire an attended backend trial

The W-015 trial exception expired at shutdown. Preserve production
isolation. Verify both Caddy peer restrictions and hold on source
masking or uncertain application access. Use only authorized probes.
A TCP drop cannot establish an HTTP rejection. Do not reuse a prior
trial receipt to authorize the revised guard or service unit.

Use the maintained [attended procedure](../scripts/sidecar_trial.py)
with the [sidecar checks](../scripts/sidecar_checks.py). Keep the reviewed
source identities, four staged input hashes, image ID and digest, public
leaf fingerprint and four destinations in the private review record.
Verify the two scripts against that independent record before importing
them. Never load executable code from a prior attempt.

After separate approval call `attended_trial` once with a new directory
under private evidence storage, the reviewed record, workspace root,
original approval time in Unix seconds and an attended preflight review
function. Inspect all four outputs, including forwarding and translation
rules, before returning true. Decline on drift or unresolved identity.
Do not substitute an unconditional acknowledgement. The 30-minute window
starts at approval. Reserve the last ten minutes for cleanup.

The controller records services, the HTTP listener and ordered endpoint
pairs before comparison. Compare both sides in JSON-compatible form.
Preserve service identity, restarts, addresses and peer order. A mismatch
identifies the affected field. If a probe fails, the controller closes
its input to the backend and waits for shutdown. Inspect trial output
and exit status even on failure. Never infer successful cleanup from
a lost SSH connection or a failed probe.

Verify the staged guard against the reviewed
[guard file](../templates/apprise-ingress.nft). Keep that source as
`reviewed` and the approved full local image ID as `image_id`.

Before startup, record each independent client route privately before
testing it. Pass the requested address, successful `ip route get` output
and current interface map (address, prefix length and scope per interface)
to `independent_source(destination, route, local)`. Use its returned source
for the denial probe. Check the destination, device, next hop and selected source
against current interface addresses. Require a direct route on the
approved LAN and a local source in the destination prefix outside the
proxy allowlist. A global IPv6 destination can select a different source
from a unique local destination. Recheck at probe time and correlate each
attempt with its own drop counter change. Keep both proxy sources exact.

1. Confirm the trial table and port are free. Verify the disabled unit
   loads the reviewed guard before publication through `ExecStartPre`.
   Preserve the independent shutdown deadline even if startup fails.
2. Immediately after startup, call `capture_cid(image_id)` and retain the
   full ID privately before any further checks. The runtime file can
   disappear during shutdown. If capture fails, stop the verified trial
   unit under the recovery plan and retain protection pending reconciliation.
3. Call `read_guard(reviewed)` and verify publication and routing. The
   check compares the entire table, accepts numeric route type 2 for local
   destinations and returns allow and drop packet counts in rule order.
   Compare counters before and
   after each authorized probe with the observed response and peer.
   Stop on drift or ambiguous evidence. Never count occurrences of a port
   number in a ruleset. Counter values can contain the same digits.
4. Reserve time for cleanup. Stop the verified unit once and confirm it
   is inactive. Call `wait_removed(cid, deadline)` with the absolute
   monotonic cleanup deadline. It allows at most 30 seconds within that
   budget for automatic removal. Require absence by both ID and name.
   A zero PID or a missing runtime file alone proves too little.
5. On timeout, lookup failure or conflicting identity, leave the guard
   and inactive unit in place. Record the journal identity, Podman state
   and publication status. Further removal requires separate authority
   for the exact stopped container. Never force removal by name.
6. Confirm no listener, port mapping or forwarding to the sidecar remains.
   Inspect destination translation and redirects independently of the guard.
   Recheck `read_guard(reviewed)` and unit ownership before retiring only
   the authorized trial table and unit. Verify their absence, port 8443
   closure and unchanged Apprise and Mailrise service baselines.

#### Stage the guarded backend under separate approval

These are maintained inputs for fresh installation and upgrades. No
sidecar is enabled by the base installer. Keep the existing HTTP listener
unchanged until migration approval. The production systemd path requires
the rootful Apprise service and the DNS-enabled `notify-network`.
Compose alone does not install this guard.

For inactive staging, inspect the running Apprise container. Require
its exact name to be `apprise-api` and its network attachments to
include `notify-network`. Verify DNS is enabled on that network.
Stop if any check fails. The primary name need not appear in the
network alias list.

Before activation, under separate authority, resolve `apprise-api`
from the existing Mailrise peer on that network. Compare the answers
with the current Apprise addresses on `notify-network`. Hold activation
on missing or unexpected answers. Keep the non-sending sidecar check
at commissioning.

1. Review ownership of TCP 8443, the `apprise_backend` table, eth0,
   UID and GID 65532, the image digest, the container name and all
   destination paths. Stop on a conflict. Verify nft supports atomic
   table replacement. Do not flush host rules or edit Netavark tables.
2. Place [ingress.nft](../templates/apprise-ingress.nft) and the
   [Caddyfile](../templates/apprise-authenticated.Caddyfile) under
   `/etc/apprise-sidecar/` with those destination names. Install the
   [qualified local image ID](#build-the-restricted-caddy-image) in
   root-only `image.conf`. Never run the upstream image directly.
   Keep inputs root-owned and protected from modification. Supply the
   approved read-only certificate tree under `certs/current/` with
   `fullchain.pem` and `privkey.pem` readable by the dedicated runtime
   identity. Verify host and container permissions and key matching.
3. Install the [rendered authenticated unit](#candidate-ha-authentication)
   under `/etc/systemd/system/`. Validate files and dependencies before
   activation. Under separate start authority the unit checks the image
   reference and loads the guard before every container start. A failed
   check prevents publication. Use the same unit after upgrades and at
   boot. Verify it returns after Apprise maintenance. Never launch an
   unguarded container directly. A host firewall reload must preserve
   the table or the sidecar must be stopped first.
4. Verify the guard, peer addresses, response times and denied paths
   before [edge onboarding](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md#apprise-weekly-sender).
   Only the weekly sender is in scope. The sidecar admin endpoint is
   disabled. Use an authorized sidecar restart for certificate replacement.
   Preserve the last accepted inputs. On failure stop the sidecar under
   approved recovery and retain the guard until publication is absent.

#### Keep the commissioned sidecar available during maintenance

Keep staging and temporary trials disabled. After production isolation
is accepted, use separate commissioning authority to install the reviewed
unit and enable it for both boot and Apprise startup. For an existing
enabled unit, refresh the enablement links with `systemctl reenable
apprise-sidecar.service` after installing the revision. Reload systemd.
Changing the unit file alone leaves old links in place.

Check `systemctl is-enabled apprise-sidecar.service` and inspect
`systemctl show -p Wants apprise-api.service multi-user.target`.
Both parents must want the sidecar. The sidecar starts after Apprise.
Stopping Apprise stops the sidecar. Starting Apprise separately pulls
the enabled sidecar back in without making Apprise depend on its success.

At approved maintenance, verify the separate stop and start sequence,
guard reload, restricted publication and both proxy TLS responses.
Check boot persistence at the next approved reboot. Recheck after
certificate replacement. Follow the [update and recovery procedure](CONTAINER_LIFECYCLE.md#optional-sidecar)
for application upgrades. Do not remove protection during recovery.

#### Compare forwarding after a planned Apprise restart

Keep the admission snapshot immutable. For an authorized Apprise
recreation, retain the ordered Apprise and Mailrise ID/address pairs,
image IDs, service invocations and normalized translations privately.
Verify the new service invocations, health and published ports. Capture
current container metadata before checking translations. A new container
can reuse its address or receive a different one.

For both `verify_translation` and `verify_retirement` in the
[maintained checks](../scripts/sidecar_checks.py), pass the original
translations and the same `restart` inputs. Supply `peers` and `images`
from admission and an `inspect(name, field)` reader for current Podman
metadata. Read the address from the running container on notify-network.
Never derive the expected address from the rule under review or replace
the admission snapshot with the observed ruleset. Recheck the current
endpoint during recovery. Keep ordinary trial comparisons strict.

Require unchanged application images and Mailrise identity. Only the
Apprise destination on port 8000 may move. Its rule may trade places
with the adjacent Mailrise rule on port 8025. Stop on any other drift.
Recheck both proxy responses and the host denial probes before accepting
the restart. Retire protection only after confirming publication is gone.

#### Build the restricted Caddy image

For first installation and every upgrade, follow the
[base acquisition checks](#verify-inactive-staging-and-private-transfer)
first. The [platform pin](../configs/apprise-sidecar-image.conf)
identifies the upstream **build input** only. The upstream binary
requests a file capability excluded by the service. Keep all runtime
capabilities dropped and no-new-privileges enabled.

1. On the approved ARM64 builder, inspect the exact cached base by
   digest. Require the reviewed platform, digest and full local ID.
   Use the [Containerfile](../Containerfile.sidecar) in a fresh private
   directory containing only that reviewed file. Never include the
   service directory or certificate tree. Verify the recipe against
   the reviewed copy before execution.
2. Set `BASE_ID` to the verified 64-character local ID. Use a new
   private result path outside the context. Run once under build
   authority. The base must provide a shell, sha256sum, getcap and
   setcap. Stop on missing tools or capability drift.

   ```sh
   podman build --network=none --pull=never --no-cache \
     --build-arg "BASE_IMAGE=${BASE_ID:?}" --iidfile "${RESULT_ID_FILE:?}" \
     -f Containerfile.sidecar .
   ```

3. Strip only an optional sha256 prefix and colon from the result ID.
   Verify the full ID and architecture by local inspection. In isolated
   containers compare the binary checksums and confirm the derived
   executable has no file capabilities. Use the service user, read-only
   root, no network, no pulls, no grants and no certificate mounts.
   Run the derived Caddy version command before any TLS validation.
   Record the base digest, recipe hash, output identity and results
   privately. An unexpected result stops progression.
4. Before installation, retain the verified derived image under a unique
   local tag. Run `podman tag "$IMAGE_ID" "localhost/apprise-sidecar:$RELEASE"`
   with the reviewed full ID and an unused release label. Confirm the
   tag resolves to that ID. Keep it through rollback and verify it after
   maintenance. Boot-time pruning removed the untagged image on svmf.
   Keep the immutable ID in the unit configuration. Do not disable cleanup
   globally. After release approval, generate `image.conf` with one assignment
   named `CADDY_SIDECAR_ID` containing only the approved full lowercase
   local ID. Verify it against the independent receipt. Stage the
   matching unit and image.conf together under separate authority.
   Retain the previous pair and image until acceptance. A rebuild
   requires fresh identity verification. Never replace or prune a
   running image as part of this check.

#### Prepare sidecar runtime storage

For installation and upgrades use the [authenticated rendering](#candidate-ha-authentication) of the maintained unit.
Podman 4.3.1 on svmf rejected the tmpfs owner option. Let systemd
manage the root-only runtime directory on volatile /run. Before the
guard loads, the unit uses GNU install to create data and config
under that directory with mode 0700 for UID and GID 65532. Bind
only those children at /data and /config with noexec, nosuid and
nodev. Never mount the parent containing the CID file. Keep the
root filesystem, certificate tree and Caddyfile read-only.

1. Check /run is volatile, the runtime directory is available and
   /usr/bin/install exists. Reconcile any leftover container or CID
   before proceeding. Verify the pin and reject namespace or identity
   conflicts. Keep the unit outside systemd discovery during staging.
2. Under separate validation authority use a fresh root-only runtime
   directory on /run. Reproduce the unit's install step and bind
   options there. Use the pinned image with pulling disabled, the
   unit's user and restrictions, no network and no publication.
   Without mounting certificates, verify direct UID/GID mapping,
   directory ownership, mode, mount restrictions and write access
   on both paths. Stop on failure. Do not use the old tmpfs flags.
3. Only after these checks and explicit permission approval, keep
   /etc/apprise-sidecar root-only. For direct mapping, use root:65532
   with 0710 on certs and current and 0640 on both files. Verify
   the same access at renewal. Use the [isolated validation procedure](#capture-isolated-validation-results)
   with the read-only inputs and isolated mounts. Reconcile
   permissions on failure and remove only owned temporary resources.
4. Reserve the production network, port binding, guard load and
   systemd start for activation. Verify conmon readiness, service
   identity and CID while running. On an approved stop, check removal
   of the container and runtime directory. A missing CID after exit
   alone does not establish cleanup.

#### Capture isolated validation results

Use the reviewed [validation helper](../scripts/validate_sidecar.py)
inside the approved session. Verify its identity against the reviewed
source before use. It requires Python 3 and Podman. The caller owns
admission, permission changes and cleanup. Never run it as a deployment
or grant access solely to collect diagnostics.

1. Inspect the pinned image's entrypoint, command, working directory
   and runtime user. Record only whether the intended invocation runs
   Caddy directly. Resolve conflicts with the production command
   before activation. Remove only this attempt's write probes after
   checking the runtime directories. Keep the controller's read-only
   bind sources and staged inputs unchanged.
2. After the authorized checks above, call `validate(image, runtime, name)`
   with the full approved digest reference, private runtime parent
   and unique, unused container name. The explicit Caddy entrypoint
   isolates configuration validation from image command defaults.
   Retain its returned object privately before checking the result.
   Never print raw process streams, configuration, environment or keys.
3. Require a normal exit with status zero. Diagnostic labels alone
   cannot establish success. Compare the final error labels with the
   full stream summaries. Empty streams and unclassified output are
   distinct findings. On an unexplained failure, stop and preserve
   uncertainty. Never replay just to obtain more output.
4. On every exit, check container absence, boot and service continuity,
   temporary directory cleanup and the final permission state. Record
   each result even if validation failed. Reconcile a timeout or lost
   session before changing permissions. Restore the original grant
   only under the approved failure procedure.

#### Verify inactive staging and private transfer

Use the [guarded backend mapping](#stage-the-guarded-backend-under-separate-approval)
with one staging exception. Hold the unit as
`/etc/apprise-sidecar/apprise-sidecar.service` outside systemd search
paths until activation is approved. Never invoke the upgrade launcher
for this handoff. It manages different images and captures output.

**Nonsecret stage.** On the admitted host, verify the boot ID at every
handoff. Compare the four files against the independently reviewed
private manifest before transfer and after readback. Transfer only
the listed regular files into a new root-owned directory with mode
0700. Refuse existing paths and symlinks. Use 0600 for the unit, pin
and rules, and 0644 for the Caddyfile. Verify that the image reference
is the approved child digest before any authorized pull. Never source
the environment file as shell code. Supply the reviewed upstream CADDY_BASE_IMAGE
as `IMAGE` below. Skip the pull if the matching image is already present.

For W-015 on svmf, obtain separate execution approval. Confirm absence
before pulling. A failed lookup does not prove absence. Check available
space, timeout support and pull options. Verify that registry settings
cannot redirect the request or supply saved credentials or helpers.
Use a private auth file containing only an empty auths object. Stop
if anonymous access cannot be established.

Allow one invocation with native transport retries inside the agreed
deadline. Reserve the final ten seconds of the proposed five minutes
for termination. Never relaunch or fall back to a tag or index.

```sh
timeout --kill-after=10s 290s podman pull --authfile "${EMPTY_AUTHFILE:?}" \
    --tls-verify=true --platform linux/arm64/v8 "${IMAGE:?}"
```

On timeout, failure or uncertain completion, stop and reconcile state.
For a successful pull or an existing image, verify identity locally.

```sh
podman image inspect --format '{{.Os}} {{.Architecture}} {{.Digest}}' "$IMAGE"
```

Require Linux, arm64 and the reviewed child digest. Complete the
[derived image checks](#build-the-restricted-caddy-image) before staging.
Use these checks as root from the new directory. Keep the checks separate from activation.

```sh
sha256sum image.conf Caddyfile ingress.nft apprise-sidecar.service
stat -c '%F %U:%G %a %n' . image.conf Caddyfile ingress.nft apprise-sidecar.service
nft --check --file ingress.nft
systemd-analyze verify --man=no "$PWD/apprise-sidecar.service"
systemctl show apprise-sidecar.service -p LoadState -p ActiveState -p UnitFileState
systemctl show apprise-api.service mailrise.service -p ActiveState -p InvocationID -p NRestarts
ss -H -ltn 'sport = :8443'
nft list tables
```

Compare with preflight. Require an undiscovered, inactive sidecar, no
8443 listener or new table and unchanged application service identities
and restart counts. A missing dependency or unsupported option stops
staging. Do not substitute a start, daemon reload or rule application.

**Private stage.** Obtain separate authority for the named Doppler
entries, destination and private temporary cleanup. Follow the
[fleet certificate source](../../../homelab-server-configs/Caddy/manifests/deployment.yaml)
and [svmf handoff controls](../../../homelab-monitoring-observability/netdata/docs/OPERATIONS.md#verify-the-wildcard-handoff)
for first installation and renewal. Use the sidecar ownership and
paths below. Never extract another service's key.

- Keep payloads out of logs, crash reports, terminal sessions and
  evidence. Use a trusted controller and a nonterminal SSH and sudo
  path. Review effective policy and confirm with the operator whether
  external payload recording applies. Stop before retrieval on
  recording, uncertainty or drift. Never disable auditing.
- Treat disk and swap encryption as fleet storage hardening. The
  sidecar does not require a separate encrypted swap deployment.
  Record residual offline storage risk in the approval. Honor any
  stricter host policy. Do not change swap settings during transfer.
- Keep staging separate from runtime access. Before activation,
  [verify peer DNS](#stage-the-guarded-backend-under-separate-approval)
  and confirm the intended container identity can read the approved
  pair without exposing it to unrelated services.

1. Use a trusted controller with tracing and core dumps disabled,
   umask 077 and an owner-only temporary directory on approved volatile
   storage. Use the three names and source in
   [the renewal procedure](#replace-the-apprise-sidecar-certificate).
   Use `doppler secrets get` for one named value at a time with
   `--plain --raw --no-read-env --no-check-version --attempts 1 --silent`
   and explicit project and configuration. Pipe directly to the private
   handler. Never use environment injection, command substitution,
   terminal output, general logging or a persistent local key file.
2. Verify the independently approved leaf fingerprint before key access.
   Follow [fleet chain preparation](../../../homelab-server-configs/Caddy/docs/OPERATIONS.md#prepare-the-fleet-certificate-chain)
   for installation and renewal. On the controller use Python 3 with
   cryptography 40 or later and [serving_chain](../scripts/serving_chain.py).
   Pass the single leaf PEM block and the list of certificate-only CA
   blocks to `serving_chain(leaf, bundle)`. Write its return value to
   fullchain.pem in the private directory. Use the controller's normal
   trust store. Verify the prepared chain, both names, expiry and leaf
   fingerprint with OpenSSL before retrieving the key. Transfer only the prepared fullchain.pem and a single
   unencrypted service key in privkey.pem. Verify both files as below.
3. Use the admitted pinned SSH connection without a PTY or forwarding,
   with strict host-key checking and noninteractive privilege. Recheck
   hostname and boot before streaming. Transfer only the two verified
   files via `tar -cf - fullchain.pem privkey.pem` directly to the remote
   root receiver. Use a fresh root-only directory under certs on the
   destination filesystem. Extract there with umask 077 using
   `tar -xf - --no-same-owner --no-same-permissions -- fullchain.pem privkey.pem`.
   Check every pipeline exit. No persisted archive or user-owned target
   copy. Stop on any unexpected path, link, ownership or mode.
4. Run the following in the private directory on both sides with Bash
   pipeline failure detection. Check each command's exit status. Keep
   fingerprints private and compare the two nonempty public-key digests.
   Require the same approved leaf fingerprint at both ends. Verify the
   SAN entries, validity window and renewal margin before promotion.

```bash
set -euo pipefail
stat -c '%F %u:%g %a %h %n' . fullchain.pem privkey.pem
openssl x509 -in fullchain.pem -noout -fingerprint -sha256 -dates -ext subjectAltName
openssl pkey -in privkey.pem -passin pass: -check -noout
openssl x509 -in fullchain.pem -noout -pubkey | openssl pkey -pubin -outform DER | sha256sum
openssl pkey -in privkey.pem -passin pass: -pubout -outform DER | sha256sum
for name in apprise.local.theama.co apprise-backend.local.theama.co; do
    openssl verify -purpose sslserver -verify_hostname "$name" -untrusted fullchain.pem fullchain.pem
done
```

Require regular single-link files at 0600 and directory 0700 owned by
the controller user locally and root remotely. For first installation
promote the verified directory to the absent certs/current path without
overwriting any entry. Keep it root-only. Verify the final files again.
Remove only the operation's approved temporary material on exit. If
transfer outcome is uncertain, reconcile before any new attempt. Never
retain the key in the evidence record. Runtime access and restart are
separate activation decisions.

#### Replace the Apprise sidecar certificate

For the exposed wildcard transition use the
[attended renewal controller](../scripts/renew_sidecar.py) with the
reviewed fleet identity record, a new private snapshot path and
`preview`. It verifies the canonical predecessor and reads the three
`CADDY_TLS_NEXT_*` values through the fleet helper. The canonical
entries still identify the excluded predecessor. Keep the snapshot
private. Use `activate` once with the reviewed inputs after approval.
Use `verify` for independent proxy readback only. The controller needs
the sibling Server Configs Webmin scripts and the fleet workstation
dependencies. Hold on any drift or uncertainty. Never retry activation
or restore the exposed key. If startup fails, inspect the selected pair,
guard and container state over SSH before authorizing repair.

For other renewals confirm which configuration contains the approved
replacement before using the manual steps below.

Aaron renews the Sectigo `*.local.theama.co` wildcard. Notification owns
its replacement on svmf and must verify expiry coverage on port 8443.
Include the sidecar in every renewal from first installation onward.
The [edge certificate release](../../../homelab-server-configs/Caddy/docs/OPERATIONS.md#certificates)
is separate. Updating the proxies, Apache, Webmin or Netdata does not
update the sidecar.

On J1-SVMF, check the installed [authenticated unit](#candidate-ha-authentication)
at `/etc/systemd/system/apprise-sidecar.service` and the rootful Podman
container `apprise-sidecar` before renewal. Confirm the reviewed local
derived image ID in `CADDY_SIDECAR_ID`, the ingress guard, publication
at `10.1.3.83:8443` and membership in `notify-network`. Stop on drift.

| Host object | Owner and mode | Container view |
| --- | --- | --- |
| Installed unit and /etc/apprise-sidecar/{image.conf,ingress.nft} | root:root 0600 | Host only |
| /etc/apprise-sidecar | root:root 0700 | Host only |
| /etc/apprise-sidecar/Caddyfile | root:root 0644 | /etc/caddy/Caddyfile, read-only |
| /etc/apprise-sidecar/certs and its current directory | root:65532 0710 | /certs and /certs/current, read-only |
| current/fullchain.pem and current/privkey.pem under certs | root:65532 0640 | /certs/current, read-only |

1. **Verify the Doppler handoff.** Follow the [fleet certificate manifest](../../../homelab-server-configs/Caddy/manifests/deployment.yaml)
   in Doppler project `homelab-dev`, configuration `prd_caddy`. Aaron
   confirms the intended renewal and independent public leaf fingerprint.
   Read only `CADDY_TLS_CERT_PEM` and `CADDY_TLS_CA_BUNDLE_PEM` for public
   checks. Verify the approved identity, both names, validity and chain.
   During renewal the new leaf can differ from the installed leaf.
   Record the previous served identity and expiry privately. If trust
   changes, verify both proxies trust the replacement before switching.
   Stop on an unexpected version, missing material or unverified custody.
   Never export the full configuration or copy a key from another service.
2. **Stage a complete pair.** Under the approved renewal scope, preserve
   the working pair. Only with explicit private key staging authority,
   obtain `CADDY_TLS_PRIVATE_KEY_PEM` through the approved private handoff.
   Recheck the approved leaf and verify the key match before use. Keep
   Doppler access off the running sidecar. Stage the leaf and intermediates and the
   matching key in a new private version directory. Limit key access to
   the approved custodian and sidecar identity. Check ownership, permissions
   and container readability. Keep the mount read-only to the container.
   Never expose key material to Apprise, chat, logs or Git.
3. **Validate before interruption.** Use a root-only attempt directory
   under `/etc/apprise-sidecar`, outside the mounted tree. Copy the
   reviewed Caddyfile and reproduce the table's `certs/current` layout.
   Use the verified serving chain with leaf first, ordered intermediates
   and no trusted root. Prepare separate private runtime storage under
   `/run` with data and config directories owned by 65532:65532, mode
   0700. Leave the running service's storage alone. Call
   [validate_sidecar.py](../scripts/validate_sidecar.py)
   as `validate(image, runtime, name, directory=attempt, authenticated=True, auth_directory="/etc/apprise-sidecar/auth")` with the
   installed image ID, fresh runtime path and unique validation name.
   It runs `caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile`
   as 65532:65532 without networking, capabilities or new privileges.
   Require state `exited`, exit 0 and removal of the temporary container.
4. **Restart only the sidecar.** The admin endpoint is disabled.
   Arrange a brief HTTPS interruption and exclude concurrent maintenance.
   Use [sidecar_checks.py](../scripts/sidecar_checks.py) to retain
   `capture_cid(image)` before `sudo systemctl stop apprise-sidecar.service`.
   Require `wait_removed(cid, deadline)` within the approved monotonic
   deadline. Hold on uncertain removal. Keep the guard, Apprise and
   Mailrise running. While stopped, atomically exchange the validated directory
   and `certs/current` on the same filesystem. Retain the predecessor
   in protected storage outside the mount. Recheck ownership,
   modes and pair identity before `sudo systemctl start apprise-sidecar.service`.
   Verify active state, new container identity, image, mounts, guard and
   restricted listener. A file change alone does not reload Caddy.
5. **Verify both proxies.** Run these checks independently on
   j1-svpihole0 and j1-svpihole00 within the approved window. Keep
   output private. Require successful TLS verification and compare the
   served leaf fingerprint, expiry and ordered intermediates to the
   approved renewal. Exclude the root. Require curl exit 0, HTTP 200,
   source 10.1.0.53 or 10.1.0.54 respectively and verification result 0.

   ```sh
   backend=apprise-backend.local.theama.co
   openssl s_client -connect 10.1.3.83:8443 -servername "$backend" -verify_hostname "$backend" -verify_return_error -showcerts </dev/null
   curl -q --noproxy '*' --proto '=https' --max-time 8 --connect-timeout 4 --resolve "$backend:8443:10.1.3.83" -sS -o /dev/null -w '%{http_code} %{local_ip} %{ssl_verify_result}\n' "https://$backend:8443/status"
   ```

6. **Reconcile or recover.** Record the renewal date, expiry, both
   outcomes and private evidence reference. Confirm the expiry monitor
   checks this backend with the same SNI independently of the VIP.
   Verify the edge separately. Do not send a notification. Retire the
   protected backup only after acceptance under the approved key policy.
   If the switch or checks fail, stop rollout. Under recovery authority,
   confirm stopped state and container absence as above, preserve the
   failed pair privately, restore the complete previous directory only
   if valid, trusted and uncompromised, then start and repeat both checks.
   Otherwise hold the route and escalate. Never bypass verification.
   Coordinate revocation across wildcard consumers on suspected exposure.

## Advanced Configuration

### Enable Debug Logging

The installer does not currently pass `APPRISE_DEBUG` into the container.
Adding only `Environment="APPRISE_DEBUG=1"` to the systemd service therefore
does not enable container debug logging. Add the setting to the installer and
its desired-state tests first, then use a reviewed configuration migration for
an existing deployment. The image-only updater is not a configuration tool.

### Memory and CPU Limits

Limit resource usage with a systemd drop-in, which does not replace the
generated container lifecycle:

```bash
sudo systemctl edit apprise-api
```

Add to `[Service]` section:

```text
# Memory limit: 512MB
MemoryMax=512M

# CPU quota: 50% of one core
CPUQuota=50%
```

Then validate and restart:

```bash
sudo systemd-analyze verify /etc/systemd/system/apprise-api.service
sudo systemctl daemon-reload
sudo systemctl restart apprise-api
```

Reload and restart:

```text
sudo systemctl daemon-reload
sudo systemctl restart apprise-api
```

Monitor rootful resources:

```text
sudo podman stats apprise-api
```

### Increase Request Size

Edit systemd service to increase max content length:

```text
Environment="MAX_CONTENT_LENGTH=10485760"  # 10MB
```

### Custom Plugins

To add custom notification plugins:

1. Create plugins directory:

    ```text
    mkdir -p /var/lib/apprise/plugin
    ```

2. Add plugin files. The installer mounts this directory at `/plugin`.

3. Restart service:

    ```text
    sudo systemctl restart apprise-api
    ```

## Notification Service Integration

### Discord

```json
{
  "urls": ["discord://webhook_id/webhook_token"]
}
```

Get webhook from Discord server → Settings → Webhooks

### Telegram

```json
{
  "urls": ["tgram://bot-token/chat-id"]
}
```

Create bot with BotFather on Telegram

### Slack

```json
{
  "urls": ["slack://token-a/token-b/token-c"]
}
```

Get tokens from Slack app configuration

### Email (SMTP)

```json
{
  "urls": ["mailto://user:google_app_password@gmail.com"]
}
```

Gmail requires 2-Step Verification and an App Password. For Microsoft 365,
use the Microsoft Graph-based `o365://` service rather than basic SMTP:

```text
o365://TenantID:AccountEmail/ClientID/ClientSecret/TargetEmail
```

### PagerDuty

```json
{
  "urls": ["pagerduty://integration-key"]
}
```

### Webhooks (Generic)

```json
{
  "urls": ["json://your-webhook-url"]
}
```

### Multiple Services (Configuration Key)

```bash
curl -X POST http://localhost:8000/add/alerts \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "discord://webhook_id/webhook_token",
      "tgram://bot-token/chat-id",
      "slack://token-a/token-b/token-c"
    ]
  }'
```

## Configuration Keys and Tags

Apprise API stores persistent configurations under a key. The key appears in
paths such as `/add/{KEY}` and `/notify/{KEY}`. Apprise tags are optional
filters defined inside the saved configuration; they are not API keys.

### Create a Configuration Key

```bash
curl -X POST http://localhost:8000/add/critical-alerts \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "discord://webhook_id/webhook_token"
    ]
  }'
```

### List URLs and Tags for a Key

```bash
curl 'http://localhost:8000/json/urls/critical-alerts?privacy=1'
```

### Send to a Configuration Key

```bash
curl -X POST http://localhost:8000/notify/critical-alerts \
  -H "Content-Type: application/json" \
  -d '{
    "body": "Critical system event detected",
    "title": "Critical Alert",
    "type": "failure"
  }'
```

### Retrieve a Saved Configuration

```bash
curl -X POST http://localhost:8000/get/critical-alerts
```

### Delete a Configuration Key

```bash
curl -X POST http://localhost:8000/del/critical-alerts
```

### Notification Types

When sending notifications, use these types for icons:

- `info` - Information (default)
- `success` - Successful action
- `warning` - Warning
- `failure` - Error/failure

Example:

```bash
curl -X POST http://localhost:8000/notify \
  -H "Content-Type: application/json" \
  -d '{
    "body": "Database backup completed",
    "title": "Backup Status",
    "type": "success",
    "urls": ["discord://webhook_id/webhook_token"]
  }'
```

## Performance Tuning

### For Raspberry Pi 5

Use a systemd drop-in so installer-generated units can be refreshed safely:

```bash
sudo systemctl edit apprise-api
```

Example drop-in:

```ini
[Service]
MemoryMax=768M
CPUQuota=100%
```

Apply the change:

```bash
sudo systemctl daemon-reload
sudo systemctl restart apprise-api
```

### Monitor Performance

```bash
# Real-time stats
sudo podman stats apprise-api

# Check container resource limits
sudo podman inspect apprise-api --format '{{json .HostConfig.Resources}}' | jq .
```

---

See [the project overview](../README.md) and
[TROUBLESHOOTING.md](TROUBLESHOOTING.md) for additional guidance.

## Candidate HA authentication

For W-045 use [the mobile candidate](../scripts/mobile_candidate.py)
with the [VLAN 1 decision](../../changes/2026-12-19-fleet-notification-security/RESULT.md#w-045-default-lan).
The mobile site listens on both proxy VIPs and node addresses. It trusts
Default LAN IPv4 (10.1.0.0/22) and IPv6 (fd36:5aa8:6971:1::/64) for full administration
over HTTPS without a login. Verify source preservation and exclusion of
other VLANs, VPNs and translated traffic before publishing the A and AAAA records.
Each proxy still authenticates to the backend with its own account. A mobile marker must never select an existing probe or sender
handler. Run the disconnected transport and boundary tests before
preparing an operation. The disconnected transport test needs NET_ADMIN
in its rootless container to assign test IPv6 addresses on loopback.
Keep networking disabled. Neither test grants permission to switch DNS.

W-030 deployed this profile on svmf. The [authenticated sidecar](../templates/apprise-authenticated.Caddyfile)
keeps the existing source, method, URI and TLS restrictions. Each proxy's
POST must authenticate against its own two accounts. Only the bounded status
GET remains credential-free for the two allowed addresses. Do not expand the
source list independently of the matching authentication rules. Preserve
the existing network guard and denial of anonymous requests.

| Source | File under `/run/apprise-auth` | Distinct workload accounts |
| --- | --- | --- |
| 10.1.0.53 | `node-a.users` | worker-a and edge-a |
| 10.1.0.54 | `node-b.users` | worker-b and edge-b |

Generate four distinct passwords through approved custody. Each verifier
file contains the two corresponding username and bcrypt pairs. Require
separate accounts from the weekly sender. Prepare the two files on svmf
under `/etc/apprise-sidecar/auth` with the same protected read access as
the sidecar private key. Render the [base template](../templates/apprise-sidecar.service)
with [authenticated_unit](../scripts/validate_sidecar.py) before installation
or replacement. The unrendered unit omits the required read-only auth
mount. Use the same module's `validate` with `authenticated=True` in a
separately authorized admission. Check root:65532 directory mode 0710,
file mode 0640 and effective UID 65532 access before use. Keep them
outside certificate rotation state.

On each proxy provision the [worker inputs](../../../homelab-server-configs/Caddy/docs/APPRISE_DELIVERY.md#candidate-installation-inputs)
and one root:caddy 0640 file `/etc/caddy/private/apprise-edge.header`
containing a single Caddy `header_up Authorization` directive with the quoted
Basic value for the node's edge account. No other file may match the
edge import. Keep this directory root:caddy 0750. Treat the directive as
trusted configuration. Keep admin output and adapted JSON private. The
restricted finalizer cannot read this secret. Check its empty wildcard
behavior separately from mandatory serving-process access.

Require both edge clients to replace the weekly authorization before
enforcing the backend policy. Verify the current sidecar strips headers
throughout transition. Confirm the new sidecar denies unauthenticated and
wrong-node POSTs, permits both valid accounts per node, and never forwards
Authorization or Proxy-Authorization. Recheck these controls on rotation.
Coordinate verifier and client replacement with recovery access retained.
Restore the prior sidecar before removing required edge credentials on
rollback. Keep worker queues stopped through outcome reconciliation.
No published listener or weekly sender change is authorized.

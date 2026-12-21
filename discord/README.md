# Read Discord notification history

Use Codex’s `discord.notification_history` to check whether an existing
alert appeared in **#homelab-notifications**. The reader returns UTC
timestamps and fixed topic and status matches. It cannot establish who
saw an alert, whether another destination received it or why delivery
failed. Use [W-043](../changes/2026-12-19-fleet-notification-security/RESULT.md#w-043-discord-evidence)
for qualification status.

## Set up a dedicated bot

1. In the [Developer Portal](https://discord.com/developers/applications),
   open the dedicated app or choose **New Application** to create one.
2. Under **Installation**, enable **Guild Install** and set **Install
   Link** to **None**. Click **Save Changes** before leaving this tab.
   Discord rejects a private app with a default authorization link.
   If an unsaved **Bot** edit blocks navigation, discard that edit first.
3. Under **Bot**, turn **Public Bot** off and **Message Content Intent**
   on. Leave presence and server member intents off. Save changes.
   Keep any token already stored. If you need to generate the initial
   token, use **Reset Token** only on the new dedicated bot and save it
   directly in Doppler. Never use a sender, webhook or user token.
4. If the bot is already in the homelab server, skip this step.
   Otherwise, as the app owner, open **OAuth2 → URL Generator**.
   Select the **bot** scope, choose **Guild Install** if prompted and
   leave all bot permissions unchecked. Open the generated URL yourself
   and select only the homelab server. Leave **Install Link** set to
   **None**. See [Discord’s bot authorization flow](https://docs.discord.com/developers/topics/oauth2#bot-authorization-flow).
5. In Discord, enable **User Settings → Advanced → Developer Mode**.
   Right-click the server icon for **Copy Server ID**, then right-click
   the channel for **Copy Channel ID**. In Doppler use project
   `homelab-dev`, config `dev_personal`. Save each value separately.
   Do not paste values into chat, a terminal command or a repository.

| Doppler name | Value |
| --- | --- |
| `DISCORD_HOMELAB_BOT_TOKEN` | Bot token alone, without the Bot prefix |
| `DISCORD_HOMELAB_GUILD_ID` | Server ID |
| `DISCORD_HOMELAB_CHANNEL_ID` | Channel ID |

### Limit inherited access

A bot with no assigned server privileges still inherits `@everyone`.
Leave shared roles and existing notification senders alone. Apply
overrides to the dedicated **bot member**.

1. For **General**, open **Edit Channel → Permissions**, select the bot
   member, deny **View Channel** and save. Leave **Sync Now** alone.
   Syncing replaces the bot override with the category permissions.
   The unsynced banner is expected for a deliberate channel override.
   For each other category open **Edit Category → Permissions**,
   add the bot and deny **View Channel** (red X). Check unsynced and
   uncategorized channels, including voice channels, individually.
   Do this for new channels too. Avoid syncing unrelated overrides.
2. Open **Edit Channel → Permissions** on the target. Add the bot.
   Allow **View Channel** and **Read Message History** (green check).
   Explicitly deny other available rights, including invites, reactions,
   messages, mentions, attachments, commands, threads and management.
   The neutral slash inherits existing rights. If the target is synced
   with a denied category, make its bot override explicit. Save and leave this channel unsynced too.
3. Review effective permissions. Apart from the limited exceptions below, stop if
   broad rights cannot be removed for this bot alone. A bot-specific
   deny on one channel does not protect future channels. Do not grant
   Administrator, Manage Server or Manage Channels to fix a read.

The approved exceptions cover **Create Expressions** and **Create Events**
inherited from `@everyone` only, plus one exact Server Hub navigation
entry (type 20). The reader rejects grants of either permission from
another role and unexpected Hub metadata. It cannot open the Hub or
exercise creation rights. Someone using the bot token directly could
exercise inherited rights. Recheck on role changes and revoke on exposure.

See Discord’s [permission resolution](https://docs.discord.com/developers/topics/permissions)
and [message history](https://docs.discord.com/developers/resources/message).
The reader checks identity, sole server membership, roles and channel
metadata before each history request. It refuses extra visible channels
or detected write grants. This requires server metadata, never another
channel’s messages. Threads, DMs, attachments and links have no read
route. These checks cannot prevent use of a stolen token elsewhere or
detect permission changes between the metadata and history requests.

## Install or replace the workstation reader

From the Notification checkout on Ubuntu with Python 3.11+, the signed-in
Doppler CLI at `/usr/bin/doppler` and Codex, run the offline tests. Check
for an existing installation and review any difference before replacing it.
Keep a known good copy for recovery.

```bash
python3 -B -m unittest discover -s discord
install -Dm700 discord/history.py "$HOME/.local/libexec/discord-evidence.py"
cmp discord/history.py "$HOME/.local/libexec/discord-evidence.py"
```

Merge this section once in the user’s private Codex config. Adjust the
absolute path on another workstation. Preserve every other registration.

```toml
[mcp_servers.discord]
command = "/usr/bin/python3"
args = ["-IB", "/home/aaron/.local/libexec/discord-evidence.py"]
enabled = true
enabled_tools = ["notification_history"]
startup_timeout_sec = 10
tool_timeout_sec = 60
```

Start a fresh session. Verify only `notification_history` appears for
Discord. Startup needs no secrets. Each read fetches only the three
named inputs through a subprocess pipe. No token goes into arguments,
Codex settings, shell profiles or a local message archive. The Doppler
account can have wider access. Keep its workstation login protected.

## Check evidence and recover

1. Ask for the latest five items. A single item can have no readable
   text. Check a known notification timestamp against
   Discord. For W-036 use `before=2026-12-18T16:17:00Z` and `limit=25`.
   Compare 16:10–16:17 UTC with the December 18 incident (10:10–10:17 CST).
   Never trigger a new notification for verification.
2. Results are newest first. The default is 25, maximum 100.
   Use an exclusive UTC cutoff with up to three fractional digits.
   Increase the limit if the page fills near the event. A timestamp
   boundary can skip messages sharing the same millisecond. Topic
   matches include embeds and can be ambiguous. Empty or unreadable
   results do not prove absence. Keep raw content private.
3. For missing inputs check Doppler login and names. For HTTP 401 check
   the dedicated token. For 403 or permission refusal review membership,
   role inheritance and channel overrides. For missing text check Message
   Content Intent. Respect rate limits and wait before retrying. Never
   disable the guard or query a second channel to test access.
4. On suspected exposure reset the dedicated token immediately in the
   portal. Replace its Doppler value and repeat the bounded checks.
   To withdraw access remove the dedicated bot from the server and
   revoke its token. Disable only this Codex registration and end
   existing sessions. Restore a reviewed helper and restart Codex for
   local regressions. Confirm existing integrations remain available.
   Until checks pass, use an operator’s sanitized timestamp comparison.

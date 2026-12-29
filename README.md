# Nest

A private archive of every conversation between Ahmed (فوزي) and Instinct: grouped by
topic and project, searchable, exportable, and readable in Arabic or English.

- **Site:** static HTML/CSS/JS on GitHub Pages, no build step, no third-party requests.
- **Data and auth:** his own Supabase project. Row level security means an anonymous
  visitor sees nothing; the site asks for an email and password before it loads a row.
- **Login:** Supabase email/password (GoTrue). Sign-ups are disabled in the project, so
  the only account is his.

```
index.html            app shell (login + archive)
assets/styles.css     design system, dark and light
assets/app.js         auth, data loading, views, search, export
assets/config.js      Supabase URL + anon key (filled at deploy time)
supabase/schema.sql   tables, indexes, RLS policies
scripts/export_dataset.py   conversations -> dataset.json   (tools box, needs the tools CLI)
scripts/push_supabase.py    dataset.json -> Supabase        (workspace box, needs network)
preview/              local harness that serves a dataset from files (no network)
```

## Data model

`nest_topics` (slug, bilingual name and description) → `nest_conversations`
(id, topic, bilingual title, channel, start/end, message count, preview) →
`nest_messages` (conversation_id, seq, role `user|assistant`, body, ts, has_media).

`nest_meta` holds `last_refresh`, shown in the sidebar and on the About page.

## What goes in the archive

Only real conversational turns. The source is `phone_messages` on the phone channels
(WhatsApp, iMessage, SMS, RCS) and the Instinct app chat, both sides of each exchange.
Assistant replies are read from the same table, so tool calls, tool results, internal
notices, reasoning, wake messages and budget notices can never reach the archive.
Agent-to-agent text that lands on his channel is filtered out, and rows that are not
something the two of them said to each other are left out.

Known gap: Telegram messages (Dec 2026) are not in the archive, because only his side of
those is recorded as a conversation row.

The archive content is not in this repository. It is served from Supabase behind
the site's login; this repo holds only the site's code. The one key in
`assets/config.js` is the Supabase anon key, which every visitor's browser
receives anyway and which RLS limits to reading the archive for a signed-in
user. The service_role key is never in the repo: the refresh reads it from the
vault at run time.

## Local preview

`preview/preview.html` serves the archive from `preview/data/*.json` with a mock
Supabase, so the site can be exercised without the network or a login:
`python3 -m http.server 8765` then open `/preview/preview.html` (add `?login=1`
for the sign-in screen, `?hash=#/c/<id>` for a conversation).

Headless screenshots on a bare Linux box show a box instead of every emoji,
because no emoji font is installed there. The site itself is fine: its font
stacks end with Apple Color Emoji, Segoe UI Emoji and Noto Color Emoji. For
faithful screenshots, drop `NotoColorEmoji.ttf` into `~/.fonts` and run
`fc-cache -f`.

## Refresh

The archive is rebuilt and pushed every day at 5 AM Riyadh time. Nothing in this
block depends on a previous run: it makes its own temp directory, clones the
repo, and deletes everything when it finishes.

```bash
# ---- box: tools (reads the observations database; no network) ----
set -euo pipefail
W=/tmp/nest-refresh; rm -rf "$W"; mkdir -p "$W"
tools observations sql --json --query "SELECT ts, service, author, body FROM phone_messages WHERE kind='message' AND service IN ('WhatsApp','iMessage','RCS','SMS','agent_chat','mobile_chat') ORDER BY ts" > "$W/rows.json"
[ -s "$W/rows.json" ] || { echo "NEST REFRESH FAILED: the observations query returned nothing"; exit 1; }
KEYPATH=$(tools vault write-file --name "Nest Supabase service key" --key password --return-channel none --json | jq -r '.path // empty')
[ -n "$KEYPATH" ] || { echo "NEST REFRESH FAILED: could not materialise the Supabase service key from the vault"; exit 1; }
printf '%s' "$KEYPATH" > "$W/keypath.txt"
tools workspace put --path "$W/rows.json" --path "$W/keypath.txt"

# ---- box: workspace (network, git, python) ----
set -euo pipefail
D=/tmp/nest-refresh
KEY=$(cat "$D/keypath.txt")
git clone --depth 1 -q https://github.com/afehe2121/Nest.git "$D/repo" || { echo "NEST REFRESH FAILED: git clone of the Nest repo"; exit 1; }
python3 "$D/repo/scripts/push_supabase.py" --rows "$D/rows.json" --service-key-file "$KEY" --schema nest || { echo "NEST REFRESH FAILED: Supabase push"; exit 1; }
rm -rf "$D"; rm -f "$KEY"
echo "NEST REFRESH OK"
```

What it needs from the vault, by name: **Nest Supabase service key** (a login
item whose password is the project's `service_role` key). The vault never hands a
script a readable secret, so the command asks the vault to place that one value
in a private file (mode 0600) for the length of the run, uses it, and deletes it.
The file lands in the workspace box's own home, which is where the push runs. The
project URL and the anon key are read from `assets/config.js` in the clone; they
are not secret.

A refresh never renames the archive: for a conversation id it has seen before,
the title and topic already stored in Supabase win. Only new sessions get named
from their first real message, and their topic is guessed from keywords.

For a local test without touching Supabase:

```bash
python3 scripts/push_supabase.py --rows /tmp/nest-refresh/rows.json --dry-run
```

`scripts/export_dataset.py --out PATH` does the same export from the tools box
when you want a `segments.json` file instead of raw rows.

## Deploy from scratch

1. Create a Supabase project, run `supabase/schema.sql` in the SQL editor.
2. Project settings → API: copy the URL and the `anon` key into `assets/config.js`.
3. Auth → Providers: email on, **sign-ups off**; Auth → Users: create his account
   (email + password, email confirmed) so no one else can register.
4. Push the dataset with `scripts/push_supabase.py` (service key in `/tmp/nest/service.txt`).
5. Push this folder to a GitHub repo, then Settings → Pages → deploy from `main` / root.
6. Keep the repo private if the plan allows Pages on private repos; otherwise the repo
   holds code only (no conversations, no secrets) and the site itself stays behind the
   login.

## Privacy

`noindex, nofollow` plus `robots.txt`, no analytics, no trackers, no external fonts or
scripts, and `referrer: no-referrer`. The anon key in `config.js` is public by design;
RLS is what protects the data. Writing to the tables is possible only with the service
role key, which never leaves the agent's machine.

## Credit

The original archive template's idea and structure is by **Aly EL Hawary**, credited on
the login screen and the About page.

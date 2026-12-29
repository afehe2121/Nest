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
supabase/schema.sql   tables, indexes, RLS policies (fresh project, public schema)
supabase/schema_nest.sql  the same inside schema `nest`, plus the profile
                      dimension and the files index
scripts/export_dataset.py   conversations -> dataset.json   (tools box, needs the tools CLI)
scripts/push_supabase.py    dataset.json -> Supabase        (workspace box, needs network)
preview/              local harness that serves a dataset from files (no network)
```

## Data model

`nest_profiles` (profile, bilingual name, note, where its data comes from,
`last_refresh`) → `nest_topics` (profile, slug, bilingual name and description) →
`nest_conversations` (profile, id, topic, bilingual title, channel, start/end,
message count, preview) → `nest_messages` (profile, conversation_id, seq, role
`user|assistant`, body, ts, has_media).

`nest_files` is the files index: profile, id, name, kind, extension, mime, size,
ts, source (`chat` or `email`), and for a chat file the conversation and message
sequence it came with. Names, types, sizes and dates only, never the bytes.

Every key is (profile, …), so two archives sit in the same tables and never
collide on a conversation id. `nest_meta` still holds a global `last_refresh`;
each profile carries its own, which is what the sidebar and About page show.

## Profiles

`main` is this account, and the refresh fills it. `egypt` is the second Instinct
on the Egyptian number: nothing here writes to it, because those conversations
are not in this observations database at all. It exists, it is switchable in the
UI, and it shows an empty state until that account pushes its own export into
the same schema with `PROFILE` set to `egypt` in `scripts/archive_taxonomy.py`.
An empty profile is not an error and nothing is invented to fill it.

## What goes in the archive

Only real conversational turns. The source is `phone_messages` on the phone channels
(WhatsApp, iMessage, SMS, RCS) and the Instinct app chat, both sides of each exchange.
Assistant replies are read from the same table, so tool calls, tool results, internal
notices, reasoning, wake messages and budget notices can never reach the archive.
Agent-to-agent text that lands on his channel is filtered out, and rows that are not
something the two of them said to each other are left out.

Known gap, stated as the database actually is: Telegram is not in the archive, and
nothing at all after 26 December 2026 is. The source, `phone_messages`, holds two
services only, WhatsApp and the app chat, and it has no rows on any service after
26 Dec. Telegram is not a message source here at all: his Telegram messages are
recorded only in the agent transcript (`chat_events`), which mixes them with tool
calls, runtime notices and other agents' messages, and which has no channel column,
so the archive cannot take them from there without dragging that noise in. Giving
Telegram its own message rows is an ingestion change, not a change to this site.

## The files index

Two sources, both read-only:

- **Files shared in a conversation.** Every attachment marker in a message:
  `[document: name.xlsx]` (WhatsApp sends the name), and `[image: shot.png]` /
  `[video: clip.mp4]` (the agent side names what it sent), plus the bare
  `[image]`, `[video]`, `[voice note]` and `[Sent N attachment(s)]` forms, which
  carry a kind and no name. The row keeps the conversation id and message
  sequence, so a file jumps straight to the message it appeared with.
- **Email attachments**, from the observations `attachments` table joined to the
  email it came with: name, mime, size, date, subject and sender. Small images
  that arrive inside every email body under a generic name (`image.png`,
  `image002.jpg`, under 40 KB) are signature strips rather than files anyone
  shared, so the push leaves them out.

The site cannot hand back the bytes of either kind: WhatsApp media is not stored
in the observations database, and an email attachment can only be fetched with
his Gmail token, not from a static page. So the page is an index and says so in
one line, instead of showing download buttons that would not work.

The archive content is not in this repository. It is served from Supabase behind
the site's login; this repo holds only the site's code. The one key in
`assets/config.js` is the Supabase anon key, which every visitor's browser
receives anyway and which RLS limits to reading the archive for a signed-in
user. The service_role key is never in the repo: the refresh reads it from the
vault at run time.

## Local preview

`preview/preview.html` serves the archive from `preview/data/*.json` with a mock
Supabase, so the site can be exercised without the network or a login.
`preview/build_preview.py` writes those files from the refresh's own inputs
(`python3 preview/build_preview.py /tmp/nest-refresh/rows.json /tmp/nest-refresh/attachments.json`),
so the harness shows the real archive, files index included:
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
tools observations sql --json --query "SELECT a.filename, a.mime_type, a.byte_size, a.position, e.message_id, e.subject, e.from_address, e.sent_at FROM attachments a JOIN emails e ON e.observation_id = a.observation_id ORDER BY e.sent_at" > "$W/attachments.json"
[ -s "$W/attachments.json" ] || echo "NEST REFRESH: no attachments query result, email files left as they are"
KEYPATH=$(tools vault write-file --name "Nest Supabase service key" --key password --return-channel none --json | jq -r '.path // empty')
[ -n "$KEYPATH" ] || { echo "NEST REFRESH FAILED: could not materialise the Supabase service key from the vault"; exit 1; }
printf '%s' "$KEYPATH" > "$W/keypath.txt"
tools workspace put --path "$W/rows.json" --path "$W/attachments.json" --path "$W/keypath.txt"

# ---- box: workspace (network, git, python) ----
set -euo pipefail
D=/tmp/nest-refresh
KEY=$(cat "$D/keypath.txt")
git clone --depth 1 -q https://github.com/afehe2121/Nest.git "$D/repo" || { echo "NEST REFRESH FAILED: git clone of the Nest repo"; exit 1; }
python3 "$D/repo/scripts/push_supabase.py" --rows "$D/rows.json" --attachments "$D/attachments.json" --service-key-file "$KEY" --schema nest || { echo "NEST REFRESH FAILED: Supabase push"; exit 1; }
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
python3 scripts/push_supabase.py --rows /tmp/nest-refresh/rows.json --attachments /tmp/nest-refresh/attachments.json --dry-run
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
scripts, and `referrer: no-referrer`. File names, email subjects and sender addresses
in the files index live in Supabase behind the same owner gate as the conversations,
never in this repo. The anon key in `config.js` is public by design;
RLS is what protects the data. Writing to the tables is possible only with the service
role key, which never leaves the agent's machine.

## Credit

The original archive template's idea and structure is by **Aly EL Hawary**, credited on
the login screen and the About page.

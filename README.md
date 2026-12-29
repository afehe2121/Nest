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

## Refresh

The archive is rebuilt and pushed every day at 5 AM Riyadh time with two
non-interactive commands, one per box:

```bash
# 1. tools box (reads the observations database)
mkdir -p /tmp/nest && python3 /tmp/nest/export_dataset.py && tools workspace put --path /tmp/nest/segments.json

# 2. workspace box (network + service key)
python3 /workspace/nest-site/scripts/push_supabase.py
```

`export_dataset.py` is `scripts/export_dataset.py` from this repo, copied into the
tools box; if the tools box is ever rebuilt, copy it back there before the first run.
It writes `/tmp/nest/segments.json`. The second command builds the archive from those
sessions, applies the curated titles and topics from `scripts/archive_taxonomy.py`,
and pushes to Supabase.

A refresh never renames the archive: for a conversation id it has seen before, the
title and topic already stored in Supabase win. Only new sessions get named
automatically, from their first real message, and their topic is guessed from
keywords. `--dry-run` builds the dataset without touching Supabase.

Credentials for the push live in files, never on a command line:
`/tmp/nest/url.txt` and `/tmp/nest/service.txt`.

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

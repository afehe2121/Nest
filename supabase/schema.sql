-- Nest: private archive of conversations with Instinct
-- Run once on a fresh Supabase project (SQL editor or management API).
-- Only signed-in users can read anything; anonymous access is revoked.

create table if not exists public.nest_topics (
  slug           text primary key,
  name_ar        text not null,
  name_en        text,
  description_ar text,
  description_en text,
  sort           int  not null default 0
);

create table if not exists public.nest_conversations (
  id            text primary key,
  topic_slug    text not null references public.nest_topics(slug) on delete cascade,
  title_ar      text not null,
  title_en      text,
  channel       text not null,
  started_at    timestamptz not null,
  ended_at      timestamptz not null,
  message_count int not null default 0,
  preview       text
);
create index if not exists nest_conversations_topic_idx
  on public.nest_conversations (topic_slug, started_at desc);

create table if not exists public.nest_messages (
  id              bigserial primary key,
  conversation_id text not null references public.nest_conversations(id) on delete cascade,
  seq             int  not null,
  role            text not null check (role in ('user', 'assistant')),
  body            text not null,
  ts              timestamptz not null,
  has_media       boolean not null default false,
  unique (conversation_id, seq)
);
create index if not exists nest_messages_conv_idx on public.nest_messages (conversation_id, seq);
create index if not exists nest_messages_ts_idx on public.nest_messages (ts desc);

create table if not exists public.nest_meta (
  key        text primary key,
  value      text not null,
  updated_at timestamptz not null default now()
);

alter table public.nest_topics        enable row level security;
alter table public.nest_conversations enable row level security;
alter table public.nest_messages      enable row level security;
alter table public.nest_meta          enable row level security;

drop policy if exists nest_topics_read on public.nest_topics;
drop policy if exists nest_conversations_read on public.nest_conversations;
drop policy if exists nest_messages_read on public.nest_messages;
drop policy if exists nest_meta_read on public.nest_meta;

create policy nest_topics_read        on public.nest_topics        for select to authenticated using (true);
create policy nest_conversations_read on public.nest_conversations for select to authenticated using (true);
create policy nest_messages_read      on public.nest_messages      for select to authenticated using (true);
create policy nest_meta_read          on public.nest_meta          for select to authenticated using (true);

revoke all on public.nest_topics, public.nest_conversations, public.nest_messages, public.nest_meta from anon;
grant select on public.nest_topics, public.nest_conversations, public.nest_messages, public.nest_meta to authenticated;

-- No insert/update/delete policy for anyone: the archive is written only by the
-- service role (the daily refresh), never from the browser.

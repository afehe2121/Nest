-- Nest in its own schema inside an existing Supabase project.
--
-- Use this instead of schema.sql when the archive shares a project with another
-- app. Everything it creates lives in schema `nest`. It reads nothing outside
-- that schema and changes nothing in `public`, in `auth` or in any other schema.
-- Safe to re-run.
--
-- Deploy steps, in this order:
--   1. run this file (SQL editor or management API)
--   2. register the owner (see the bottom of this file)
--   3. add `nest` to the project's exposed schemas, keeping `public` in the list
--   4. set dataSchema: "nest" in assets/config.js

create schema if not exists nest;

create table if not exists nest.nest_topics (
  slug           text primary key,
  name_ar        text not null,
  name_en        text,
  description_ar text,
  description_en text,
  sort           int  not null default 0
);

create table if not exists nest.nest_conversations (
  id            text primary key,
  topic_slug    text not null references nest.nest_topics(slug) on delete cascade,
  title_ar      text not null,
  title_en      text,
  channel       text not null,
  started_at    timestamptz not null,
  ended_at      timestamptz not null,
  message_count int not null default 0,
  preview       text
);
create index if not exists nest_conversations_topic_idx
  on nest.nest_conversations (topic_slug, started_at desc);

create table if not exists nest.nest_messages (
  id              bigserial primary key,
  conversation_id text not null references nest.nest_conversations(id) on delete cascade,
  seq             int  not null,
  role            text not null check (role in ('user', 'assistant')),
  body            text not null,
  ts              timestamptz not null,
  has_media       boolean not null default false,
  unique (conversation_id, seq)
);
create index if not exists nest_messages_conv_idx on nest.nest_messages (conversation_id, seq);
create index if not exists nest_messages_ts_idx on nest.nest_messages (ts desc);

create table if not exists nest.nest_meta (
  key        text primary key,
  value      text not null,
  updated_at timestamptz not null default now()
);

-- Who may read the archive. One row, written once at deploy time with the
-- service role. No policies: the API can never read or write it directly.
create table if not exists nest.nest_owner (
  user_id  uuid primary key,
  added_at timestamptz not null default now()
);

alter table nest.nest_topics        enable row level security;
alter table nest.nest_conversations enable row level security;
alter table nest.nest_messages      enable row level security;
alter table nest.nest_meta          enable row level security;
alter table nest.nest_owner         enable row level security;

-- The single gate every read passes through. Security definer so the check can
-- read nest_owner while the caller cannot.
create or replace function nest.is_owner()
returns boolean
language sql
stable
security definer
set search_path = nest, pg_temp
as $$
  select exists (select 1 from nest.nest_owner where user_id = auth.uid());
$$;

drop policy if exists nest_topics_read on nest.nest_topics;
drop policy if exists nest_conversations_read on nest.nest_conversations;
drop policy if exists nest_messages_read on nest.nest_messages;
drop policy if exists nest_meta_read on nest.nest_meta;

create policy nest_topics_read        on nest.nest_topics        for select to authenticated using (nest.is_owner());
create policy nest_conversations_read on nest.nest_conversations for select to authenticated using (nest.is_owner());
create policy nest_messages_read      on nest.nest_messages      for select to authenticated using (nest.is_owner());
create policy nest_meta_read          on nest.nest_meta          for select to authenticated using (nest.is_owner());

-- Anonymous visitors get nothing at all, not even the schema.
revoke all on schema nest from anon;
revoke all on all tables in schema nest from anon;
grant usage on schema nest to authenticated;
grant select on nest.nest_topics, nest.nest_conversations, nest.nest_messages, nest.nest_meta to authenticated;
grant execute on function nest.is_owner() to authenticated;

-- The daily refresh writes with the service role and nothing else does.
grant usage on schema nest to service_role;
grant all on all tables in schema nest to service_role;
grant all on all sequences in schema nest to service_role;

-- No insert/update/delete policy for any client role: the archive is written
-- only by the refresh, never from a browser.

-- Register the owner after running this file, from the SQL editor:
--   insert into nest.nest_owner (user_id)
--   select id from auth.users where email = 'OWNER_EMAIL'
--   on conflict do nothing;
-- Until that row exists, every read returns zero rows.

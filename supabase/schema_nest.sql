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
--
-- The archive holds more than one profile: this account's own conversations and,
-- later, another Instinct's export. Every archive row carries a `profile`, so the
-- two never mix. Files that were shared in a conversation get their own index.

create schema if not exists nest;

-- One row per profile. The refresh writes last_refresh; the labels are seeded
-- here so a fresh deploy is usable before the first push.
create table if not exists nest.nest_profiles (
  profile      text primary key,
  name_ar      text not null,
  name_en      text,
  note_ar      text,
  note_en      text,
  source_ar    text,
  source_en    text,
  last_refresh timestamptz,
  sort         int not null default 0
);

create table if not exists nest.nest_topics (
  profile        text not null default 'main',
  slug           text not null,
  name_ar        text not null,
  name_en        text,
  description_ar text,
  description_en text,
  sort           int  not null default 0,
  primary key (profile, slug)
);

create table if not exists nest.nest_conversations (
  profile       text not null default 'main',
  id            text not null,
  topic_slug    text not null,
  title_ar      text not null,
  title_en      text,
  channel       text not null,
  started_at    timestamptz not null,
  ended_at      timestamptz not null,
  message_count int not null default 0,
  preview       text,
  primary key (profile, id)
);
create index if not exists nest_conversations_topic_idx
  on nest.nest_conversations (topic_slug, started_at desc);

create table if not exists nest.nest_messages (
  id              bigserial primary key,
  profile         text not null default 'main',
  conversation_id text not null,
  seq             int  not null,
  role            text not null check (role in ('user', 'assistant')),
  body            text not null,
  ts              timestamptz not null,
  has_media       boolean not null default false,
  constraint nest_messages_profile_conv_seq_key unique (profile, conversation_id, seq)
);
create index if not exists nest_messages_conv_idx on nest.nest_messages (profile, conversation_id, seq);
create index if not exists nest_messages_ts_idx on nest.nest_messages (ts desc);

-- The files index: one row per file that appeared in a conversation or arrived
-- as an email attachment. Names, types, sizes and dates only, never the bytes.
create table if not exists nest.nest_files (
  profile         text not null default 'main',
  id              text not null,
  name            text not null default '',
  kind            text not null default 'file',
  ext             text,
  mime            text,
  size_bytes      bigint,
  ts              timestamptz not null,
  source          text not null check (source in ('chat', 'email')),
  conversation_id text,
  message_seq     int,
  subject         text,
  sender          text,
  primary key (profile, id)
);
create index if not exists nest_files_ts_idx   on nest.nest_files (profile, ts desc);
create index if not exists nest_files_conv_idx on nest.nest_files (profile, conversation_id, message_seq);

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

-- ---------------------------------------------------------------- profiles --
-- An archive that predates profiles has no profile column yet. Add it with a
-- default, then move the keys onto (profile, ...) so two profiles can hold the
-- same conversation id without colliding. Every statement below is idempotent.

alter table nest.nest_topics        add column if not exists profile text not null default 'main';
alter table nest.nest_conversations add column if not exists profile text not null default 'main';
alter table nest.nest_messages      add column if not exists profile text not null default 'main';

-- Foreign keys first, then the keys they point at.
alter table nest.nest_messages drop constraint if exists nest_messages_conversation_id_fkey;
alter table nest.nest_messages drop constraint if exists nest_messages_profile_conv_fkey;
alter table nest.nest_messages drop constraint if exists nest_messages_conversation_id_seq_key;
alter table nest.nest_messages drop constraint if exists nest_messages_profile_conv_seq_key;
alter table nest.nest_conversations drop constraint if exists nest_conversations_topic_slug_fkey;
alter table nest.nest_conversations drop constraint if exists nest_conversations_topic_fkey;

alter table nest.nest_topics        drop constraint if exists nest_topics_pkey;
alter table nest.nest_conversations drop constraint if exists nest_conversations_pkey;

alter table nest.nest_topics        add constraint nest_topics_pkey        primary key (profile, slug);
alter table nest.nest_conversations add constraint nest_conversations_pkey primary key (profile, id);

alter table nest.nest_conversations
  add constraint nest_conversations_topic_fkey
  foreign key (profile, topic_slug) references nest.nest_topics (profile, slug) on delete cascade;

alter table nest.nest_messages
  add constraint nest_messages_profile_conv_fkey
  foreign key (profile, conversation_id) references nest.nest_conversations (profile, id) on delete cascade;

alter table nest.nest_messages
  add constraint nest_messages_profile_conv_seq_key unique (profile, conversation_id, seq);

-- ------------------------------------------------------------------- RLS ----

alter table nest.nest_profiles      enable row level security;
alter table nest.nest_topics        enable row level security;
alter table nest.nest_conversations enable row level security;
alter table nest.nest_messages      enable row level security;
alter table nest.nest_files         enable row level security;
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

drop policy if exists nest_profiles_read      on nest.nest_profiles;
drop policy if exists nest_topics_read        on nest.nest_topics;
drop policy if exists nest_conversations_read on nest.nest_conversations;
drop policy if exists nest_messages_read      on nest.nest_messages;
drop policy if exists nest_files_read         on nest.nest_files;
drop policy if exists nest_meta_read          on nest.nest_meta;

create policy nest_profiles_read      on nest.nest_profiles      for select to authenticated using (nest.is_owner());
create policy nest_topics_read        on nest.nest_topics        for select to authenticated using (nest.is_owner());
create policy nest_conversations_read on nest.nest_conversations for select to authenticated using (nest.is_owner());
create policy nest_messages_read      on nest.nest_messages      for select to authenticated using (nest.is_owner());
create policy nest_files_read         on nest.nest_files         for select to authenticated using (nest.is_owner());
create policy nest_meta_read          on nest.nest_meta          for select to authenticated using (nest.is_owner());

-- Anonymous visitors get nothing at all, not even the schema.
revoke all on schema nest from anon;
revoke all on all tables in schema nest from anon;
grant usage on schema nest to authenticated;
grant select on nest.nest_profiles, nest.nest_topics, nest.nest_conversations,
                nest.nest_messages, nest.nest_files, nest.nest_meta to authenticated;
grant execute on function nest.is_owner() to authenticated;

-- The daily refresh writes with the service role and nothing else does.
grant usage on schema nest to service_role;
grant all on all tables in schema nest to service_role;
grant all on all sequences in schema nest to service_role;

-- No insert/update/delete policy for any client role: the archive is written
-- only by the refresh, never from a browser.

-- The two profiles. `main` is this account; `egypt` is the second Instinct on
-- the Egyptian number, which fills itself from that account's own export.
insert into nest.nest_profiles (profile, name_ar, name_en, note_ar, note_en, source_ar, source_en, sort)
values
  ('main',
   'إنستنكت الأساسي', 'Main Instinct',
   'أرشيف الحساب ده.', 'This account''s archive.',
   'بيتبعت من الحساب ده كل يوم 5 الصبح.',
   'Pushed from this account, every day at 5 AM.',
   1),
  ('egypt',
   'إنستنكت - الرقم المصري', 'Instinct - Egyptian number',
   'لسه فاضي.', 'Still empty.',
   'بيتملّى لما الحساب التاني يبعت تصدير بنفسه. المحادثات دي مش متخزنة هنا.',
   'Filled when that account pushes its own export. Those conversations are not stored here.',
   2)
on conflict (profile) do update
  set name_ar = excluded.name_ar, name_en = excluded.name_en,
      note_ar = excluded.note_ar, note_en = excluded.note_en,
      source_ar = excluded.source_ar, source_en = excluded.source_en,
      sort = excluded.sort;

-- Register the owner after running this file, from the SQL editor:
--   insert into nest.nest_owner (user_id)
--   select id from auth.users where email = 'OWNER_EMAIL'
--   on conflict do nothing;
-- Until that row exists, every read returns zero rows.

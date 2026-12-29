#!/usr/bin/env python3
"""Ingest another account's archive into Nest from its own tables.

This is the Nest-side half of the bridge. It is meant to be dropped next to
scripts/push_supabase.py in the Nest repo and run by the refresh, after the
normal push. It reads ONLY the other account's tables (public.inst_conversations,
public.inst_messages, public.inst_files, public.inst_meta) and writes ONLY Nest's
own tables (nest.nest_profiles, nest.nest_topics, nest.nest_conversations,
nest.nest_messages, nest.nest_files, nest.nest_meta). It reads nothing in public
that belongs to another project.

Why a separate profile: the other account's archive is not this account's
conversations, and the Nest schema already keeps archives apart by `profile`.
Writing those rows into `main` would mix two accounts in one profile. This
script writes into the empty profile Ahmed pointed at (`egypt`, the one Nest
shows as "إنستنكت - الرقم المصري") and leaves that row's name and notes alone.

    python3 scripts/ingest_from_inst.py --service-key-file /tmp/nest/service.txt
    python3 scripts/ingest_from_inst.py --profile egypt --topic general --dry-run

The profile it writes to already exists in Nest and is never renamed or reseeded
here: the only write that touches the profile row is its last_refresh stamp.

A conversation title or preview that carries a password placeholder, a URL with
userinfo or a bare long token is written as a fixed credential line instead, and
a plain shared link as a fixed link line, so neither a pasted connection string
nor a raw URL becomes a page label.

Credentials are read from a file so they never appear on a command line.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SCHEMA_SRC = "public"   # the other account's tables
SCHEMA_DST = "nest"     # Nest's own tables
PROFILE = "egypt"   # the existing empty profile Ahmed pointed at; never renamed or reseeded here
TOPIC = "general"
CHUNK = 200


# A title or preview that carries a credential never reaches the page. The other
# account's archive holds pasted connection strings and long tokens, and a
# conversation title is rendered in the conversation list and again on every
# file row it owns. The replacement is fixed text, so every refresh produces the
# same value and the neutral title stays put instead of flipping back to the
# source text on the next run.
# Two labels, because a pasted link is not a credential and saying so would be
# false: a title or preview that carries a password placeholder, a URL with
# userinfo in it, or a bare long token becomes the credential line; a plain
# shared link becomes the link line.
CRED_AR = "رسالة فيها بيانات اتصال"
CRED_EN = "A message with connection details"
LINK_AR = "رسالة فيها لينك"
LINK_EN = "A message with a link"
_PLACEHOLDER = re.compile(r"(?i)(<password>|\[password\]|\{password\}|password\s*[:=]|passwd\s*[:=]|pwd\s*[:=]|\*{4,}|x{8,}|•{4,})")
_LONG_TOKEN = re.compile(r"\S{32,}")
_SCHEME = re.compile(r"[a-zA-Z][a-zA-Z0-9+.\-]*://(\S*)")


def text_kind(text):
    """None for ordinary text, 'credential' or 'link' for text that must not show."""
    if not text:
        return None
    if _PLACEHOLDER.search(text):
        return "credential"
    if "://" in text:
        for m in _SCHEME.finditer(text):
            userinfo = m.group(1).split("/")[0]
            if "@" in userinfo:      # user:password@host inside the URL
                return "credential"
        return "link"
    if _LONG_TOKEN.search(text):     # a pasted key with no scheme at all
        return "credential"
    return None


def safe_title(title_ar, title_en):
    """A title pair that must not show becomes the matching fixed pair."""
    kind = text_kind(title_ar) or text_kind(title_en)
    if kind == "credential":
        return CRED_AR, CRED_EN
    if kind == "link":
        return LINK_AR, LINK_EN
    return title_ar, title_en



def request(url, key, path, method="GET", body=None, prefer=None, schema=None):
    headers = {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"}
    if schema:
        headers["Accept-Profile"] = schema
        headers["Content-Profile"] = schema
    if prefer:
        headers["Prefer"] = prefer
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url + path, data=data, headers=headers, method=method)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as res:
                raw = res.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", "replace")[:400]
            if err.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise SystemExit("HTTP %s on %s %s\n%s" % (err.code, method, path, detail))


PAGE = 1000  # Supabase PostgREST caps a response at max-rows (1000 by default)


def get_all(url, key, path, schema=None):
    """Every row of a list endpoint, paged with Range headers.

    A single GET silently stops at the project's max-rows setting, which is 1000
    here: the messages read would have lost a third of the archive without an
    error. Paging until a short page comes back is the only safe read.
    """
    rows, start = [], 0
    while True:
        headers = {"apikey": key, "Authorization": "Bearer " + key,
                   "Range": "%d-%d" % (start, start + PAGE - 1), "Range-Unit": "items"}
        if schema:
            headers["Accept-Profile"] = schema
        req = urllib.request.Request(url + path, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=120) as res:
            page = json.loads(res.read() or b"[]")
        rows.extend(page)
        if len(page) < PAGE:
            return rows
        start += PAGE


def count_of(url, key, path, schema=None):
    """How many rows a filtered path holds, without downloading them."""
    headers = {"apikey": key, "Authorization": "Bearer " + key,
               "Prefer": "count=exact", "Range": "0-0"}
    if schema:
        headers["Accept-Profile"] = schema
    req = urllib.request.Request(url + path, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=120) as res:
        rng = res.headers.get("Content-Range") or ""
    try:
        return int(rng.rsplit("/", 1)[-1])
    except ValueError:
        return -1


def main():
    args = sys.argv[1:]
    url = args[args.index("--url") + 1] if "--url" in args else "https://yowhwfblqurfdzvhpjvg.supabase.co"
    key = open(args[args.index("--service-key-file") + 1]).read().strip()
    profile = args[args.index("--profile") + 1] if "--profile" in args else PROFILE
    topic = args[args.index("--topic") + 1] if "--topic" in args else TOPIC
    dry = "--dry-run" in args
    if not key:
        raise SystemExit("empty service key file")

    # 1. Read the other account's archive. Nothing else in public is touched.
    convs = get_all(url, key, "/rest/v1/inst_conversations?select=*&order=started_at", schema=SCHEMA_SRC)
    if not convs:
        print("nothing to ingest")
        return
    msgs = get_all(url, key, "/rest/v1/inst_messages?select=conversation_id,seq,role,body,ts,has_media"
                             "&order=conversation_id,seq", schema=SCHEMA_SRC)
    files = get_all(url, key, "/rest/v1/inst_files?select=id,conversation_id,message_seq,name,kind,ext,"
                              "mime,size_bytes,ts,source,url&order=conversation_id,message_seq",
                    schema=SCHEMA_SRC)
    meta = {m["key"]: m["value"] for m in
            get_all(url, key, "/rest/v1/inst_meta?select=key,value", schema=SCHEMA_SRC)}
    by_conv = {}
    for m in msgs:
        by_conv.setdefault(m["conversation_id"], []).append(m)
    files_by_conv = {}
    for f in files:
        files_by_conv.setdefault(f["conversation_id"], []).append(f)
    print("source: %d conversations, %d messages, %d files" % (len(convs), len(msgs), len(files)))

    # 3. Conversations and their messages, in the same shape push_supabase.py writes.
    conv_rows, msg_rows = [], []
    for c in convs:
        title_ar, title_en = safe_title(c["title_ar"], c.get("title_en"))
        preview = c.get("preview")
        preview_kind = text_kind(preview)
        if preview_kind == "credential":
            preview = CRED_AR
        elif preview_kind == "link":
            preview = LINK_AR
        conv_rows.append({"profile": profile, "id": c["id"], "topic_slug": topic,
                          "title_ar": title_ar, "title_en": title_en,
                          "channel": c.get("channel") or "Telegram",
                          "started_at": c["started_at"], "ended_at": c["ended_at"],
                          "message_count": c.get("message_count") or len(by_conv.get(c["id"], [])),
                          "preview": preview})
        for m in by_conv.get(c["id"], []):
            msg_rows.append({"profile": profile, "conversation_id": c["id"], "seq": m["seq"],
                             "role": m["role"], "body": m["body"], "ts": m["ts"],
                             "has_media": bool(m.get("has_media"))})
    # nest_files.source only accepts 'chat' or 'email'; every row here came from a
    # conversation, so it maps to 'chat'. The original channel is kept in the name
    # of the row's own id, and in the conversation row's channel.
    file_rows = [{"profile": profile, "id": f["id"], "name": f.get("name") or "",
                  "kind": f.get("kind") or "file", "ext": f.get("ext"), "mime": f.get("mime"),
                  "size_bytes": f.get("size_bytes"), "ts": f["ts"], "source": "chat",
                  "conversation_id": f["conversation_id"], "message_seq": f["message_seq"],
                  "subject": None, "sender": None} for f in files]

    print("target: %d conversations, %d messages, %d files under profile %r, topic %r"
          % (len(conv_rows), len(msg_rows), len(file_rows), profile, topic))
    if dry:
        # Dry mode reads nothing outside our own tables: no nest_* query happens
        # until this point.
        return

    # 2. The profile already exists and keeps its name and notes exactly as they
    #    are: this script never inserts, renames or reseeds a profile row. It only
    #    stamps last_refresh on it at the end.
    have_profile = request(url, key, "/rest/v1/nest_profiles?select=profile&profile=eq."
                           + urllib.parse.quote(profile, safe=""), schema=SCHEMA_DST) or []
    if not have_profile:
        raise SystemExit("profile %r does not exist in nest.nest_profiles; nothing was written" % profile)

    # The topic row for this profile is a real requirement: nest_conversations has
    # a foreign key on (profile, topic_slug). The labels are copied from the same
    # slug under another profile so there is one taxonomy, not two.
    tpl = (request(url, key, "/rest/v1/nest_topics?select=name_ar,name_en,description_ar,description_en,sort"
                                 "&slug=eq." + urllib.parse.quote(topic) + "&limit=1", schema=SCHEMA_DST) or [])
    if not tpl:
        raise SystemExit("topic %r does not exist in nest.nest_topics; create it first" % topic)
    topic_row = dict(tpl[0], profile=profile, slug=topic)
    already = request(url, key, "/rest/v1/nest_topics?select=slug&profile=eq."
                      + urllib.parse.quote(profile, safe="") + "&slug=eq." + urllib.parse.quote(topic)
                      + "&limit=1", schema=SCHEMA_DST) or []
    if already:
        topic_row = None  # this profile already has its own topic row; leave it as it is

    if topic_row:
        request(url, key, "/rest/v1/nest_topics?on_conflict=profile,slug", "POST", [topic_row],
                prefer="resolution=merge-duplicates,return=minimal", schema=SCHEMA_DST)
    request(url, key, "/rest/v1/nest_conversations?on_conflict=profile,id", "POST", conv_rows,
            prefer="resolution=merge-duplicates,return=minimal", schema=SCHEMA_DST)

    # Messages are rewritten per conversation only when their count changed, so a
    # normal refresh touches nothing it does not have to.
    existing = {(c["id"], c["message_count"]) for c in
                get_all(url, key, "/rest/v1/nest_conversations?select=id,message_count&profile=eq."
                        + urllib.parse.quote(profile, safe=""), schema=SCHEMA_DST)}
    for c in convs:
        rows = [r for r in msg_rows if r["conversation_id"] == c["id"]]
        q = ("/rest/v1/nest_messages?profile=eq." + urllib.parse.quote(profile, safe="")
             + "&conversation_id=eq." + urllib.parse.quote(c["id"], safe=""))
        have = count_of(url, key, q + "&select=seq", schema=SCHEMA_DST)
        if have == len(rows):
            continue
        request(url, key, q, "DELETE", schema=SCHEMA_DST)
        for i in range(0, len(rows), CHUNK):
            request(url, key, "/rest/v1/nest_messages?on_conflict=profile,conversation_id,seq", "POST",
                    rows[i:i + CHUNK], prefer="resolution=merge-duplicates,return=minimal", schema=SCHEMA_DST)

    # Files, like messages, are rewritten per conversation only when their count
    # changed. push_supabase.py rebuilds its own 'chat' file rows from scratch on
    # every run, so these are deleted and inserted per conversation here as well.
    for c in convs:
        rows = [r for r in file_rows if r["conversation_id"] == c["id"]]
        q = ("/rest/v1/nest_files?profile=eq." + urllib.parse.quote(profile, safe="")
             + "&conversation_id=eq." + urllib.parse.quote(c["id"], safe=""))
        have = count_of(url, key, q + "&select=id", schema=SCHEMA_DST)
        if have == len(rows):
            continue
        request(url, key, q, "DELETE", schema=SCHEMA_DST)
        for i in range(0, len(rows), CHUNK):
            request(url, key, "/rest/v1/nest_files?on_conflict=profile,id", "POST",
                    rows[i:i + CHUNK], prefer="resolution=merge-duplicates,return=minimal",
                    schema=SCHEMA_DST)

    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    # The only write that ever touches the profile row: its refresh stamp.
    request(url, key, "/rest/v1/nest_profiles?profile=eq." + urllib.parse.quote(profile, safe=""),
            "PATCH", {"last_refresh": now}, schema=SCHEMA_DST)
    print("done", now)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Step 2 of the Nest refresh: turn the observation rows into the archive and
push it to Supabase. Runs in the workspace box (it needs network).

    python3 scripts/push_supabase.py --rows rows.json --attachments attachments.json
    python3 scripts/push_supabase.py --rows rows.json --dry-run

Credentials are read from files so they never appear on a command line:
    /tmp/nest/url.txt       https://<project-ref>.supabase.co
    /tmp/nest/service.txt   the project's service_role key
(or SUPABASE_URL / SUPABASE_SERVICE_KEY in the environment).

What it does
  * drops agent-to-agent text, splits the few mixed sessions, and gives every
    conversation the id of its first message (stable across refreshes);
  * names conversations from the curated map in scripts/archive_taxonomy.py,
    falling back to the first real message for anything new;
  * keeps the title and topic already stored in Supabase for ids it has seen, so
    a refresh never renames the archive;
  * rewrites the messages of a conversation whose message count changed, and
    deletes conversations that disappeared;
  * indexes the files: every attachment marker inside a conversation, and every
    email attachment from the attachments query (names, types, sizes, dates and
    where each one appeared, never the bytes);
  * writes everything under one profile (archive_taxonomy.PROFILE), so a second
    Instinct's export can live in the same store without touching this one;
  * stamps nest_profiles.last_refresh and nest_meta.last_refresh.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archive_taxonomy import CURATED, KEYWORDS, NOT_USER, PROFILE, PROFILES, SPLITS, TOPICS  # noqa: E402
from segments import GAP_MINUTES, parse_ts, rows_from_result, segments_payload  # noqa: E402

SEGMENTS = "/tmp/nest/segments.json"
CONFIG_JS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "config.js")
CHUNK = 200
# Attachment markers as they arrive on his channels. The agent side names the
# file it sent ("[image: shot.png]"); WhatsApp sends the bare kind. Both forms,
# plus documents, voice notes and the batched "Sent N attachment(s)" line.
MEDIA_RE = re.compile(
    r"^\[(image|video)(?::\s*([^\]]+))?\]\s*"
    r"|^\[document:\s*([^\]]+)\]\s*"
    r"|^\[voice note\]\s*"
    r"|^\[Sent (\d+) attachment(?:\(s\))?\]\s*"
    r"|^\[Received (\d+) Telegram attachment(?:\(s\))?\]\s*"
)


def parse_media(body):
    """-> {kind, name} for an attachment marker, or None for ordinary text."""
    hit = MEDIA_RE.match(body or "")
    if not hit:
        return None
    if hit.group(1):
        return {"kind": hit.group(1), "name": (hit.group(2) or "").strip()}
    if hit.group(3):
        return {"kind": "document", "name": hit.group(3).strip()}
    if hit.group(4) or hit.group(5):
        return {"kind": "attachment", "name": ""}
    return {"kind": "voice", "name": ""}

# Inline images that come with almost every email body: a logo or a signature
# strip, named generically and tiny. They are not files anyone shared, so the
# index leaves them out. Everything else with a real name is kept.
SIGNATURE_RE = re.compile(r"^(image\d*|attachment\d*|noname|image)\d*\.(png|jpe?g|gif)$", re.I)
SIGNATURE_MAX_BYTES = 40000


def env_or_file(name, path):
    value = os.environ.get(name)
    if value:
        return value.strip()
    with open(path) as fh:
        return fh.read().strip()


def conv_id(ts):
    return "c" + datetime.datetime.fromisoformat(ts).strftime("%Y%m%d%H%M")


def clean(body):
    return re.sub(r"\s+", " ", MEDIA_RE.sub("", body)).strip()


def guess_topic(text):
    low = text.lower()
    best, score = "general", 0
    for slug, words in KEYWORDS.items():
        n = sum(low.count(w) for w in words)
        if n > score:
            best, score = slug, n
    return best


def file_ext(name):
    if not name or "." not in name:
        return None
    ext = name.rsplit(".", 1)[-1].strip().lower()
    return ext[:12] if ext and len(ext) <= 12 and re.fullmatch(r"[a-z0-9]+", ext) else None


def chat_files(cid, messages):
    """One row per attachment marker in a conversation.

    The archive keeps the marker, not the bytes: WhatsApp and the app chat give
    us a name only for documents. Images, videos and voice notes get no name,
    so the row carries its kind and the page shows the kind in his language.
    """
    out = []
    for m in messages:
        media = parse_media(m["body"])
        if not media:
            continue
        name, kind = media["name"], media["kind"]
        out.append({
            "profile": PROFILE,
            "id": "m:%s:%d" % (cid, m["seq"]),
            "name": name,
            "kind": kind,
            "ext": file_ext(name),
            "mime": None,
            "size_bytes": None,
            "ts": m["ts"],
            "source": "chat",
            "conversation_id": cid,
            "message_seq": m["seq"],
            "subject": None,
            "sender": None,
        })
    return out


def dicts_from_result(data):
    """A `tools observations sql --json` result as plain dicts, untouched."""
    cols = data["columns"]
    return [dict(zip(cols, r)) for r in data["rows"]]


def email_kind(mime):
    mime = (mime or "").lower()
    if mime.startswith("image/"):
        return "image"
    if mime.startswith("video/"):
        return "video"
    if mime.startswith("audio/"):
        return "voice"
    return "document"


def email_files(rows):
    """Rows from the attachments query: what arrived with his mail."""
    out = []
    for r in rows:
        name = (r.get("filename") or "").strip()
        size = int(r["byte_size"]) if r.get("byte_size") not in (None, "") else None
        mime = r.get("mime_type") or None
        if SIGNATURE_RE.match(name) and (size or 0) < SIGNATURE_MAX_BYTES:
            continue
        if not name:
            continue
        try:
            ts = parse_ts(r["sent_at"]).isoformat()
        except Exception:
            continue
        out.append({
            "profile": PROFILE,
            "id": "e:%s:%s" % (r.get("message_id") or "", r.get("position") or 0),
            "name": name[:200],
            "kind": email_kind(mime),
            "ext": file_ext(name),
            "mime": mime,
            "size_bytes": size,
            "ts": ts,
            "source": "email",
            "conversation_id": None,
            "message_seq": None,
            "subject": (r.get("subject") or "")[:300] or None,
            "sender": r.get("from_address") or None,
        })
    return out


PASTED_RE = re.compile(r"^(Welcome to |Do you want to continue|Enabling APIs|\$ |> )", re.I)
URL_RE = re.compile(r"^https?://\S+\s*")


def telegram_title(msgs):
    """A title from his own words: skip a pasted URL, a terminal banner, and the
    attachment markers Telegram leaves behind, then fall back to the first line."""
    for m in msgs:
        text = clean(m["body"])
        if not text or parse_media(m["body"]):
            continue
        text = URL_RE.sub("", text).strip()
        if len(text) < 12 or PASTED_RE.match(text):
            continue
        return text
    for m in msgs:
        text = URL_RE.sub("", clean(m["body"])).strip()
        if text:
            return text
    return ""


def telegram_conversations(rows):
    """His Telegram messages, his side only.

    The transcript records what he sent on Telegram (`kind = inbound_telegram`)
    but not what Instinct answered there: the reply is sent by a tool call and
    the only copy is in the tool result. So a Telegram conversation here holds
    his messages in order, and the conversation view says so in one line. Ids
    are prefixed with `t` so they can never collide with a `c` conversation
    that starts in the same minute.
    """
    msgs = []
    for r in rows:
        body = (r.get("text") or "").strip()
        if not body:
            continue
        msgs.append({"ts": parse_ts(r["ts"]).isoformat(), "body": body})
    msgs.sort(key=lambda m: m["ts"])

    parts, cur = [], None
    for m in msgs:
        t = datetime.datetime.fromisoformat(m["ts"])
        if cur and (t - cur["last"]).total_seconds() <= GAP_MINUTES * 60:
            cur["msgs"].append(m)
            cur["last"] = t
        else:
            cur = {"msgs": [m], "last": t}
            parts.append(cur)

    convs = []
    for part in parts:
        first = part["msgs"][0]
        cid = "t" + datetime.datetime.fromisoformat(first["ts"]).strftime("%Y%m%d%H%M")
        preview = telegram_title(part["msgs"])[:180]
        topic, title_ar, title_en = CURATED.get(cid, (None, None, None))
        if not topic:
            topic = guess_topic(" ".join(m["body"] for m in part["msgs"][:12]))
            title_ar = (preview or "محادثة تليجرام")[:70]
            title_en = ""
        messages = [{
            "profile": PROFILE,
            "seq": i,
            "role": "user",
            "body": m["body"],
            "ts": m["ts"],
            "has_media": bool(parse_media(m["body"])),
        } for i, m in enumerate(part["msgs"])]
        convs.append({
            "profile": PROFILE,
            "id": cid,
            "topic": topic,
            "title_ar": title_ar,
            "title_en": title_en,
            "channel": "Telegram",
            "started_at": part["msgs"][0]["ts"],
            "ended_at": part["msgs"][-1]["ts"],
            "preview": preview,
            "messages": messages,
            # Telegram attachments stay out of the files index: the transcript
            # keeps a bare marker with no name, so an entry there would be a
            # row he cannot identify. The marker still renders in the thread.
            "files": [],
        })
    return convs


def build(segments):
    convs = []
    for seg in segments["segments"]:
        msgs = [m for m in seg["messages"] if not any(m["body"].startswith(x) for x in NOT_USER)]
        if not msgs:
            continue
        sid = conv_id(msgs[0]["ts"])
        parts, rest = [], msgs
        for marker in SPLITS.get(sid, []):
            idx = next((i for i, m in enumerate(rest) if marker in m["body"]), None)
            if idx is None or idx == 0:
                continue
            parts.append(rest[:idx])
            rest = rest[idx:]
        parts.append(rest)
        for part in parts:
            if not part:
                continue
            cid = conv_id(part[0]["ts"])
            first_user = next((m["body"] for m in part if m["role"] == "user"), part[0]["body"])
            # preview: first message with something to read in it, not a bare attachment
            preview = ""
            for m in part:
                if m["role"] != "user":
                    continue
                text = clean(m["body"])
                if len(text) >= 12:
                    preview = text[:180]
                    break
            if not preview:
                for m in part:
                    text = clean(m["body"])
                    if len(text) >= 12 and not re.fullmatch(r"https?://\S+", text):
                        preview = text[:180]
                        break
            topic, title_ar, title_en = CURATED.get(cid, (None, None, None))
            if not topic:
                topic = guess_topic(" ".join(m["body"] for m in part[:12]))
                title_ar = (preview or "محادثة")[:70]
                title_en = ""
            messages = [{
                "profile": PROFILE,
                "seq": i,
                "role": m["role"],
                "body": m["body"],
                "ts": m["ts"],
                "has_media": bool(parse_media(m["body"])),
            } for i, m in enumerate(part)]
            convs.append({
                "profile": PROFILE,
                "id": cid,
                "topic": topic,
                "title_ar": title_ar,
                "title_en": title_en,
                "channel": seg["channel"],
                "started_at": part[0]["ts"],
                "ended_at": part[-1]["ts"],
                "preview": preview,
                "messages": messages,
                "files": chat_files(cid, messages),
            })
    return {
        "profile": PROFILE,
        "topics": [dict(profile=PROFILE, slug=t[0], name_ar=t[1], name_en=t[2], description_ar=t[3],
                        description_en=t[4], sort=t[5]) for t in TOPICS],
        "conversations": convs,
    }


SCHEMA = None


def request(url, key, path, method="GET", body=None, prefer=None, schema=None):
    schema = schema or SCHEMA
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
            detail = err.read().decode("utf-8", "replace")[:500]
            if err.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise SystemExit("HTTP %s on %s %s\n%s" % (err.code, method, path, detail))
        except urllib.error.URLError:
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    return None


def flag(args, name, default=None):
    return args[args.index(name) + 1] if name in args else default


def project_url(args):
    url = flag(args, "--url")
    if not url and os.path.exists(CONFIG_JS):
        found = re.search(r'supabaseUrl\s*:\s*["\']([^"\']+)["\']', open(CONFIG_JS).read())
        if found and found.group(1).strip():
            url = found.group(1).strip()
    if not url:
        url = env_or_file("SUPABASE_URL", "/tmp/nest/url.txt")
    return url.rstrip("/")


def push_rows(url, key, table, rows, conflict, label):
    total = 0
    for i in range(0, len(rows), CHUNK):
        batch = rows[i:i + CHUNK]
        request(url, key, "/rest/v1/%s?on_conflict=%s" % (table, conflict), "POST", batch,
                prefer="resolution=merge-duplicates,return=minimal")
        total += len(batch)
    print("%s: %d" % (label, total))


def main():
    global SCHEMA
    args = sys.argv[1:]
    SCHEMA = flag(args, "--schema")
    rows_path = flag(args, "--rows")
    segments_path = flag(args, "--segments", SEGMENTS)
    attachments_path = flag(args, "--attachments")
    telegram_path = flag(args, "--telegram")
    dry = "--dry-run" in args

    if rows_path:
        payload = segments_payload(rows_from_result(json.load(open(rows_path))))
    else:
        payload = json.load(open(segments_path))

    data = build(payload)
    mail_files = []
    if attachments_path:
        mail_files = email_files(dicts_from_result(json.load(open(attachments_path))))

    if telegram_path:
        tg = telegram_conversations(dicts_from_result(json.load(open(telegram_path))))
        data["conversations"].extend(tg)
        print("telegram conversations:", len(tg),
              "messages:", sum(len(c["messages"]) for c in tg))

    final = os.path.join(os.path.dirname(os.path.abspath(rows_path or segments_path)), "dataset.json")
    json.dump(data, open(final, "w"), ensure_ascii=False, indent=1)
    convs = data["conversations"]
    chat_file_rows = [f for c in convs for f in c["files"]]
    print("profile:", PROFILE)
    print("conversations:", len(convs), "messages:", sum(len(c["messages"]) for c in convs),
          "chat files:", len(chat_file_rows), "email files:", len(mail_files), "->", final)
    if dry:
        return

    url = project_url(args)
    key = os.environ.get("SUPABASE_SERVICE_KEY") or open(flag(args, "--service-key-file", "/tmp/nest/service.txt")).read().strip()
    if not key:
        raise SystemExit("no service key")

    request(url, key, "/rest/v1/nest_profiles?on_conflict=profile", "POST",
            [dict(profile=p[0], name_ar=p[1], name_en=p[2], note_ar=p[3], note_en=p[4],
                  source_ar=p[5], source_en=p[6], sort=p[7]) for p in PROFILES],
            prefer="resolution=merge-duplicates,return=minimal")
    print("profiles:", len(PROFILES))

    push_rows(url, key, "nest_topics", data["topics"], "profile,slug", "topics")

    existing = request(url, key, "/rest/v1/nest_conversations?select=id,title_ar,title_en,topic_slug,message_count&profile=eq."
                       + urllib.parse.quote(PROFILE, safe="")) or []
    by_id = {c["id"]: c for c in existing}

    rows, rewritten = [], []
    for c in convs:
        old = by_id.get(c["id"])
        title_ar, title_en, topic = c["title_ar"], c["title_en"], c["topic"]
        if old:
            title_ar = old.get("title_ar") or title_ar
            title_en = old.get("title_en") or title_en
            topic = old.get("topic_slug") or topic
        rows.append({"profile": PROFILE, "id": c["id"], "topic_slug": topic, "title_ar": title_ar,
                     "title_en": title_en, "channel": c["channel"], "started_at": c["started_at"],
                     "ended_at": c["ended_at"], "message_count": len(c["messages"]), "preview": c["preview"]})
        if not old or old.get("message_count") != len(c["messages"]):
            rewritten.append(c["id"])

    push_rows(url, key, "nest_conversations", rows, "profile,id", "conversations")
    print("messages rewritten for:", len(rewritten))

    for cid in rewritten:
        request(url, key, "/rest/v1/nest_messages?profile=eq." + urllib.parse.quote(PROFILE, safe="")
                + "&conversation_id=eq." + urllib.parse.quote(cid, safe=""), "DELETE")

    batch, total = [], 0
    for c in convs:
        for m in c["messages"]:
            batch.append({"profile": PROFILE, "conversation_id": c["id"], "seq": m["seq"], "role": m["role"],
                          "body": m["body"], "ts": m["ts"], "has_media": m["has_media"]})
            if len(batch) >= CHUNK:
                request(url, key, "/rest/v1/nest_messages?on_conflict=profile,conversation_id,seq", "POST", batch,
                        prefer="resolution=merge-duplicates,return=minimal")
                total += len(batch)
                batch = []
    if batch:
        request(url, key, "/rest/v1/nest_messages?on_conflict=profile,conversation_id,seq", "POST", batch,
                prefer="resolution=merge-duplicates,return=minimal")
        total += len(batch)
    print("messages pushed:", total)

    # Files are rebuilt from scratch every run: the index is small, and a delete
    # plus insert cannot leave a row pointing at a conversation that moved.
    base = "/rest/v1/nest_files?profile=eq." + urllib.parse.quote(PROFILE, safe="")
    request(url, key, base + "&source=eq.chat", "DELETE")
    push_rows(url, key, "nest_files", chat_file_rows, "profile,id", "files from conversations")
    if attachments_path:
        request(url, key, base + "&source=eq.email", "DELETE")
        push_rows(url, key, "nest_files", mail_files, "profile,id", "files from email")
    else:
        print("no --attachments given: existing email attachments kept as they are")

    keep = {c["id"] for c in convs}
    stale = [cid for cid in by_id if cid not in keep and not cid.startswith("t")]
    for cid in stale:
        request(url, key, "/rest/v1/nest_conversations?profile=eq." + urllib.parse.quote(PROFILE, safe="")
                + "&id=eq." + urllib.parse.quote(cid, safe=""), "DELETE")
    if stale:
        print("conversations removed:", len(stale))

    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    request(url, key, "/rest/v1/nest_profiles?profile=eq." + urllib.parse.quote(PROFILE, safe=""),
            "PATCH", {"last_refresh": now})
    request(url, key, "/rest/v1/nest_meta?on_conflict=key", "POST",
            [{"key": "last_refresh", "value": now},
             {"key": "source", "value": "Instinct conversation archive"}],
            prefer="resolution=merge-duplicates,return=minimal")
    print("done")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Step 2 of the Nest refresh: turn /tmp/nest/segments.json into the archive and
push it to Supabase. Runs in the workspace box (it needs network).

    python3 scripts/push_supabase.py                  # push
    python3 scripts/push_supabase.py --dry-run        # only build the dataset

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
  * stamps nest_meta.last_refresh.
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
from archive_taxonomy import CURATED, KEYWORDS, NOT_USER, SPLITS, TOPICS  # noqa: E402
from segments import rows_from_result, segments_payload  # noqa: E402

SEGMENTS = "/tmp/nest/segments.json"
CONFIG_JS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "config.js")
CHUNK = 200
MEDIA_RE = re.compile(r"^\[(image|video|document: [^\]]+|voice note|Sent \d+ attachment(?:\(s\))?)\]\s*")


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
            convs.append({
                "id": cid,
                "topic": topic,
                "title_ar": title_ar,
                "title_en": title_en,
                "channel": seg["channel"],
                "started_at": part[0]["ts"],
                "ended_at": part[-1]["ts"],
                "preview": preview,
                "messages": [{
                    "seq": i,
                    "role": m["role"],
                    "body": m["body"],
                    "ts": m["ts"],
                    "has_media": bool(MEDIA_RE.match(m["body"])),
                } for i, m in enumerate(part)],
            })
    return {
        "topics": [dict(slug=t[0], name_ar=t[1], name_en=t[2], description_ar=t[3],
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


def main():
    global SCHEMA
    args = sys.argv[1:]
    SCHEMA = flag(args, "--schema")
    rows_path = flag(args, "--rows")
    segments_path = flag(args, "--segments", SEGMENTS)
    dry = "--dry-run" in args

    if rows_path:
        payload = segments_payload(rows_from_result(json.load(open(rows_path))))
    else:
        payload = json.load(open(segments_path))

    data = build(payload)
    final = os.path.join(os.path.dirname(os.path.abspath(rows_path or segments_path)), "dataset.json")
    json.dump(data, open(final, "w"), ensure_ascii=False, indent=1)
    convs = data["conversations"]
    print("conversations:", len(convs), "messages:", sum(len(c["messages"]) for c in convs), "->", final)
    if dry:
        return

    url = project_url(args)
    key = os.environ.get("SUPABASE_SERVICE_KEY") or open(flag(args, "--service-key-file", "/tmp/nest/service.txt")).read().strip()
    if not key:
        raise SystemExit("no service key")

    request(url, key, "/rest/v1/nest_topics?on_conflict=slug", "POST", data["topics"],
            prefer="resolution=merge-duplicates,return=minimal")
    print("topics:", len(data["topics"]))

    existing = request(url, key, "/rest/v1/nest_conversations?select=id,title_ar,title_en,topic_slug,message_count") or []
    by_id = {c["id"]: c for c in existing}

    rows, rewritten = [], []
    for c in convs:
        old = by_id.get(c["id"])
        title_ar, title_en, topic = c["title_ar"], c["title_en"], c["topic"]
        if old:
            title_ar = old.get("title_ar") or title_ar
            title_en = old.get("title_en") or title_en
            topic = old.get("topic_slug") or topic
        rows.append({"id": c["id"], "topic_slug": topic, "title_ar": title_ar, "title_en": title_en,
                     "channel": c["channel"], "started_at": c["started_at"], "ended_at": c["ended_at"],
                     "message_count": len(c["messages"]), "preview": c["preview"]})
        if not old or old.get("message_count") != len(c["messages"]):
            rewritten.append(c["id"])

    request(url, key, "/rest/v1/nest_conversations?on_conflict=id", "POST", rows,
            prefer="resolution=merge-duplicates,return=minimal")
    print("conversations upserted:", len(rows), "messages rewritten for:", len(rewritten))

    for cid in rewritten:
        request(url, key, "/rest/v1/nest_messages?conversation_id=eq." + urllib.parse.quote(cid, safe=""), "DELETE")

    batch, total = [], 0
    for c in convs:
        for m in c["messages"]:
            batch.append({"conversation_id": c["id"], "seq": m["seq"], "role": m["role"],
                          "body": m["body"], "ts": m["ts"], "has_media": m["has_media"]})
            if len(batch) >= CHUNK:
                request(url, key, "/rest/v1/nest_messages?on_conflict=conversation_id,seq", "POST", batch,
                        prefer="resolution=merge-duplicates,return=minimal")
                total += len(batch)
                batch = []
    if batch:
        request(url, key, "/rest/v1/nest_messages?on_conflict=conversation_id,seq", "POST", batch,
                prefer="resolution=merge-duplicates,return=minimal")
        total += len(batch)
    print("messages pushed:", total)

    keep = {c["id"] for c in convs}
    stale = [cid for cid in by_id if cid not in keep]
    for cid in stale:
        request(url, key, "/rest/v1/nest_conversations?id=eq." + urllib.parse.quote(cid, safe=""), "DELETE")
    if stale:
        print("conversations removed:", len(stale))

    request(url, key, "/rest/v1/nest_meta?on_conflict=key", "POST",
            [{"key": "last_refresh", "value": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
             {"key": "source", "value": "Instinct conversation archive"}],
            prefer="resolution=merge-duplicates,return=minimal")
    print("done")


if __name__ == "__main__":
    main()

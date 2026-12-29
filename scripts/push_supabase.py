#!/usr/bin/env python3
"""Push a Nest dataset to Supabase. Runs in the workspace box (needs network).

    python3 scripts/push_supabase.py [--dataset /tmp/nest/dataset.json] [--replace-titles]

Credentials are read from files so they never appear on a command line:
    /tmp/nest/url.txt       https://<project-ref>.supabase.co
    /tmp/nest/service.txt   the project's service_role key
(or from SUPABASE_URL / SUPABASE_SERVICE_KEY in the environment).

Behaviour
  * topics are upserted by slug;
  * a conversation that already exists keeps its stored title and topic (so the
    curated Arabic/English titles survive every refresh) unless --replace-titles;
  * messages are rewritten for a conversation whose message count changed, and
    upserted otherwise;
  * conversations that disappeared from the dataset are deleted (messages follow);
  * nest_meta.last_refresh is stamped.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CHUNK = 200


def env_or_file(name, path):
    value = os.environ.get(name)
    if value:
        return value.strip()
    with open(path) as fh:
        return fh.read().strip()


URL = env_or_file("SUPABASE_URL", "/tmp/nest/url.txt").rstrip("/")
KEY = env_or_file("SUPABASE_SERVICE_KEY", "/tmp/nest/service.txt")


def request(path, method="GET", body=None, prefer=None, extra_headers=None):
    headers = {"apikey": KEY, "Authorization": "Bearer " + KEY, "Content-Type": "application/json"}
    if prefer:
        headers["Prefer"] = prefer
    if extra_headers:
        headers.update(extra_headers)
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(URL + path, data=data, headers=headers, method=method)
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


def main():
    args = sys.argv[1:]
    dataset_path = "/tmp/nest/dataset.json"
    if "--dataset" in args:
        dataset_path = args[args.index("--dataset") + 1]
    replace_titles = "--replace-titles" in args

    data = json.load(open(dataset_path))
    topics = data["topics"]
    convs = data["conversations"]

    request("/rest/v1/nest_topics?on_conflict=slug", "POST", topics,
            prefer="resolution=merge-duplicates,return=minimal")
    print("topics:", len(topics))

    existing = request("/rest/v1/nest_conversations?select=id,title_ar,title_en,topic_slug,message_count") or []
    by_id = {c["id"]: c for c in existing}

    rows = []
    rewritten = []
    for c in convs:
        old = by_id.get(c["id"])
        title_ar, title_en, topic = c["title_ar"], c["title_en"], c["topic"]
        if old and not replace_titles:
            title_ar = old.get("title_ar") or title_ar
            title_en = old.get("title_en") or title_en
            topic = old.get("topic_slug") or topic
        rows.append({
            "id": c["id"], "topic_slug": topic, "title_ar": title_ar, "title_en": title_en,
            "channel": c["channel"], "started_at": c["started_at"], "ended_at": c["ended_at"],
            "message_count": len(c["messages"]), "preview": c["preview"],
        })
        if not old or old.get("message_count") != len(c["messages"]):
            rewritten.append(c["id"])

    request("/rest/v1/nest_conversations?on_conflict=id", "POST", rows,
            prefer="resolution=merge-duplicates,return=minimal")
    print("conversations:", len(rows))

    for cid in rewritten:
        quoted = urllib.parse.quote(cid, safe="")
        request("/rest/v1/nest_messages?conversation_id=eq." + quoted, "DELETE")

    total = 0
    batch = []
    for c in convs:
        for m in c["messages"]:
            batch.append({"conversation_id": c["id"], "seq": m["seq"], "role": m["role"],
                          "body": m["body"], "ts": m["ts"], "has_media": bool(m.get("has_media"))})
            if len(batch) >= CHUNK:
                request("/rest/v1/nest_messages?on_conflict=conversation_id,seq", "POST", batch,
                        prefer="resolution=merge-duplicates,return=minimal")
                total += len(batch)
                batch = []
    if batch:
        request("/rest/v1/nest_messages?on_conflict=conversation_id,seq", "POST", batch,
                prefer="resolution=merge-duplicates,return=minimal")
        total += len(batch)
    print("messages:", total)

    keep = {c["id"] for c in convs}
    stale = [cid for cid in by_id if cid not in keep]
    for cid in stale:
        request("/rest/v1/nest_conversations?id=eq." + urllib.parse.quote(cid, safe=""), "DELETE")
    if stale:
        print("removed conversations:", len(stale))

    request("/rest/v1/nest_meta?on_conflict=key", "POST",
            [{"key": "last_refresh", "value": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
             {"key": "source", "value": "Instinct conversation archive"}],
            prefer="resolution=merge-duplicates,return=minimal")
    print("done")


if __name__ == "__main__":
    main()

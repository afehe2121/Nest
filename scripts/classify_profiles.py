#!/usr/bin/env python3
"""Put a second profile's conversations under the same topics the main one uses.

The bridge (`ingest_from_inst.py`) copies another account's archive into Nest and
has no idea what a topic is: every conversation it writes lands under one slug.
This script runs after it and does the classification, from the same taxonomy the
main push uses (`archive_taxonomy.py`), so both profiles are filed by one set of
rules and one curated map each.

    python3 scripts/classify_profiles.py --profile egypt --service-key-file /tmp/nest/service.txt
    python3 scripts/classify_profiles.py --profile egypt --service-key-file ... --dry-run

It writes only `nest.nest_topics` (rows for this profile, labels copied from the
same slug on the main profile) and `nest_conversations.topic_slug` for this
profile. Nothing under `main` is read for change or written at all.
"""
import json
import re
import sys
import urllib.parse
import urllib.request

from archive_taxonomy import CURATED_BY_PROFILE, KEYWORDS, PROFILE_TOPICS

SCHEMA = "nest"
MAIN = "main"

# Arabic spelling varies inside one conversation (ة/ه, أ/ا, ى/ي). The keyword
# list was written in one of those spellings, so both sides are folded before
# matching; without this the same word simply does not meet itself.
_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670\u0640]")


def fold(text):
    text = _DIACRITICS.sub("", text or "")
    text = re.sub(r"[أإآٱ]", "ا", text)
    text = re.sub(r"[ىي]", "ي", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"[ؤئ]", "ء", text)
    return re.sub(r"\s+", " ", text).lower()


FOLDED_KEYWORDS = {slug: [fold(w) for w in words] for slug, words in KEYWORDS.items()}


def guess_topic(text):
    """The same scoring the main push uses, over folded text."""
    low = fold(text)
    best, score = "general", 0
    for slug, words in FOLDED_KEYWORDS.items():
        n = sum(low.count(w) for w in words)
        if n > score:
            best, score = slug, n
    return best, score


def request(url, key, path, method="GET", body=None, prefer=None):
    headers = {"apikey": key, "Authorization": "Bearer " + key,
               "Content-Type": "application/json",
               "Accept-Profile": SCHEMA, "Content-Profile": SCHEMA}
    if prefer:
        headers["Prefer"] = prefer
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=120) as res:
        raw = res.read()
        return json.loads(raw) if raw else None


def get_all(url, key, path):
    rows, start, page = [], 0, 1000
    while True:
        headers = {"apikey": key, "Authorization": "Bearer " + key, "Accept-Profile": SCHEMA,
                   "Range": "%d-%d" % (start, start + page - 1), "Range-Unit": "items"}
        req = urllib.request.Request(url + path, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=120) as res:
            chunk = json.loads(res.read() or b"[]")
        rows.extend(chunk)
        if len(chunk) < page:
            return rows
        start += page


def arg(name, default=None):
    args = sys.argv[1:]
    return args[args.index(name) + 1] if name in args else default


def main():
    url = arg("--url", "https://yowhwfblqurfdzvhpjvg.supabase.co")
    key = open(arg("--service-key-file")).read().strip()
    profile = arg("--profile")
    dry = "--dry-run" in sys.argv[1:]
    if not profile or profile == MAIN:
        raise SystemExit("--profile is required and must not be %r" % MAIN)

    curated = CURATED_BY_PROFILE.get(profile, {})
    convs = get_all(url, key, "/rest/v1/nest_conversations?select=id,topic_slug,title_ar,channel"
                             "&profile=eq." + urllib.parse.quote(profile, safe="") + "&order=started_at")
    if not convs:
        print("nothing to classify")
        return
    msgs = get_all(url, key, "/rest/v1/nest_messages?select=conversation_id,seq,body"
                            "&profile=eq." + urllib.parse.quote(profile, safe="") + "&order=conversation_id,seq")
    first = {}
    for m in msgs:
        first.setdefault(m["conversation_id"], []).append(m)

    decided, unsure = {}, []
    for c in convs:
        cid = c["id"]
        if cid in curated:
            decided[cid] = curated[cid]
            continue
        head = sorted(first.get(cid, []), key=lambda m: m["seq"])[:12]
        slug, score = guess_topic(" ".join(m["body"] or "" for m in head))
        decided[cid] = slug
        if score == 0:
            unsure.append((cid, c.get("title_ar") or ""))

    counts = {}
    for slug in decided.values():
        counts[slug] = counts.get(slug, 0) + 1
    print("profile %s: %d conversations" % (profile, len(convs)))
    for slug, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print("  %-16s %d" % (slug, n))
    if unsure:
        print("no keyword hit and no curated entry (%d):" % len(unsure))
        for cid, title in unsure:
            print("  %-16s %s" % (cid, title[:60]))

    changes = [c["id"] for c in convs if c["topic_slug"] != decided[c["id"]]]
    print("conversations to move: %d" % len(changes))
    if dry:
        return

    # Topic rows: one per slug this profile now uses, labelled from the main
    # profile's row for the same slug so the taxonomy stays single-sourced.
    have = {t["slug"] for t in get_all(
        url, key, "/rest/v1/nest_topics?select=slug&profile=eq." + urllib.parse.quote(profile, safe=""))}
    tpl = {t["slug"]: t for t in get_all(
        url, key, "/rest/v1/nest_topics?select=slug,name_ar,name_en,description_ar,description_en,sort"
                  "&profile=eq." + urllib.parse.quote(MAIN, safe=""))}
    own = {t[0]: t for t in PROFILE_TOPICS.get(profile, [])}
    missing = sorted(set(decided.values()) - have)
    for slug in missing:
        src = tpl.get(slug)
        if src:
            row = dict(src, profile=profile)          # same topic, this profile's row
        elif slug in own:                             # topic only this profile has
            t = own[slug]
            row = dict(profile=profile, slug=t[0], name_ar=t[1], name_en=t[2],
                       description_ar=t[3], description_en=t[4], sort=t[5])
        else:
            raise SystemExit("no labels for slug %r: not a main topic and not in PROFILE_TOPICS[%r]"
                             % (slug, profile))
        request(url, key, "/rest/v1/nest_topics?on_conflict=profile,slug", "POST", [row],
                prefer="resolution=merge-duplicates,return=minimal")
    print("topic rows created: %s" % (", ".join(missing) or "none"))

    for cid in changes:
        request(url, key, "/rest/v1/nest_conversations?profile=eq." + urllib.parse.quote(profile, safe="")
                + "&id=eq." + urllib.parse.quote(cid, safe=""), "PATCH",
                {"topic_slug": decided[cid]})
    print("conversations moved: %d" % len(changes))


if __name__ == "__main__":
    main()

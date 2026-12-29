#!/usr/bin/env python3
"""Turn raw observation rows into conversation sessions.

Shared by export_dataset.py (which fetches the rows with the `tools` CLI) and
push_supabase.py (which can take the rows as a file, so the refresh only needs
one query in the tools box and everything else in the workspace box).

A row is {ts, service, author, body} straight out of `tools observations sql`.
Only real conversational turns are kept: phone_messages rows on the phone
channels and the Instinct app chat, both sides.
"""
import datetime

GAP_MINUTES = 180
SERVICES = "('WhatsApp','iMessage','RCS','SMS','agent_chat','mobile_chat')"
ROWS_SQL = ("SELECT ts, service, author, body FROM phone_messages "
            "WHERE kind='message' AND service IN " + SERVICES + " ORDER BY ts")

# Text that arrived on his channel but is not him speaking (agent to agent).
NOT_USER = ["Set up your Pachat wake-up in Cue"]


def parse_ts(value):
    """'Wednesday, November 25, 2026, 8:28:55 AM +03' -> aware datetime."""
    core, offset = value.strip().rsplit(" ", 1)
    sign = -1 if offset[0] == "-" else 1
    hours = int(offset[1:3])
    minutes = int(offset[3:5]) if len(offset) > 3 else 0
    tz = datetime.timezone(sign * datetime.timedelta(hours=hours, minutes=minutes))
    return datetime.datetime.strptime(core, "%A, %B %d, %Y, %I:%M:%S %p").replace(tzinfo=tz)


def rows_from_result(data):
    """The `tools observations sql --json` object -> row dicts, junk dropped."""
    cols = data["columns"]
    rows = []
    for r in data["rows"]:
        m = dict(zip(cols, r))
        body = (m["body"] or "").strip()
        if not body or any(body.startswith(x) for x in NOT_USER):
            continue
        rows.append({"ts": parse_ts(m["ts"]), "service": m["service"], "author": m["author"], "body": body})
    rows.sort(key=lambda x: x["ts"])
    return rows


def dedup(rows):
    seen, out = set(), []
    for m in rows:
        key = (m["ts"], m["body"])
        if key in seen:
            continue
        seen.add(key)
        out.append(m)
    return out


def segment(rows):
    segs, cur = [], None
    for m in rows:
        joins = cur and m["service"] == cur["service"] and (m["ts"] - cur["last"]).total_seconds() <= GAP_MINUTES * 60
        if joins:
            cur["msgs"].append(m)
            cur["last"] = m["ts"]
        else:
            cur = {"service": m["service"], "msgs": [m], "last": m["ts"]}
            segs.append(cur)
    out = []
    for s in segs:
        only_agent = not any(x["author"] == "user" for x in s["msgs"])
        if only_agent and out and out[-1]["service"] == s["service"] and out[-1]["msgs"][-1]["ts"].date() == s["msgs"][0]["ts"].date():
            out[-1]["msgs"] += s["msgs"]
            out[-1]["last"] = s["last"]
            continue
        out.append(s)
    return out


def segments_payload(rows):
    segs = segment(dedup(rows))
    return {"segments": [{
        "channel": s["service"],
        "messages": [{"ts": m["ts"].isoformat(),
                      "role": "user" if m["author"] == "user" else "assistant",
                      "body": m["body"]} for m in s["msgs"]],
    } for s in segs]}

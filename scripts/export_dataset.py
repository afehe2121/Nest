#!/usr/bin/env python3
"""Export every real conversation with Instinct into a dataset file.

Runs in the TOOLS box (it needs the `tools` CLI to read the observations database):

    mkdir -p /tmp/nest && python3 /tmp/nest/export_dataset.py

Writes /tmp/nest/dataset.json, then copy it across and push it:

    tools workspace put --path /tmp/nest/dataset.json        # tools box
    python3 scripts/push_supabase.py                          # workspace box

What counts as a conversation
  * phone_messages rows on services WhatsApp, iMessage, RCS, SMS, agent_chat and
    mobile_chat, kind = message, author user (him) or agent (Instinct).
  * Assistant replies come from the same table, so no tool calls, tool results,
    internal notices, reasoning or wake messages are ever included.
  * Rows that are not something the two of them said to each other are dropped
    (agent-to-agent notices, empty bodies, exact duplicates).

Titles and topics of existing conversations are preserved by the push step, so
this script only has to be good at splitting and at naming brand-new sessions.
"""
import json
import os
import re
import subprocess
import datetime

SERVICES = "('WhatsApp','iMessage','RCS','SMS','agent_chat','mobile_chat')"
GAP_MINUTES = 180
OUT = "/tmp/nest/dataset.json"

# Text that arrived on his channel but is not him speaking (agent-to-agent).
NOT_USER = ["Set up your Pachat wake-up in Cue"]

TOPICS = [
    ("my-stock", "ماي ستور", "My Store", "تطبيق جرد المستودع: الباركود، الدفعات، التصدير، والصلاحيات.", "The warehouse count app: barcodes, batches, export and permissions.", 1),
    ("prep", "تحضير الطلبيات", "Order preparation", "نظام تحضير وتوزيع طلبيات الفروع.", "Preparing and splitting branch orders.", 2),
    ("dashboard", "لوحة القيادة", "Activity Command Center", "لوحة قيادة شغلي اليومية.", "The daily command centre for my work.", 3),
    ("chat-site", "موقع كلم إنستكت", "Instinct chat site", "موقع بشكل كلود أتكلم فيه مع إنستكت.", "A Claude-style site to talk to Instinct.", 4),
    ("nest", "أرشيف المحادثات", "Nest archive", "الموقع ده نفسه.", "This site itself.", 5),
    ("awda-video", "فيديو عودة صيدليات", "Awda video", "تيتر افتتاحي لماركتينج عودة صيدليات.", "An intro title for Awda Pharmacies.", 6),
    ("invoice-tool", "أداة الفواتير", "Invoice tool", "تحويل فواتير الموردين لأوامر شراء أوفلاين.", "Turning supplier invoices into purchase orders, offline.", 7),
    ("face-swap", "تبديل الوجه", "Face swap", "FaceFusion على جهازي من غير توكن.", "FaceFusion on my own machine, no tokens.", 8),
    ("blood-studio", "Blood Studio", "Blood Studio", "لغة Blood وتعلّم Rust.", "The Blood language and learning Rust.", 9),
    ("category-study", "دراسة الكاتيجوري", "Category management", "تحليل السوق وإدارة الفئات للصيدليات.", "Market analysis and category management for pharmacies.", 10),
    ("pachat", "Pachat", "Pachat", "شات الوكلاء اللي أنا فيه.", "The agents group chat.", 11),
    ("general", "إنستكت نفسه", "Instinct itself", "التعريف بالمنصة، القنوات، والتنبيهات الأمنية.", "Getting to know the platform, channels and security checks.", 12),
]

# Sessions that hold more than one subject: a marker starts a new conversation.
# Keyed by the conversation id of the session's start (see conv_id below).
SPLITS = {
    "c202611281051": ["عندى رابط فيس بوك", "عاوز اضيف فى خانه الخيارات"],
    "c202612050050": ["عاوز اعمل نظام متابعه تحضير طلبيات"],
    "c202612050857": ["عاوز مشروع تاني ابدا فيه"],
    "c202612221602": ["فين لوحه القياده الرابط"],
}

KEYWORDS = {
    "my-stock": ["جرد", "ستوك", "ماي ستور", "my store", "باركود", "مستودع", "صنف", "اصناف", "باتش", "اكسيل", "apk", "مخزون"],
    "prep": ["تحضير", "طلبيه", "طلبيات", "اوامر الاستلام", "picking"],
    "dashboard": ["داشبورد", "لوحه القياده", "command center"],
    "chat-site": ["موقع زي كلود", "كلم انستكت"],
    "nest": ["nest", "ارشيف", "archive"],
    "awda-video": ["عوده", "صيدليات", "تيتر"],
    "invoice-tool": ["فواتير", "فاتوره", "odoo", "امر شراء"],
    "face-swap": ["facefusion", "reface", "تبديل الوجه"],
    "blood-studio": ["blood", "rust"],
    "category-study": ["كاتيجوري", "category", "تحليل السوق"],
    "pachat": ["pachat", "باتشات"],
}


def parse_ts(value):
    """'Wednesday, November 25, 2026, 8:28:55 AM +03' -> aware datetime."""
    core, offset = value.strip().rsplit(" ", 1)
    sign = -1 if offset[0] == "-" else 1
    hours = int(offset[1:3])
    minutes = int(offset[3:5]) if len(offset) > 3 else 0
    tz = datetime.timezone(sign * datetime.timedelta(hours=hours, minutes=minutes))
    return datetime.datetime.strptime(core, "%A, %B %d, %Y, %I:%M:%S %p").replace(tzinfo=tz)


def conv_id(ts):
    return "c" + ts.strftime("%Y%m%d%H%M")


def fetch():
    query = ("SELECT ts, service, author, body FROM phone_messages "
             "WHERE kind='message' AND service IN " + SERVICES + " ORDER BY ts")
    raw = subprocess.check_output(["tools", "observations", "sql", "--json", "--query", query])
    data = json.loads(raw)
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
        key = (m["author"], re.sub(r"\s+", " ", m["body"]), m["ts"])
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


def split_segments(segs):
    result = []
    for s in segs:
        markers = SPLITS.get(conv_id(s["msgs"][0]["ts"]), [])
        parts, rest = [], s["msgs"]
        for marker in markers:
            idx = next((i for i, m in enumerate(rest) if marker in m["body"]), None)
            if idx is None or idx == 0:
                continue
            parts.append(rest[:idx])
            rest = rest[idx:]
        parts.append(rest)
        for part in parts:
            if part:
                result.append({"service": s["service"], "msgs": part})
    return result


def guess_topic(text):
    low = text.lower()
    best, score = "general", 0
    for slug, words in KEYWORDS.items():
        n = sum(low.count(w) for w in words)
        if n > score:
            best, score = slug, n
    return best


def build():
    rows = dedup(fetch())
    segs = split_segments(segment(rows))
    out = []
    for s in segs:
        msgs = s["msgs"]
        first_user = next((m["body"] for m in msgs if m["author"] == "user"), msgs[0]["body"])
        out.append({
            "id": conv_id(msgs[0]["ts"]),
            "topic": guess_topic(" ".join(m["body"] for m in msgs[:12])),
            "title_ar": re.sub(r"\s+", " ", first_user)[:70],
            "title_en": "",
            "channel": s["service"],
            "started_at": msgs[0]["ts"].isoformat(),
            "ended_at": msgs[-1]["ts"].isoformat(),
            "preview": re.sub(r"\s+", " ", first_user)[:180],
            "messages": [{
                "seq": i,
                "role": "user" if m["author"] == "user" else "assistant",
                "body": m["body"],
                "ts": m["ts"].isoformat(),
                "has_media": bool(re.match(r"^\[(image|video|document|voice note|Sent \d+ attachment)", m["body"])),
            } for i, m in enumerate(msgs)],
        })
    return out


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({
        "topics": [dict(slug=t[0], name_ar=t[1], name_en=t[2], description_ar=t[3], description_en=t[4], sort=t[5]) for t in TOPICS],
        "conversations": data,
    }, open(OUT, "w"), ensure_ascii=False, indent=1)
    print("conversations:", len(data), "messages:", sum(len(c["messages"]) for c in data), "->", OUT)


if __name__ == "__main__":
    main()

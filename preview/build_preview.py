"""Build the local preview dataset from a pushed dataset.json + attachments rows.

Preview only: the output lands in preview/data/, which is gitignored.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from push_supabase import build, email_files, dicts_from_result, telegram_conversations  # noqa: E402
from segments import rows_from_result, segments_payload  # noqa: E402

rows_path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/nest-refresh/rows.json"
att_path = sys.argv[2] if len(sys.argv) > 2 else "/tmp/nest-refresh/attachments.json"
tg_path = sys.argv[3] if len(sys.argv) > 3 else None
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(out, exist_ok=True)

data = build(segments_payload(rows_from_result(json.load(open(rows_path)))))
mail = email_files(dicts_from_result(json.load(open(att_path))))
if tg_path:
    data["conversations"].extend(
        telegram_conversations(dicts_from_result(json.load(open(tg_path)))))

msgs = []
for c in data["conversations"]:
    for m in c["messages"]:
        msgs.append({"conversation_id": c["id"], "seq": m["seq"], "role": m["role"],
                     "body": m["body"], "ts": m["ts"], "has_media": m["has_media"]})

convs = []
for c in data["conversations"]:
    convs.append({"id": c["id"], "topic_slug": c["topic"], "title_ar": c["title_ar"],
                  "title_en": c["title_en"], "channel": c["channel"],
                  "started_at": c["started_at"], "ended_at": c["ended_at"],
                  "message_count": len(c["messages"]), "preview": c["preview"]})

files = [f for c in data["conversations"] for f in c["files"]] + mail

for name, payload in (("topics.json", data["topics"]), ("convs.json", convs),
                      ("messages.json", msgs), ("files.json", files)):
    json.dump(payload, open(os.path.join(out, name), "w"), ensure_ascii=False)
    print(name, len(payload))

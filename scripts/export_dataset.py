#!/usr/bin/env python3
"""Step 1 of the Nest refresh: pull the conversations out of the observations
database into /tmp/nest/segments.json.

Runs in the TOOLS box (it needs the `tools` CLI). Fully non-interactive:

    mkdir -p /tmp/nest && python3 /tmp/nest/export_dataset.py && tools workspace put --path /tmp/nest/segments.json

Only real conversational turns are exported: phone_messages rows on the phone
channels and the Instinct app chat, both sides. Assistant replies are read from
the same table, so tool calls, tool results, internal notices, reasoning, wake
messages and budget notices can never reach the archive.

This script only fetches, dedups and groups messages into sessions. Titles,
topics and the few sessions that need splitting are applied by
scripts/push_supabase.py, which keeps them in the repo.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from segments import ROWS_SQL, rows_from_result, segments_payload  # noqa: E402

OUT = "/tmp/nest/segments.json"


def main():
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else OUT
    raw = subprocess.check_output(["tools", "observations", "sql", "--json", "--query", ROWS_SQL])
    payload = segments_payload(rows_from_result(json.loads(raw)))
    segs = payload["segments"]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(payload, open(out, "w"), ensure_ascii=False)
    print("sessions:", len(segs), "messages:", sum(len(s["messages"]) for s in segs), "->", out)


if __name__ == "__main__":
    main()

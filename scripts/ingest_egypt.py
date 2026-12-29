#!/usr/bin/env python3
"""Refresh the second profile: run the bridge, then classify what it wrote.

The bridge that copies the other account's archive is that account's own script
and can be replaced with a new copy at any time. This wrapper is what the
refresh calls, so a replaced bridge still runs and the classification that
follows it cannot be silently undone:

    python3 scripts/ingest_egypt.py --service-key-file /tmp/nest/service.txt

Everything in the arguments is passed straight through to the bridge.
"""
import subprocess
import sys

HERE = __file__.rsplit("/", 1)[0]


def run(script, args):
    print("-> %s %s" % (script, " ".join(args)))
    return subprocess.call([sys.executable, "%s/%s" % (HERE, script)] + args)


def main():
    args = sys.argv[1:]
    if run("ingest_from_inst.py", args) != 0:
        raise SystemExit("bridge failed; classification skipped")
    if run("classify_profiles.py", ["--profile", "egypt"] + args) != 0:
        raise SystemExit("classification failed")


if __name__ == "__main__":
    main()

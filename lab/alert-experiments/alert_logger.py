#!/usr/bin/env python3
"""Poll the lab Prometheus and log alert state changes with UTC timestamps.
Read-only: only issues GET requests to the lab Prometheus API."""
import datetime
import json
import sys
import time
import urllib.request

PROM = "http://127.0.0.1:19090"
POLL_SECONDS = 5


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def snapshot():
    url = PROM + "/api/v1/rules"
    with urllib.request.urlopen(url, timeout=5) as resp:
        groups = json.load(resp)["data"]["groups"]
    state = {}
    for g in groups:
        for r in g["rules"]:
            if r.get("type") != "alerting":
                continue
            value = None
            if r.get("alerts"):
                value = r["alerts"][0].get("value")
            state[r["name"]] = (r["state"], value)
    return state


def main(outfile):
    last = {}
    reachable = True
    with open(outfile, "a", encoding="utf-8") as out:
        def emit(line):
            line = "%s  %s" % (now(), line)
            print(line, flush=True)
            out.write(line + "\n")
            out.flush()

        emit("LOGGER STARTED (poll every %ds)" % POLL_SECONDS)
        while True:
            try:
                snap = snapshot()
                if not reachable:
                    emit("PROMETHEUS REACHABLE AGAIN")
                    reachable = True
                for name, (st, val) in sorted(snap.items()):
                    if last.get(name) != (st, val):
                        emit("%-24s state=%-9s value=%s" % (name, st, val))
                last = snap
            except Exception as exc:
                if reachable:
                    emit("PROMETHEUS UNREACHABLE: %s" % exc)
                    reachable = False
            time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: alert_logger.py <outfile>")
    try:
        main(sys.argv[1])
    except KeyboardInterrupt:
        pass

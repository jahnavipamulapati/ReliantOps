#!/usr/bin/env python3
"""Send phased traffic to the lab API (run INSIDE the lab api container).
Phases: healthy control -> fault -> healthy recovery.
Usage: traffic.py <fault: 5xx|slow> <control_s> <fault_s> <recovery_max_s>"""
import datetime
import json
import sys
import time
import urllib.error
import urllib.request

API = "http://127.0.0.1:8000"
PROM = "http://prometheus:9090"
RATE = 2  # requests per second
ALERT = {"5xx": "ReliantOpsHigh5xxRate", "slow": "ReliantOpsHighLatency"}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def hit(path):
    try:
        urllib.request.urlopen(API + path, timeout=10).read()
    except urllib.error.HTTPError:
        pass
    except Exception as exc:
        print("%s  request error: %s" % (now(), exc), flush=True)


def alert_state(name):
    try:
        with urllib.request.urlopen(PROM + "/api/v1/rules", timeout=5) as r:
            for g in json.load(r)["data"]["groups"]:
                for rule in g["rules"]:
                    if rule["name"] == name:
                        return rule["state"]
    except Exception:
        return None


def phase(label, seconds, path_fn, stop_fn=None):
    print("%s  PHASE START: %s (%ds)" % (now(), label, seconds), flush=True)
    end = time.time() + seconds
    n = 0
    while time.time() < end:
        t0 = time.time()
        hit(path_fn(n))
        n += 1
        if stop_fn and n % 10 == 0 and stop_fn():
            print("%s  stop condition met" % now(), flush=True)
            break
        time.sleep(max(0, 1.0 / RATE - (time.time() - t0)))
    print("%s  PHASE END: %s (%d requests)" % (now(), label, n), flush=True)


def main():
    fault, control_s, fault_s, recov_s = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    fault_path = {"5xx": "/lab/5xx", "slow": "/lab/slow"}[fault]
    alert = ALERT[fault]
    phase("CONTROL healthy", control_s, lambda n: "/health")
    # fault phase: 5xx = all faults; slow = every request is slow (they overlap in time)
    phase("FAULT " + fault, fault_s, lambda n: fault_path)
    phase("RECOVERY healthy", recov_s, lambda n: "/health",
          stop_fn=lambda: alert_state(alert) == "inactive")
    print("%s  TRAFFIC SCRIPT DONE" % now(), flush=True)


if __name__ == "__main__":
    main()

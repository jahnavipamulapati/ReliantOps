#!/usr/bin/env python3
"""Collect the facts about an alert into one short text report.

Read-only: it sends GET requests to Prometheus and the API, and runs
"docker logs" and "docker inspect". It never restarts or changes anything.
The suggestions come from fixed rules written below, not from AI.

Examples:
  scripts/incident_summary.py                      (the last 30 minutes)
  scripts/incident_summary.py --start 2026-12-23T07:05:00Z --end 2026-12-23T07:25:00Z
"""
import argparse
import collections
import datetime as dt
import json
import math
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

STEP = 15  # seconds; same as the Prometheus evaluation interval
MAX_WINDOW = 24 * 3600
JOB = 'job="reliantops-api",handler!="/metrics"'
RATE = f"sum(rate(http_requests_total{{{JOB}}}[5m]))"
ERRORS = f'(sum(rate(http_requests_total{{{JOB},status="5xx"}}[5m])) or vector(0)) / {RATE}'
SLOW = (
    f'1 - sum(rate(http_request_duration_seconds_bucket{{{JOB},le="1.0"}}[5m]))'
    f" / sum(rate(http_request_duration_seconds_count{{{JOB}}}[5m]))"
)
ACCESS = re.compile(r'"[A-Z]+ (\S+) HTTP/[\d.]+" (\d{3})')
APP_ERROR = re.compile(r"\| (?:ERROR|CRITICAL) \| [^|]+ \| (.*)")
NA = "not available"
RUNBOOKS = {
    "ReliantOpsAPIDown": "docs/runbooks/api-down.md",
    "ReliantOpsHigh5xxRate": "docs/runbooks/high-5xx-rate.md",
    "ReliantOpsHighLatency": "docs/runbooks/high-latency.md",
}


def parse_time(text):
    value = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise argparse.ArgumentTypeError("add a time zone, for example Z for UTC")
    return value.timestamp()


def iso(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def clock(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%H:%M:%S")


def mask(text):
    """Hide passwords inside URLs, in case a log line contains one."""
    return re.sub(r"(://[^:/\s]+:)[^@\s]+@", r"\1****@", text)


# ---------- collecting ----------

def get(url):
    with urllib.request.urlopen(url, timeout=10) as resp:
        return resp.read().decode("utf-8")


def prom(base, path, **params):
    """Return Prometheus result rows, or None if Prometheus cannot answer."""
    try:
        body = json.loads(get(f"{base}/api/v1/{path}?{urllib.parse.urlencode(params)}"))
        return body["data"]["result"]
    except (OSError, ValueError, KeyError):
        return None


def collect_logs(container, start, end):
    """Return log lines with Docker's timestamps, or None if unavailable."""
    cmd = ["docker", "logs", "-t", "--since", iso(start), "--until", iso(end), container]
    try:
        done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=60, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.decode("utf-8", "replace").splitlines()


def collect_health(api, container):
    result = {}
    for path in ("/health", "/health/database"):
        try:
            get(api + path)
            result[path] = "HTTP 200"
        except urllib.error.HTTPError as exc:
            result[path] = f"HTTP {exc.code}"
        except OSError:
            result[path] = "no answer"
    try:
        state = json.loads(subprocess.run(
            ["docker", "inspect", "-f", "{{json .State}}", container],
            capture_output=True, timeout=20, check=True).stdout)
        result["container"] = f"{state['Status']}, started {state['StartedAt'][:19]}Z"
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        result["container"] = NA
    return result


# ---------- turning data into facts ----------

def episodes(rows):
    """Split each ALERTS series into unbroken periods: (name, state, first, last)."""
    found = []
    for row in rows:
        name, state = row["metric"]["alertname"], row["metric"]["alertstate"]
        times = [float(t) for t, _ in row["values"]]
        first = last = times[0]
        for t in times[1:]:
            if t - last > 2 * STEP:
                found.append((name, state, first, last))
                first = t
            last = t
        found.append((name, state, first, last))
    return sorted(found, key=lambda e: (e[2], e[0]))


def series_stats(rows):
    """Return start, highest and end values, ignoring NaN (no traffic)."""
    if not rows:
        return None
    points = [(float(t), float(v)) for t, v in rows[0]["values"]]
    points = [p for p in points if math.isfinite(p[1])]
    if not points:
        return None
    peak = max(points, key=lambda p: p[1])
    return {"start": points[0][1], "max": peak[1], "max_at": peak[0], "end": points[-1][1]}


def top_handlers(rows):
    """Return [(endpoint, count)] with the highest first, dropping zeros."""
    pairs = [(r["metric"].get("handler", "?"), float(r["value"][1])) for r in rows or []]
    pairs = [p for p in pairs if math.isfinite(p[1]) and p[1] >= 0.5]
    return sorted(pairs, key=lambda p: -p[1])[:3]


def log_facts(lines):
    """Count 5xx responses and application errors. Query strings are dropped."""
    facts = {"requests": 0, "errors": 0, "first": None, "last": None, "tracebacks": 0,
             "paths": collections.Counter(), "messages": collections.Counter()}
    for line in lines:
        access = ACCESS.search(line)
        if access:
            path, status = access.group(1).split("?")[0], access.group(2)
            if path == "/metrics":
                continue
            facts["requests"] += 1
            if status.startswith("5"):
                stamp = line.split(" ", 1)[0][:19] + "Z"
                facts["errors"] += 1
                facts["first"] = facts["first"] or stamp
                facts["last"] = stamp
                facts["paths"][f"{path} ({status})"] += 1
            continue
        message = APP_ERROR.search(line)
        if message:
            facts["messages"][mask(message.group(1))[:120]] += 1
        if "Traceback (most recent call last)" in line:
            facts["tracebacks"] += 1
    return facts


def suggest(data):
    """Fixed rules. Each suggestion states the fact it is based on."""
    if data["episodes"] is None:
        return ["Prometheus did not answer, so start there: is it running and reachable?"]
    names = {e[0] for e in data["episodes"]}
    logs, health, out = data["logs"], data["health"] or {}, []
    # Only meaningful if the API itself answers; a stopped API says nothing about PostgreSQL.
    db_now = (health.get("/health") == "HTTP 200"
              and health.get("/health/database", "HTTP 200") != "HTTP 200")
    db_log = bool(logs) and any("database" in m for m in logs["messages"])
    if "ReliantOpsAPIDown" in names:
        out.append("Prometheus could not reach the API. Check that the container is running, "
                   f"then its last log lines (container now: {health.get('container', 'not checked')}).")
    if "ReliantOpsHigh5xxRate" in names:
        if logs and logs["paths"]:
            path, count = logs["paths"].most_common(1)[0]
            out.append(f"Most 5xx responses came from {path}: {count} of {logs['errors']}. "
                       "Check the code behind that path and any recent change to it.")
        elif data["top_errors"]:
            out.append(f"Prometheus shows the most 5xx on {data['top_errors'][0][0]}. Check that path first.")
    if "ReliantOpsHighLatency" in names:
        if data["top_slow"]:
            out.append(f"Most slow requests were on {data['top_slow'][0][0]}. "
                       "Check what that path waits for: database, another service or CPU.")
        errors = data["errors"]
        if errors and errors["max"] < 0.05:
            out.append(f"5xx share stayed at or below {errors['max']:.1%}, so requests were slow "
                       "but mostly not failing.")
    if db_log:
        out.append("The API logged database errors in this window. Check that PostgreSQL was running.")
    if db_now:
        out.append(f"The database check fails now ({health['/health/database']}). Check PostgreSQL first.")
    if not names and not out:
        out.append("No alert was pending or firing in this window. Check the times you asked for.")
    return out or ["No rule matched. Read the facts above and the full logs."]


# ---------- report ----------

def line_for(label, stats, style):
    if not stats:
        return f"  {label:<24} {NA} (no data or no traffic)"
    show = (lambda v: f"{v:.2f}/s") if style == "rate" else (lambda v: f"{max(v, 0):.1%}")
    return (f"  {label:<24} start {show(stats['start'])}, highest {show(stats['max'])} "
            f"at {clock(stats['max_at'])}, end {show(stats['end'])}")


def render(data):
    start, end, out = data["start"], data["end"], []
    out += ["INCIDENT SUMMARY", f"Window: {iso(start)} to {iso(end)} (all times UTC)", "", "1. ALERTS"]
    if data["episodes"] is None:
        out.append(f"  {NA}: Prometheus did not answer")
    elif not data["episodes"]:
        out.append("  none pending or firing")
    for name, state, first, last in data["episodes"] or []:
        early = " (or earlier)" if first - start < STEP else ""
        still = " (still active at the end of the window)" if end - last < STEP else ""
        out.append(f"  {name}: {state} from {clock(first)}{early}, last seen {clock(last)}{still}")
    out += ["", "2. NUMBERS (5-minute averages from Prometheus, without /metrics)",
            line_for("request rate", data["rate"], "rate"),
            line_for("5xx share", data["errors"], "share"),
            line_for("slower than 1 s", data["slow"], "share")]
    for label, rows in (("most 5xx", data["top_errors"]), ("most slow requests", data["top_slow"])):
        if rows:
            out.append(f"  {label}: " + ", ".join(f"{h} (about {c:.0f})" for h, c in rows))
    out += ["", "3. API LOGS"]
    logs = data["logs"]
    if logs is None:
        out.append(f"  {NA}: could not read the container logs")
    else:
        out.append(f"  requests: {logs['requests']}, 5xx responses: {logs['errors']}")
        if logs["errors"]:
            out.append(f"  first 5xx {logs['first']}, last 5xx {logs['last']}")
            out += [f"  {count} x {path}" for path, count in logs["paths"].most_common(3)]
        out += [f"  {count} x error: {msg}" for msg, count in logs["messages"].most_common(3)]
        if logs["tracebacks"]:
            out.append(f"  {logs['tracebacks']} Python traceback(s)")
    out += ["", f"4. HEALTH WHEN THIS REPORT WAS MADE ({iso(data['made'])})"]
    if data["health"] is None:
        out.append("  not checked")
    else:
        out += [f"  {key}: {value}" for key, value in data["health"].items()]
    out += ["", "5. CHECK NEXT (fixed rules, not a confirmed cause)"]
    out += [f"  - {text}" for text in suggest(data)]
    seen = {e[0] for e in data["episodes"] or []}
    out += [f"  Runbook: {path}" for name, path in RUNBOOKS.items() if name in seen]
    out += ["", "6. LIMITS",
            f"  - Alert times are accurate to about {STEP} s; 'last seen' is the last sample, not the exact end.",
            "  - Counts marked 'about' are Prometheus estimates; log counts are exact for the lines still kept.",
            "  - Logs do not record how long a request took.",
            "  - Section 4 describes now, which may differ from the time of the incident."]
    return mask("\n".join(out)) + "\n"


def collect(args):
    start, end = args.start, args.end
    window = {"start": start, "end": end, "step": STEP}
    span = f"[{int(end - start)}s]"
    alerts = prom(args.prom, "query_range", query="ALERTS", **window)
    err_rows = prom(args.prom, "query", time=end, query=(
        f'sum by (handler) (increase(http_requests_total{{{JOB},status="5xx"}}{span}))'))
    slow_rows = prom(args.prom, "query", time=end, query=(
        f"sum by (handler) (increase(http_request_duration_seconds_count{{{JOB}}}{span}))"
        f' - sum by (handler) (increase(http_request_duration_seconds_bucket{{{JOB},le="1.0"}}{span}))'))
    lines = collect_logs(args.container, start, end)
    return {
        "start": start, "end": end, "made": dt.datetime.now(dt.timezone.utc).timestamp(),
        "episodes": None if alerts is None else episodes(alerts),
        "rate": series_stats(prom(args.prom, "query_range", query=RATE, **window)),
        "errors": series_stats(prom(args.prom, "query_range", query=ERRORS, **window)),
        "slow": series_stats(prom(args.prom, "query_range", query=SLOW, **window)),
        "top_errors": top_handlers(err_rows), "top_slow": top_handlers(slow_rows),
        "logs": None if lines is None else log_facts(lines),
        "health": None if args.skip_health else collect_health(args.api, args.container),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarise an incident (read-only).")
    parser.add_argument("--prom", default="http://127.0.0.1:9090", help="Prometheus address")
    parser.add_argument("--api", default="http://127.0.0.1:8000", help="API address")
    parser.add_argument("--container", default="reliantops-api-1", help="API container name")
    parser.add_argument("--start", type=parse_time, help="for example 2026-12-23T07:05:00Z")
    parser.add_argument("--end", type=parse_time, help="default: now")
    parser.add_argument("--skip-health", action="store_true", help="for past or lab incidents")
    parser.add_argument("--output", help="also save to this new file")
    args = parser.parse_args(argv)
    args.end = args.end or dt.datetime.now(dt.timezone.utc).timestamp()
    args.start = args.start or args.end - 1800
    if not 60 <= args.end - args.start <= MAX_WINDOW:
        parser.error("the window must be between 1 minute and 24 hours")
    data = collect(args)
    report = render(data)
    print(report, end="")
    if args.output:
        try:
            with open(args.output, "x", encoding="utf-8") as out:
                out.write(report)
        except OSError as exc:
            print(f"ERROR: could not save the report: {exc}", file=sys.stderr)
            return 1
    return 1 if data["episodes"] is None else 0


if __name__ == "__main__":
    sys.exit(main())

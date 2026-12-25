# Runbook: ReliantOpsHigh5xxRate

Status: written 2026-12-25; not yet followed during a live alert.

**Severity:** warning. **Fires when** more than 5% of requests have returned a 5xx error for 5
minutes, with traffic above 0.1 requests per second.

Run every command from the project root.

## 1. Confirm and collect the facts

```bash
python3 scripts/incident_summary.py
curl -s -m 5 -w '\nHTTP %{http_code}\n' http://localhost:8000/health/database
docker compose ps -a
```

The report names the paths with the most errors and when they started.

## 2. Read the errors

```bash
docker compose logs --timestamps --since 15m api | grep -E '" 5[0-9]{2} |ERROR|Traceback' | tail -30
```

## 3. Match what you see

| What you see | Likely reason | What to do |
|---|---|---|
| `/health/database` returns 503 | The API cannot reach the database | `docker compose logs --tail 30 db`, then `docker compose up -d db` |
| Database healthy, errors on one path | A fault in the code behind that path | Read its traceback, then look at recent changes with `git --no-pager log --oneline -5` |
| Database healthy, errors on every path | A problem in the API process or its settings | Save the logs, then `docker compose restart api` |

After a database outage the API reconnects by itself. It does not need a restart
([reliability-testing.md](../reliability-testing.md), section 5).

## 4. Check that it recovered

`/health/database` returns 200 and new log lines show no 5xx responses. The alert clears later than
the fault: in the lab it took about 4 to 5 minutes of healthy traffic, because the rule looks at the
last 5 minutes.

## Known gaps

- With almost no traffic this alert cannot fire, even if every request fails. Check
  `/health/database` directly.
- The previous image is kept as `reliantops-api:0.1-prev`, but going back to it has not been tested.

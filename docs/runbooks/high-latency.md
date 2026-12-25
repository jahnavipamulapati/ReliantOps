# Runbook: ReliantOpsHighLatency

Status: written 2026-12-25; not yet followed during a live alert.

**Severity:** warning. **Fires when** more than 10% of requests have taken longer than 1 second for
5 minutes, with traffic above 0.1 requests per second.

Run every command from the project root.

## 1. Confirm and collect the facts

```bash
python3 scripts/incident_summary.py
curl -s -o /dev/null -m 10 -w 'health: %{time_total}s\n' http://localhost:8000/health
curl -s -o /dev/null -m 10 -w 'health with database: %{time_total}s\n' http://localhost:8000/health/database
```

The API logs do not record how long a request took, so the slow paths come from Prometheus.

## 2. Look for what is busy

```bash
docker stats --no-stream
free -h
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "select pid, state, now() - query_start as running_for, left(query, 60) as query from pg_stat_activity where datname = current_database()"'
```

## 3. Match what you see

| What you see | Likely reason | What to do |
|---|---|---|
| `/health` fast, `/health/database` slow | The database is slow or its connections are used up | Look for an `active` query with a long `running_for` |
| Both slow, and CPU or memory nearly full | The laptop is overloaded | Stop other work, such as the `kind` cluster: `docker stop reliantops-control-plane` |
| Both fast, but the report names one path | That path waits for something | Read the code behind it and recent changes |
| Both fast, and the slow share is falling | The slow period is already over | Keep watching; save the report |

## 4. Check that it recovered

Run the report again: the end value of "slower than 1 s" should be falling. In the lab the alert
cleared about 4 minutes after the slow requests stopped.

## Known gaps

- The rule only measures "slower than 1 second", so a change from 50 ms to 900 ms raises no alert.
- With almost no traffic this alert cannot fire.

# Runbook: ReliantOpsAPIDown

Status: used in a drill on 2026-12-25 with the API stopped on purpose. The other rows in step 3
were not tested.

**Severity:** critical. **Fires when** Prometheus has been unable to reach the API for 1 minute.

Run every command from the project root.

## 1. Confirm

```bash
curl -s -m 5 -w '\nHTTP %{http_code}\n' http://localhost:8000/health
docker compose ps -a
```

## 2. Collect the facts before changing anything

```bash
python3 scripts/incident_summary.py
docker compose logs --timestamps --tail 50 api
docker inspect -f 'status={{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}} restarts={{.RestartCount}}' reliantops-api-1
```

## 3. Match what you see

| What you see | Likely reason | What to do |
|---|---|---|
| Docker commands fail | Docker Desktop is closed or paused | Start or resume it, then go back to step 1 |
| API `Exited`, exit code 0 | It was stopped on purpose | Ask who stopped it, then `docker compose up -d api` |
| API `Exited`, exit code 137 | It was killed; `oom=true` means it ran out of memory | Check `free -h`, then `docker compose up -d api` |
| API `Exited`, another code | It failed while starting | Read the last log lines first; a missing `DATABASE_URL` stops the API at startup |
| API `healthy`, but port 8000 does not answer | Port forwarding broke, seen after WSL restarts | `docker compose up -d --no-deps --force-recreate api` |
| `/health` returns 200, but the alert is active | Prometheus cannot reach the API | `docker compose logs --tail 30 prometheus`, then `docker compose up -d --no-deps --force-recreate prometheus` |

## 4. Check that it recovered

```bash
curl -s -m 5 -w '\nHTTP %{http_code}\n' http://localhost:8000/health/database
```

This must return 200 with `"database":"connected"`. Then open <http://localhost:9090/alerts> and
wait until the alert is inactive.

## Do not

- Do not run `docker compose down -v`: it deletes the database volume.
- Do not restart before step 2: recreating the container removes its logs.

## Known gaps

- There is no Alertmanager, so nobody is told when the alert fires.
- If Prometheus itself is down, no alert fires at all.
- Do not count on an automatic restart: in the earlier termination test the API had to be started by
  hand ([reliability-testing.md](../reliability-testing.md), sections 7 and 8).

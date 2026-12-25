# ReliantOps — Deployment & Reliability Testing Report

## 1. Purpose

This document records deployment and reliability experiments performed during
Module 6.4 of ReliantOps.

The objective is to verify application behavior during service restarts,
database outages, dependency recovery, container termination, and manual
recovery.

Experiments are performed in the local Docker Compose environment. These results
represent controlled local tests, not production availability or production
incident outcomes.

## 2. Test Environment

| Component | Configuration |
|---|---|
| Platform | Ubuntu WSL2 |
| Container environment | Docker Desktop with WSL2 integration |
| Orchestration | Docker Compose |
| Application | ReliantOps FastAPI API |
| Database | PostgreSQL 16 container |
| API binding | `127.0.0.1:8000` |
| Database host port | Not published |
| Database storage | Named Docker volume `postgres_data` |
| API restart policy | `unless-stopped` |
| DB restart policy | `unless-stopped` |

The API and database are separate Compose services. The API depends on the
database health check before starting.

## 3. Experiment 1 — Database Persistence Across Container Restart

### Objective

Verify that database records persist across a normal Docker Compose service
restart.

### Procedure

1. Verify the API and database services are running.
2. Confirm the API list endpoint initially returns no records.
3. Create a temporary test record through the API.
4. Retrieve the record and verify its contents.
5. Restart the Docker Compose services.
6. Retrieve the same record again.
7. Verify that the record remains present.
8. Delete the temporary record.
9. Verify that the API list endpoint returns an empty list.

### Observed Results

| Check | Result |
|---|---|
| Initial API list | Empty |
| Temporary record creation | Successful |
| Record retrieval before restart | Successful |
| Compose services restarted | Successful |
| Record retrieval after restart | Successful |
| Temporary record deletion | Successful |
| Final API list | Empty |

### Conclusion

Database data persisted across the tested Compose service restart. The temporary
test record was removed afterward, and the API list was verified empty.

This experiment supports the persistence behavior of the configured named volume
during a normal service restart. It does not prove protection against every
storage failure, volume deletion, database corruption, or host failure.

---

## 4. Experiment 2 — Database Outage Detection

### Objective

Verify how the API behaves when its database dependency is unavailable.

### Baseline

Before the experiment:

- API liveness endpoint was healthy.
- Database health endpoint was healthy.
- API and database containers were running.

### Procedure

1. Stop the database service using Docker Compose.
2. Confirm the database container is stopped.
3. Check API liveness.
4. Check the API database-health endpoint.
5. Record the responses.

### Observed Results

| Check | Result |
|---|---|
| Database service stopped | Confirmed |
| API process | Remained running |
| API liveness `/health` | HTTP 200, `{"status":"healthy"}` |
| Database health `/health/database` | HTTP 503 |
| Database status | Disconnected |

### Conclusion

The API liveness endpoint continued to report that the API process was healthy
while the database-health endpoint correctly reported the unavailable database.

This demonstrates the distinction between application-process liveness and
dependency health.

---

## 5. Experiment 3 — Database Recovery Without API Restart

### Objective

Verify whether the API recovers database connectivity after the database service
is restored, without restarting the API container.

### Procedure

1. Keep the API running while the database is stopped.
2. Confirm the database-health endpoint reports the database disconnected.
3. Start the database service again.
4. Wait for the database health check to pass.
5. Recheck the API database-health endpoint.
6. Confirm the API is connected to the recovered database.
7. Verify the API container did not need to be restarted for this recovery.

### Observed Results

| Check | Result |
|---|---|
| Database restored | Successful |
| Database container health | Healthy |
| API container restart required | No |
| Database-health endpoint | HTTP 200 |
| Database connection status | Connected |

### Conclusion

The API regained database connectivity after the database service was restored,
without restarting the API container.

This verifies recovery from the tested database outage scenario. It does not
establish recovery behavior for all possible database, network, or connection
pool failures.

---

## 6. Experiment 4 — Container Restart Policy Configuration

### Objective

Configure and verify Docker restart policies for the API and database services.

### Initial Finding

The Compose configuration did not initially define restart policies for either
service.

### Change

The following restart policy was added to both services:

```yaml
restart: unless-stopped
```
No other Compose configuration changes were part of this restart-policy change.

### Validation

1. Validate the Compose configuration.
2. Apply the updated Compose configuration.
3. Inspect the running API container.
4. Inspect the running database container.
5. Verify the configured restart policy.
6. Check service health.

### Observed Results

| Service | Configured policy | Verification |
|---|---|---|
| API | `unless-stopped` | Verified by container inspection |
| DB | `unless-stopped` | Verified by container inspection |

Compose configuration validation succeeded. The updated configuration was
applied, and both services were running afterward. The database reported healthy,
and both API health endpoints were verified healthy.

### Conclusion

The restart policies are configured and verified on both running containers.

Configuration verification alone does not prove that every failure scenario
will result in a successful automatic restart. Automatic restart behavior is
documented separately below.
---

## 7. Experiment 5 — Controlled API Container Termination

### Objective

Observe the API container's behavior following a controlled Docker-issued
termination.

### Procedure

1. Verify the API is running.
2. Terminate the API container using Docker.
3. Inspect the API container state, exit code, restart count, OOM status,
   restart policy, and error field.
4. Review recent API container logs.
5. Determine whether automatic restart was observed.

### Observed Results

| Inspection | Result |
|---|---|
| Container status after termination | Exited |
| Exit code | 137 |
| OOMKilled | False |
| Error field | Empty |
| Restart count | 0 |
| Restart policy | `unless-stopped` |
| Automatic restart observed | No |

The exit code was consistent with a SIGKILL-style termination. The inspection
reported `OOMKilled` as false, so this experiment did not establish an
out-of-memory termination.

The recent logs showed normal application startup, Uvicorn listening, and
successful health endpoint activity before termination. No application errors
were identified in the reviewed log tail.

### Conclusion

Automatic API restart was not observed during this experiment. The reason for
the restart behavior was not conclusively established.

The restart policy configuration was verified, but this experiment does not
prove automatic crash recovery.
---

## 8. Experiment 6 — Manual API Recovery

### Objective

Restore the API service after the controlled termination and verify operational
health.

### Procedure

1. Inspect the service state after termination.
2. Restore the API using Docker Compose.
3. Verify the API container is running.
4. Verify the database is healthy.
5. Check API liveness.
6. Check database connectivity through the API health endpoint.

### Observed Results

| Check | Result |
|---|---|
| API restored using Compose | Successful |
| API container | Running |
| Database container | Healthy |
| API liveness | Healthy |
| Database health endpoint | Healthy / connected |

### Conclusion

Manual service recovery using Docker Compose was successful. Both API and
database health were verified after recovery.
---

## 9. Overall Findings

| Capability | Finding |
|---|---|
| Database persistence | Verified across the tested Compose restart |
| Temporary test data cleanup | Verified |
| API liveness during DB outage | Verified |
| Dependency health detection | Verified |
| Database recovery | Verified |
| Recovery without API restart | Verified for the tested DB outage |
| Restart-policy configuration | Verified |
| Automatic API restart after termination | Inconclusive; not observed |
| Manual API recovery | Verified |
| Local service health after recovery | Verified |

## 10. Limitations

- Experiments were performed in a local development environment.
- No production availability claim is made.
- No load testing was performed as part of these experiments.
- CPU and memory snapshots are observational, not performance benchmarks.
- No resource limits were configured as part of these experiments.
- Automatic API restart behavior was not successfully demonstrated.
- The controlled termination experiment did not establish the cause of the
  observed restart behavior.
- Database persistence was tested across the observed restart scenario, not
  storage loss, volume deletion, corruption, or host failure.
- Recovery durations and MTTD/MTTR were not systematically measured.
- No formal backup-and-restore experiment was completed in this module.
---

## 11. Follow-up Actions

- Investigate and test Docker restart-policy behavior using controlled,
  reproducible failure scenarios.
- Record timestamps for failure start, detection, and recovery in future tests.
- Measure deployment duration and recovery duration.
- Add monitoring and alerting in the monitoring module.
- Evaluate resource limits and resource behavior under load.
- Plan and test database backup and restoration.
- Add further failure scenarios and document their outcomes.
- Update the project-wide metrics and evidence tracker as new results are
  verified.

## 12. Evidence Integrity

This report records actual experiments and their observed results. Where a result
was inconclusive, it is identified as such.

Future experiments should capture reproducible command outputs, timestamps,
service states, health responses, and relevant logs. Credentials and sensitive
values must be redacted before evidence is stored or shared.

## 13. Later Experiments: Alerts and Kubernetes (December 2026)

Added 2026-12-25. Sections 1 to 12 describe Module 6.4 and are unchanged. The results
below come from `docs/metrics-and-evidence.md`, which holds the full record.

### 13.1 Alert Lifecycle Under Injected Faults

An isolated lab ran the real API with two extra fault routes. Each run sent healthy
traffic for 120 s, faults for 480 s, then healthy traffic until the alert cleared, at up
to 2 requests per second.

| Measure | 5xx, 2026-12-19 | 5xx, 2026-12-23 | Latency, 2026-12-19 | Latency, 2026-12-23 |
|---|---|---|---|---|
| Alert `pending` after fault start | 29 s | 33 s | 59 s | 64 s |
| Alert `firing` after fault start | 5 min 30 s | 5 min 33 s | 5 min 59 s | 6 min 4 s |
| Alert `inactive` after faults stopped | 4 min 39 s | 4 min 47 s | 3 min 43 s | 3 min 48 s |

Most of the time before `firing` is deliberate: both rules wait 5 minutes (`for: 5m`), so
that short spikes do not raise an alert. The slow return to `inactive` comes from the
5-minute rate window.

**Limits:** two runs per alert with constant synthetic traffic and one faulty route each.
No Alertmanager, so no notification was sent. These are not MTTD or MTTR figures.

### 13.2 Database Outage and Pod Replacement on Kubernetes

One run on 2026-12-24 on a local single-node `kind` cluster with one API replica.

| Check | Result |
|---|---|
| Database scaled to 0 | API pod not ready after 33 s; the Service had no ready endpoint |
| A further 75 s without the database | 0 API restarts; `/health` still HTTP 200 inside the pod |
| Database scaled back to 1 | API ready again in 6 s; a marker row was still present |
| API pod deleted | A new pod was ready in 11 s |

This matches sections 4 and 5: a database outage makes the API unready but does not
restart it. Deleting a pod is not the same as an application crash, so section 7 is still
open: automatic recovery from a crash has not been demonstrated.

**Limits:** single run, no traffic during the test and downtime not measured. A node
failure was not tested.

### 13.3 API-Down Drill With the Runbook

One planned drill on 2026-12-25 on the normal Compose stack. The API was stopped on purpose
and brought back with the fix in `docs/runbooks/api-down.md`. A script ran the commands.

| Event | Time |
|---|---|
| Alert `pending` | 21 s after the API was stopped |
| Alert `firing` | 83 s after the API was stopped |
| `/health/database` HTTP 200 | 3 s after the fix was started |
| Alert `inactive` | 28 s after the fix was started |

The incident summary script was run while the alert was firing. It named the right alert and
showed the container as exited, but it also suggested checking PostgreSQL first, although the
database was healthy. The script had treated "no answer from the API" as a database failure.
This was corrected and covered by a test (commit `ddd8c0a`). The saved report keeps the wrong
hint, because it records what happened.

**Limits:** one planned drill with a known cause and a clean stop, not a crash. The alert state
was read every 5 s. The fix started at once, so these times are not MTTD or MTTR.

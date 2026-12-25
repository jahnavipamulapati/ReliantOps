# ReliantOps

A small service-catalogue API, and everything needed to run it reliably: automated checks,
monitoring, alerts, backups, a Kubernetes deployment and tested runbooks.

The application is simple on purpose. The project is about **operating** it: how it is built,
checked, watched, broken and brought back.

> Everything runs on one laptop. Results come from local tests and planned drills, not from
> production, and each one is recorded with its limits in the
> [evidence file](docs/metrics-and-evidence.md).

## How it fits together

```mermaid
flowchart LR
    user["User"] -->|"requests"| api["FastAPI API"]
    api <-->|"SQL"| db[("PostgreSQL")]
    api -->|"metrics"| prom["Prometheus<br/>3 alert rules"]
    prom -->|"graphs"| graf["Grafana<br/>dashboard"]
    prom -->|"alerts, metrics"| script["Incident<br/>summary script"]
    api -->|"logs, health"| script
```

More detail: [architecture](docs/architecture.md). The story, tool choices, and what
broke and how I fixed it: [case study](docs/case-study.md).

![Grafana dashboard with API health, request rate, responses, latency, memory and CPU](docs/images/grafana-dashboard.png)

*The Grafana dashboard on 2026-12-25 during 10 minutes of synthetic test traffic.*

## What it includes

| Area | What was built | Where |
|---|---|---|
| Application | FastAPI and PostgreSQL, 33 automated tests, 99.29% coverage of the API code | [`app/`](app), [`tests/`](tests) |
| Containers | Docker Compose stack, non-root API image, images pinned by digest | [`compose.yaml`](compose.yaml), [`Dockerfile`](Dockerfile) |
| CI | Tests, Compose, Terraform and Helm checks, image build, alert rule tests, Trivy scan | [workflow](.github/workflows/reliantops-ci.yml) |
| Monitoring | Prometheus with 3 alert rules, Grafana dashboard with 7 panels | [`monitoring/`](monitoring), [`dashboard/`](dashboard) |
| Kubernetes | Manifests and a Helm chart, tested on a local single-node cluster | [`infrastructure/kubernetes/`](infrastructure/kubernetes), [`infrastructure/helm/`](infrastructure/helm/reliantops) |
| Configuration | Ansible baseline that finds and repairs changed settings on one local node | [`ansible/`](ansible) |
| Cloud network | Terraform code for an AWS network; the application is not deployed to AWS | [`infrastructure/terraform/`](infrastructure/terraform) |
| Operations | Backup and restore check, incident summary script, one runbook per alert | [`scripts/`](scripts), [runbooks](docs/runbooks) |

## What happened when things were broken on purpose

| Test | Result |
|---|---|
| API stopped | Critical alert after 83 s; healthy 3 s after the runbook fix was started |
| API returning errors | Alert after about 5 min 30 s; the rule waits 5 minutes to ignore short spikes |
| Database stopped on Kubernetes | API taken out of traffic after 33 s without a restart; ready again 6 s after the database returned |
| API pod deleted on Kubernetes | Replacement ready in 11 s |
| Database restored from a backup | 10,000 test rows restored to a separate server; row count and checksum matched |

![The ReliantOpsAPIDown alert firing in Prometheus](docs/images/alert-firing.png)

*The critical alert firing on 2026-12-25, after the API was stopped on purpose.*

The API drill also exposed a mistake: the incident script pointed at the database when only the API
was down. It was corrected and covered by a test. The full record, with limits, is in
[reliability testing](docs/reliability-testing.md).

## Run it

You need Git, Docker with Compose, `curl` and `openssl`, on Linux or Windows with WSL2. Ports 3000,
8000 and 9090 must be free. Run these commands from the project root:

```bash
bash scripts/create-local-env.sh          # settings files with random passwords
docker compose up -d --build              # API, PostgreSQL, Prometheus, Grafana
docker compose run --rm --no-deps \
  -v "$PWD/alembic.ini:/migrate/alembic.ini:ro" \
  -v "$PWD/migrations:/migrate/migrations:ro" \
  -w /migrate api alembic upgrade head    # create the database tables
```

Check that it works by adding a service and listing it:

```bash
curl -s http://localhost:8000/health/database
curl -s -X POST http://localhost:8000/api/v1/services/ \
  -H 'Content-Type: application/json' \
  -d '{"name": "billing", "environment": "dev", "status": "healthy"}'
curl -s http://localhost:8000/api/v1/services/
```

| Page | Address |
|---|---|
| API documentation | <http://localhost:8000/docs> |
| Alerts | <http://localhost:9090/alerts> |
| Dashboard | <http://localhost:3000> (user `admin`, password in `.env`) |

If something does not work, see [troubleshooting](docs/troubleshooting.md).

## Remove it

```bash
docker compose stop       # pause; nothing is removed
docker compose down       # remove the containers, keep the data
```

To delete the data as well, use `docker compose down -v`. **This permanently deletes the database,
dashboard and metrics volumes**, so take a backup first with `bash scripts/backup-postgres.sh`.

If you also created the local Kubernetes cluster, `kind delete cluster --name reliantops` removes it
and its data.

## Honest limits

- One laptop, one database, no high availability, and no production traffic.
- Alerts are visible in Prometheus, but there is no Alertmanager, so nobody is notified.
- CI checks and builds the project. It does not deploy it.
- Automatic recovery from an application crash was not demonstrated.
- The incident summary script uses fixed rules, not AI, and does not confirm a cause.
- Trivy results are dated snapshots. CI fails only on high or critical findings that have a fix.

Deploying to AWS was [deferred](docs/decisions/ADR-004-aws-deployment-architecture.md) to keep the
cost at zero. Design decisions are recorded in [`docs/decisions/`](docs/decisions).

## License

[MIT](LICENSE)

## Author

Jahnavi Pamulapati

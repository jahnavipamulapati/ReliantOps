# ReliantOps architecture

ReliantOps is a small service-catalogue API with the tooling needed to run it: automated
checks, monitoring, alerts, backups and a Kubernetes deployment. Everything runs on one
laptop. No application is deployed to AWS (see the last section).

## The running system

The API, PostgreSQL, Prometheus and Grafana are four Docker Compose containers. Arrows show which
way information flows.

```mermaid
flowchart LR
    user["User"] -->|"requests"| api["FastAPI API"]
    api <-->|"SQL"| db[("PostgreSQL")]
    api -->|"metrics"| prom["Prometheus<br/>3 alert rules"]
    prom -->|"graphs"| graf["Grafana<br/>dashboard"]
    prom -->|"alerts, metrics"| script["Incident<br/>summary script"]
    api -->|"logs, health"| script
```

| Part | Job | Good to know |
|---|---|---|
| API | Create, read, update and delete service records | `/health` checks the process; `/health/database` also checks the database |
| PostgreSQL | Stores the records | Not published outside the Compose network; data is kept in a named volume |
| Prometheus | Collects metrics and evaluates the alert rules | There is no Alertmanager, so alerts are visible but nobody is notified |
| Grafana | Shows the metrics | Data source and dashboard are loaded from files in `dashboard/` |
| Incident summary script | Combines alerts, metrics, logs and health into one report | Fixed rules, not AI; started by hand |

The published ports listen on `127.0.0.1` only. Prometheus, Grafana and PostgreSQL images
and the Python base image are pinned by digest, and Python packages are pinned in
`constraints.txt`.

## From a change to a checked build

```mermaid
flowchart LR
    change["Push to a<br/>pull request"] --> tests["Tests<br/>coverage of 90% or more"]
    tests --> config["Compose, Terraform<br/>and Helm checks"]
    config --> image["Build the<br/>API image"]
    image --> rules["Alert rule<br/>tests"]
    rules --> scan["Trivy scan"]
```

The steps run in GitHub Actions, and a failing step stops the run. The pipeline ends there:
nothing is deployed automatically.

## The same application on Kubernetes

The API and a separate PostgreSQL also run on a local single-node `kind` cluster, either from
plain manifests (`infrastructure/kubernetes/`) or from a Helm chart
(`infrastructure/helm/reliantops/`). Database tables are created by a one-time migration Job.

- **Liveness uses `/health`.** If it fails, Kubernetes restarts the container.
- **Readiness uses `/health/database`.** If the database is down, the API stops receiving
  traffic but is not restarted, because a restart would not fix the database.

Prometheus and Grafana run only in the Compose stack; the cluster is not monitored. The cluster
and the Compose stack are not run together, because WSL has 3.7 GiB of memory.

## Supporting tools

| Tool | Used for | Limit |
|---|---|---|
| Terraform | AWS network code | Checked with `fmt` and `validate`; the application is not deployed |
| Ansible | Consistent folders, settings and permissions | One local node |
| Trivy | Image scan in CI | Fails only on high or critical findings that have a fix |
| Backup scripts | Database dump and restore check | Started by hand; no off-machine copy |

## What is deliberately not here

- **AWS application deployment.** Deferred on 2026-12-10 to keep costs at zero. The design is in
  [ADR-004](decisions/ADR-004-aws-deployment-architecture.md) and
  [ADR-005](decisions/ADR-005-network-and-access-design.md).
- **High availability.** One laptop, one database, and one API container in Compose.
- **Alert notifications, tracing and central log storage.**

## Where to read more

- Evidence for every claim: [metrics-and-evidence.md](metrics-and-evidence.md)
- Failure tests: [reliability-testing.md](reliability-testing.md)
- When something breaks: [runbooks](runbooks/) and [troubleshooting.md](troubleshooting.md)

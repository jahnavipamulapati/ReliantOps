# ReliantOps — Metrics & Evidence Tracker

> **How to read this file.** Section 8 holds the current results, and section 9 is the dated log
> behind them. Sections 3, 4 and 11 to 13 are earlier records: they show what was true on their
> date, and some gaps listed there were closed later.

## 1. Purpose

This document is the central tracker for measurable outcomes, technical evidence,
reliability experiments, and automation improvements
collected throughout the ReliantOps project.

Metrics will be recorded continuously as modules are completed rather than
reconstructed at the end.

## 2. Measurement Principles

- Record only results that have been actually measured or verified.
- Establish a baseline before claiming improvement.
- Record the measurement method, environment, and relevant conditions.
- Distinguish configured capabilities from experimentally verified behavior.
- Record limitations, failed experiments, and inconclusive results.
- Do not use illustrative numbers as actual project achievements.
- Recheck metrics before presenting them.
- Redact credentials, tokens, secrets, and sensitive information from evidence.

## 3. Verified Outcomes up to 2026-12-23

| Area | Result | Status | Evidence / Notes |
|---|---|---|---|
| Automated tests | 18 passed | Verified | pytest 9.2.0, Python 3.12.3, re-run 2026-12-13; output saved outside the repo at `~/baseline-pytest-2026-12-13.txt` |
| Test coverage | 99.29% (140 of 141 statements) | Verified | Re-run 2026-12-13; only uncovered line is the missing-`DATABASE_URL` error branch in `connection.py` |
| Coverage threshold | 90% | Verified | `--cov-fail-under=90` in `pyproject.toml`; gate met on 2026-12-13 |
| Database persistence | Data persisted across Compose restart | Verified | Temporary record retrieved after restart |
| Temporary test data cleanup | Test record deleted and list verified empty | Verified | API response |
| API during database outage | API liveness returned HTTP 200 | Verified | Outage experiment |
| Database health during outage | HTTP 503, disconnected | Verified | Health endpoint |
| Database recovery | Recovered without restarting API | Verified | Recovery experiment |
| Restart policies | API and DB configured as `unless-stopped` | Verified | Compose config and container inspection |
| Automatic API restart after kill | Not observed | Inconclusive | Controlled termination experiment |
| Manual API recovery | Successfully restored using Compose | Verified | Service and health checks |
| API host binding | `127.0.0.1:8000` | Verified | Compose configuration |
| Database port exposure | No host port published | Verified | Compose configuration |
| Database storage | Named volume `postgres_data` | Verified | Compose configuration |
| Docker resource usage | Idle snapshots collected | Observational only | `docker stats`; not a benchmark |
| Local Docker image build | 47.3 seconds | Verified | Successful local build; `reliantops-api:0.1` |
| Docker image size | Approximately 278 MB | Verified | Image inspection; 277,937,236 bytes |
| GitHub Actions CI | Last 5 runs on `main`: 4 passed, 1 failed; run time 42-58 s. Newest passing run executes pytest (with 90% coverage gate), Compose config validation and Docker image build, with a Postgres service container | Verified | `gh run list` and `gh run view --job`, 2026-12-13. The failure was fixed in `3f3b7fd` (per project notes). No vulnerability scanning, linting or deployment step. Later local commits not yet run in CI |
| High-5xx alert lifecycle (lab) | inactive, pending, firing, inactive observed | Verified (two single runs, consistent) | `lab/alert-experiments/results/5xx-run1-*.txt` (2026-12-19) and `5xx-run2-*.txt` (2026-12-23, pinned image); see sections 13.4 and 13.5 |
| High-latency alert lifecycle (lab) | inactive, pending, firing, inactive observed | Verified (two single runs, consistent) | `lab/alert-experiments/results/latency-run1-*.txt` (2026-12-19) and `latency-run2-*.txt` (2026-12-23, pinned image); see sections 13.4 and 13.5 |

> Earlier snapshot. The current test count, coverage and CI steps are in sections 8 and 9.

### Local Environment and Resource Observations — 2026-12-06

These are point-in-time observations from the local WSL2 environment. They
are not load-test results, sustained resource measurements, capacity
benchmarks, or AWS instance-sizing evidence.

| Resource | Observed value | Context |
|---|---:|---|
| WSL CPU | 4 vCPU | Local WSL2 environment |
| WSL memory | 3.7 GiB total; 2.7 GiB available | Point-in-time observation |
| WSL swap | 1.0 GiB total; 0 used | Point-in-time observation |
| WSL root filesystem | 953 GB available | `df -h /` |
| Windows D: filesystem | 164 GB available | `df -h /mnt/d` |
| Docker named volumes | 513.47 MB | Docker volume usage snapshot |
| PostgreSQL data directory | 70 MB | Local directory size |
| Prometheus data directory | 2.4 MB | Local directory size |
| Grafana data directory | 422 MB | Local directory size |
| Grafana plugins directory | 420.4 MB | Local directory size |
| Docker build cache | 759.7 MB | Docker system disk-usage snapshot |

#### Container Resource Snapshot

Single `docker stats --no-stream` observation:

| Container | Memory usage | CPU usage |
|---|---:|---:|
| PostgreSQL | 43.24 MiB | 8.72% |
| API | 81.64 MiB | 0.26% |
| Prometheus | 29.91 MiB | 0.65% |
| Grafana | 289.7 MiB | 2.78% |
| **Combined memory** | **444.49 MiB** | — |

This is one observational snapshot, not a load test or sustained measurement.
CPU usage is instantaneous and workload-dependent. These values must not be
used as production capacity or AWS instance-sizing claims.

#### Grafana Plugin Disk Usage

| Plugin | Disk usage |
|---|---:|
| CloudWatch | 95.4 MB |
| Prometheus | 55.3 MB |
| Tempo | 45.8 MB |
| Loki | 41.5 MB |
| MSSQL | 37.2 MB |
| grafana-pyroscope-datasource | 32.5 MB |
| MySQL | 31.9 MB |
| OpenTSDB | 28.4 MB |
| grafana-lokiexplore-app | 18.8 MB |
| grafana-pyroscope-app | 11.7 MB |
| grafana-exploretraces-app | 9.8 MB |
| grafana-metricsdrilldown-app | 9.6 MB |
| grafana-advisor-app | 2.4 MB |
| **Total** | **420.4 MB** |

Plugin presence does not establish that a plugin is actively used. The
provisioning directory contained a Prometheus datasource configuration;
this does not rule out datasources created manually in Grafana.

## 4. Module-by-Module Tracking

> Snapshot of the early modules. Several items marked as not done here were completed later;
> see sections 8 and 9.

### Modules 1–3: Foundation, API, Database and Containers

| Outcome | Result | Status |
|---|---|---|
| Application/API foundation | Implemented | Complete |
| Database integration | PostgreSQL with SQLAlchemy | Complete |
| Database migrations | Alembic | Complete |
| API health checks | Implemented | Complete |
| Automated testing | 18 tests, 99.26% latest known coverage | Recheck |
| Containerization | Docker | Complete |
| Multi-service local environment | Docker Compose API + DB | Complete |
| Data persistence | Named Docker volume | Verified |

### Module 4: CI/CD Foundations

| Metric | Current status |
|---|---|
| GitHub Actions workflow | Implemented |
| Automated test execution | Implemented |
| CI test coverage threshold | Configured |
| Pipeline duration | Not measured systematically |
| CI success rate | Not measured systematically |
| Failure detection time | Not measured |
| Build/test stage durations | Not measured |

### Module 5: Infrastructure as Code — Terraform

| Metric | Current status |
|---|---|
| Terraform implementation | Complete |
| Infrastructure provisioning duration | Not measured |
| Infrastructure reproducibility | To be measured |
| Manual steps reduced | Not measured |
| Terraform plan/apply outcomes | Evidence to collect |
| Infrastructure resource inventory | To be documented |

### Module 6: Cloud Deployment & Operational Reliability

| Metric / Outcome | Current status |
|---|---|
| Local deployment architecture | Implemented |
| API and database deployment | Verified |
| Database persistence across restart | Verified |
| Database outage detection | Verified |
| Database recovery | Verified |
| API recovery without API restart | Verified for DB recovery |
| Restart policies | Configured and verified |
| API crash auto-restart | Inconclusive |
| Manual recovery procedure | Verified |
| Deployment duration | Not measured |
| Recovery duration | Not systematically measured |
| Resource limits | Not configured |
| Resource usage under load | Not measured |
| API metrics endpoint | Implemented and verified |
| Prometheus API scraping | Configured and verified |
| Grafana Prometheus datasource | Configured and verified |
| Grafana overview dashboard | Implemented and visually verified |
| API availability alert | Rule loaded and healthy; live down → pending → firing → recovery validated |
| High 5xx-rate alert | Rule loaded and healthy; simulated validation passed; live firing/recovery not tested |
| High latency alert | Rule loaded and healthy; simulated validation passed; live firing/recovery not tested |
| Alert rule unit tests | 3 simulated scenarios passed |
| Alert notifications / Alertmanager | Not configured |
| Actual API-down detection time | Not systematically measured |
| High 5xx / latency detection time | Not measured live |
| Alert false-positive rate | Not measured |

### Module 7.4: AWS Deployment Architecture and Readiness

| Checkpoint | Outcome | Current status |
|---|---|---|
| 7.4.1 — Target architecture | Single-EC2 Docker Compose architecture accepted and documented | Accepted and documented |
| 7.4.2 — Network and access design | Network boundaries and access requirements documented | Accepted and documented; implementation pending |
| 7.4.3 — Security design | Baseline security design accepted in ADR-003 | Accepted; deployment controls pending |
| 7.4.4 — Deployment requirements | Compute, storage, networking, IAM, secrets, TLS, monitoring, backup, and outbound requirements reviewed | Completed — requirements review and documentation only |
| 7.4.5 — Readiness gap assessment | Compare requirements with implementation and record evidence-based gaps | Completed — assessment documented; AWS inventory limitations recorded |
| 7.4.6 — Deployment decision | Review readiness, risks, budget, and AWS cost evidence | Completed — remain local; AWS deployment deferred under the ₹0 budget |

## 5. Future Measurement Roadmap

### Infrastructure and Deployment

- Terraform provisioning duration
- Deployment duration
- Deployment success rate
- Infrastructure reproducibility
- Rollback duration
- Manual deployment steps reduced
- Configuration drift detection

### CI/CD

- Total pipeline duration
- Build duration
- Test duration
- Pipeline success rate
- Failure detection time
- Deployment automation coverage
- Manual versus automated steps

### Monitoring and Observability

- Monitoring coverage
- Health-check coverage
- Alert detection time under controlled experiments
- Alert accuracy and false-positive rate
- Alert rule test coverage and scenario results
- Notification delivery and integration testing, when implemented
- Log coverage
- Dashboard coverage
- Time to identify an issue
- Monitoring behavior during service and dependency failures

### Reliability and Incident Response

- Mean Time to Detect (MTTD)
- Mean Time to Recover (MTTR), with definition documented
- Incident detection time
- Recovery time
- Recovery success rate
- Availability during defined test windows
- Dependency failure behavior
- Restart and recovery behavior
- SLO compliance during controlled experiments

### Security and DevSecOps

- Security findings by severity
- Findings remediated
- Remediation duration
- Dependency scanning coverage
- Secrets detection
- Container security findings
- Infrastructure security findings
- Security checks integrated into CI/CD

### Automation

- Manual task duration
- Automated task duration
- Time saved
- Percentage time reduction
- Manual steps eliminated
- Automation success rate
- Repeatability of automated tasks

### Infrastructure Resources and Cost

- CPU utilization
- Memory utilization
- Resource usage under load
- Resource efficiency
- Resource limits and behavior
- AWS cost by service
- Cost optimization outcomes

### AI Reliability Assistant

- Diagnostic accuracy
- Troubleshooting time
- Recommendation usefulness
- Unsupported recommendation rate
- Evidence-based answer rate
- Safety of proposed actions
- Human approval requirements for risky actions

## 6. Measurement Definitions

| Metric | Definition / Measurement |
|---|---|
| Deployment duration | Time from deployment initiation to the application reaching the defined healthy state |
| CI duration | Total pipeline time; record build, test and other stages separately where possible |
| MTTD | Average time from incident/failure start to detection |
| Recovery time | Time from failure start to service reaching the defined recovered state |
| Detection-to-recovery time | Time from detection to recovery |
| MTTR | Define the exact convention used before calculating; do not mix detection, repair and recovery intervals |
| Availability | Healthy duration divided by total defined observation duration, multiplied by 100 |
| Recovery success rate | Successful recovery attempts divided by total recovery attempts, multiplied by 100 |
| Automation time saved | Manual execution duration minus automated execution duration |
| Automation time reduction | Time saved divided by manual duration, multiplied by 100 |
| CI success rate | Successful pipeline runs divided by total pipeline runs, multiplied by 100 |
| Deployment success rate | Successful deployments divided by total deployment attempts, multiplied by 100 |

> Availability measured during local experiments is experimental availability, not a
> production availability claim. Measurement windows, health definitions, and
> test conditions must always be documented.

## 7. Evidence Sources

Use the following sources where applicable:

- Git history and reviewed commits
- GitHub Actions workflow runs
- Pytest and coverage reports
- Docker Compose configuration and command outputs
- Docker container inspection
- Health-check responses
- Application and database logs
- API requests and responses
- Terraform plan/apply output
- Monitoring dashboards and alert history
- Prometheus configuration and alert rule files
- Prometheus rule validation output (`promtool`)
- Alert rule test results (`promtool test rules`)
- Controlled failure and recovery experiment notes
- Security scanning reports
- Repeatable timing measurements
- AWS billing and cost evidence, when AWS resources are used

Evidence must be reproducible wherever practical. Sensitive information must be
redacted before evidence is stored or shared.

## 8. Current Results

| Result | Evidence | How far it can be claimed |
|---|---|---|
| Automated tests | 33 passed in CI, 2026-12-25 (18 for the API, 15 for the incident summary script) | Ready |
| Test coverage | 99.29% of the `reliantops` package, CI run 2026-12-25; the scripts are not included | Ready |
| Coverage threshold | 90% enforced via `--cov-fail-under=90` in `pyproject.toml`; gate met on 2026-12-13 | Ready |
| Database persistence | Verified across restart | Qualitative claim supported |
| Database outage detection | Verified HTTP 503 | Qualitative claim supported |
| Database recovery | Recovered without API restart | Qualitative claim supported |
| Restart policy configuration | Both services configured and verified | Configuration claim supported |
| Container runs as non-root user | Verified uid 999 and HTTP 200 on `/health` and `/health/database` in a standalone container, 2026-12-13; running API container also reports uid 999 (`id`, 2026-12-22) and Trivy reports configured user `appuser` for the image | Ready (configuration claim) |
| Automatic API crash recovery | Not observed | Do not claim |
| Terraform provisioning improvement | No baseline | Pending measurement |
| CI/CD pipeline speed | 1 min 58 s to 2 min 5 s in three runs on 2026-12-25, after the Terraform and Helm checks were added; not a systematic measurement | Pending measurement |
| Live alert lifecycle (lab) | High-5xx: pending 29 s, firing 5 min 30 s, cleared 4 min 39 s after faults stopped. High-latency: pending 59 s, firing 5 min 59 s, cleared 3 min 43 s after faults stopped. First of two consistent runs (section 13.5), isolated lab, synthetic traffic, about ±20 s | Observation supported; do not present as MTTD/MTTR or production performance |
| Kubernetes deployment (local) | API and PostgreSQL on a single-node `kind` cluster: health checks, memory limits, non-root containers, migration Job (2026-12-24, commit `cdb4f0e`) | Ready; always say local single-node |
| Kubernetes failure test (local) | Database outage: API unready after 33 s with 0 restarts, ready 6 s after the database returned. Deleted pod replaced in 11 s. Single run | Observation supported; not zero downtime and not crash recovery |
| Helm chart | Install and one upgrade from 1 to 2 replicas (2026-12-24, commit `023f879`); linted in CI | Ready; do not claim rollback or application version upgrades |
| Ansible node baseline | Second run changed nothing; changed settings found and repaired on one local node (2026-12-24, commit `6d27c59`) | Ready; say one local node |
| Backup and restore check | 10,000 synthetic rows restored to a separate server; row count and checksum matched (2026-12-23, commit `29799ec`) | Ready; do not claim a restore into the live database |
| Terraform and Helm checks in CI | `fmt`, `validate` and `helm lint` on every pull request update (2026-12-25, commit `658372c`) | Ready; no plan, apply or deployment |
| Alert runbooks and API-down drill | One runbook for each of 3 alerts; one drill: firing after 83 s, healthy 3 s after the fix was started (2026-12-25, commit `ddd8c0a`) | Observation supported; one planned drill, not MTTD or MTTR |
| Incident summary script | Rule-based report checked against two lab alerts and used in one drill, which exposed a wrong hint that was corrected (commits `5741da4`, `ddd8c0a`) | Ready; do not call it AI or root cause analysis |
| Container image vulnerability scan (Trivy) | 2026-12-22, Trivy 0.76.2, database updated 2026-12-22: API image 0 critical, 64 high (all in the Debian 13.8 base layer; 11 with fixes available, 53 without), no secrets; refreshed base image test: 53 high, none fixable | Observation supported; state the date and scanner version; do not claim the image is secure |
| MTTD / MTTR | No systematic measurement | Pending measurement |
| Automation time savings | No baseline | Pending measurement |
| Security findings remediated | No tracked results yet | Pending measurement |
| AWS cost optimization | No measured results yet | Pending measurement |

Only verified results are presented as achievements.

## 9. Update Log

| Date / Module | Update |
|---|---|
| Module 6.4 | Verified DB persistence across Compose restart |
| Module 6.4 | Verified API liveness during DB outage |
| Module 6.4 | Verified database health endpoint detects disconnection |
| Module 6.4 | Verified DB recovery without API restart |
| Module 6.4 | Added and verified `unless-stopped` restart policies for API and DB |
| Module 6.4 | Controlled API termination; automatic restart was not observed; manual recovery verified |
| Module 6.10 | Implemented Prometheus API-down, high-5xx-rate and high-latency alert rules |
| Module 6.10 | Validated Prometheus configuration and alert rules using `promtool` |
| Module 6.10 | Passed 3 simulated alert rule tests: API down, high 5xx rate and high latency |
| Module 6.10 | Verified all alert rules loaded in Prometheus; no alerts firing under normal conditions |
| Module 6.10 | Alert notifications / Alertmanager not configured; actual detection time and false-positive rate not measured |
| Module 6.11 | Live API-down alert lifecycle verified: target down, pending, firing, recovery, alert inactive |
| Module 6.11 | High 5xx and high-latency alerts retained as simulation-validated; live firing/recovery not performed |
| Module 6.11 | Final stack verification: four containers running; API and DB healthy; Prometheus target up; Grafana healthy |
| 2026-12-11 | Recovered the original Prometheus container after an OCI bind-mount startup failure; readiness returned HTTP 200, the API target was up, and all three alert rules loaded |
| 2026-12-11 | Isolated high-5xx experiment generated 119 HTTP 503 responses in 60.1 seconds and reached alert pending state; WSL restart interrupted the experiment before firing and recovery could be verified |
| Module 6.11 | Grafana dashboard API verified; 7 provisioned panels confirmed |
| 2026-12-01 / Module 7.4.3 | Separated API and PostgreSQL Compose configuration using `.env.api` and `.env.docker` |
| 2026-12-01 / Module 7.4.3 | Verified API container receives `DATABASE_URL` and PostgreSQL container does not |
| 2026-12-01 / Module 7.4.3 | Verified API-to-PostgreSQL connectivity using SQLAlchemy `SELECT 1` |
| 2026-12-01 / Module 7.4.3 | Verified API health endpoint returned HTTP 200 after configuration changes |
| 2026-12-01 / Module 7.4.3 | Verified real environment files are excluded from Git and Docker build context; `.env.example` is allowed by Git |
| 2026-12-01 / Module 7.4.3 | Updated README environment instructions and added placeholder-only `.env.example` |
| 2026-12-01 / Module 7.4.3 | Drafted ADR-003 security design; AWS secrets, TLS, firewall and IAM implementation remain pending |
| 2026-12-02 / Module 7.4.1 | Accepted and documented the initial single-EC2 Docker Compose deployment architecture in ADR-004; no AWS compute provisioned |
| 2026-12-02 / Module 7.4.2 | Accepted and documented network and access boundaries in ADR-005; no AWS security-group rules changed |
| 2026-12-02 / Module 7.4.2 | Documented AWS deployment network segmentation, Session Manager access, persistent storage, encryption, and backup requirements; not implemented |
| 2026-12-02 / Module 7.4.3 | Aligned ADR-003 security design with ADR-004 and ADR-005; AWS security implementation remains pending |
| 2026-12-03 / Module 7.4.3 | Refined ADR-003, ADR-004, and ADR-005 to distinguish EC2 host IAM identity from Docker Compose containers and document IMDSv2 and metadata-access restrictions; not implemented |
| 2026-12-03 / Module 7.4.3 | Aligned HTTPS design wording across ADR-004 and ADR-005 to allow a public DNS name or supported IP-address certificate strategy; issuance and renewal validation remain pending |
| 2026-12-03 / Module 7.4.3 | Documented application-container execution restrictions across ADR-003, ADR-004, and ADR-005, including privileged mode, host namespaces, Linux capabilities, and Docker socket access; not implemented |
| 2026-12-03 / Module 7.4.3 | Kept reverse-proxy selection open and made Caddy-specific certificate, storage, and renewal requirements conditional; equivalent safeguards required for any selected proxy; not implemented |
| 2026-12-03 / Module 7.4.3 | Approved and marked ADR-003 Accepted as the baseline security design; deployment-dependent implementation, secrets/KMS selection, exact IAM policies, egress rules, and certificate validation remain pending |
| 2026-12-03 / Module 7.4.3 | Completed and committed the accepted baseline security design and ADR-003/004/005 in `fb72c9a`; AWS deployment and security controls remain pending |
| 2026-12-06 / Module 7.4.4 | Reviewed deployment requirements for compute, operating system, storage, networking, IAM/SSM, secrets/KMS, proxy/TLS, monitoring, backup/recovery, and outbound dependencies; documentation only |
| 2026-12-06 / Module 7.4.4 | Recorded local WSL2, filesystem, Docker volume, build-cache, container resource, and Grafana plugin observations; not AWS sizing evidence |
| 2026-12-06 / Module 7.4.4 | No Terraform, Compose, AWS infrastructure, or security-group changes; no AWS resources provisioned and no AWS expenditure incurred |
| 2026-12-13 / Baseline | Created branch `finish-by-dec25`; committed previously uncommitted documentation (`04ddbd9`) and the Dockerfile/`.dockerignore` hardening (`b57d6cb`); nothing pushed to GitHub, so all work since `22de48e` exists locally only |
| 2026-12-13 / Baseline | Re-ran pytest (Python 3.12.3, pytest 9.2.0): 18 passed in 4.90 s; coverage 99.29% (140 of 141 statements) against the 90% gate; only uncovered line is the missing-`DATABASE_URL` error branch in `connection.py`; supersedes the earlier 99.26% figure as the current verified value |
| 2026-12-13 / Baseline | Local pytest connects through `DATABASE_URL` in `.env`, which points to `localhost:5432`; a native PostgreSQL 16 server running in WSL listens there, not the Compose `db` container (no host port published). The suite uses database `reliantops_test_db` (the test fixture swaps the database name), not `reliantops_db`; CI uses a Postgres service container |
| 2026-12-13 / Baseline | `docker compose --env-file .env.docker config --quiet` succeeded; `promtool check rules` reported 3 rules valid; `promtool test rules` passed using `prom/prometheus:latest` (unpinned; version not recorded for this check). This is rule-logic validation on synthetic data, not live lifecycle evidence |
| 2026-12-13 / Baseline | Added a non-root `appuser` (uid 999) to the API Dockerfile and excluded Terraform state, plan and variable files from the build context. Verified in a standalone container on the Compose network using `.env.api`: `/health` and `/health/database` returned HTTP 200 and the process ran as uid 999. Limitations: the running Compose `api` container was not rebuilt and still uses the earlier image; single functional check, no load or performance measurement |
| 2026-12-13 / Baseline | Temporary container `alert-test-prometheus-2` exited with code 255. Its logs show TSDB compaction failing with `no space left on device`, consistent with its 128 MB tmpfs data directory filling up; the cause of the exit itself was not proven (WSL restart suspected, as in the 2026-12-11 entry). The main stack was not affected |
| 2026-12-13 / Baseline | Docker build failed on the credential helper (`desktop.exe`, exit code 1); cause not determined. Worked around with a temporary Docker config for individual commands; `~/.docker/config.json` was not modified |
| 2026-12-14 / Baseline | After a WSL/Docker restart, `reliantops-prometheus-1` exited with code 127; Docker reported an OCI bind-mount error on `/etc/prometheus/alert_rules.yml` ("not a directory"), while both host files existed as regular files. Recovered with `docker compose up -d --no-deps --force-recreate prometheus`; the named volume was retained and no other service was recreated. Verified: container running, readiness HTTP 200, `reliantops-api` target up, 3 rules loaded and inactive. Second occurrence of the failure type first recorded on 2026-12-11; cause not proven; continuity of historical TSDB data not verified |
| 2026-12-14 / Baseline | Tool inventory: `kubectl` and Terraform v1.17.2 installed; `kind`, `helm`, `ansible`, `trivy` and `minikube` not installed. `kubectl` version not recorded |
| 2026-12-14 / Baseline | Host resources: Windows RAM about 7.8 GiB; WSL limit 3.7 GiB (default, no `.wslconfig`), 4 CPUs, 1 GiB swap. A local single-node Kubernetes cluster is planned only with the Compose stack stopped; this is a planning estimate, not a measurement |
| 2026-12-14 / Module 7.4.3 review | Confirmed the implemented secrets approach is the local environment-file separation in ADR-003; `compose.yaml` and application code contain no Compose secrets or `*_FILE` support; AWS secrets service remains unselected |
| 2026-12-14 / Module 5 review | Terraform dev environment defines a VPC, public subnet, internet gateway, public route table and association, security group, and one egress rule (region `eu-north-1`; no remote backend found, so state is presumed local). `terraform.tfstate` (dated 2026-11-23) and `reliantops-dev.tfplan` exist locally, are ignored by `.gitignore`, are not tracked, and do not appear in Git history. No `terraform plan` or `apply` was run; the live state of these AWS resources was not verified |
| 2026-12-14 / Lab | Built an isolated alert-experiment lab (`lab/alert-experiments/`, commit `16ea760`) that mounts the real rules read-only and wraps the unchanged app with test-only fault routes; confirmed one request to each fault route produces the metrics the rules read. An early 5xx attempt was stopped by the operator during the control phase; partial files kept untracked and excluded |
| 2026-12-19 / Baseline | After a WSL restart (uptime 4 minutes), `reliantops-prometheus-1` exited with code 127 with the same bind-mount error as on 2026-12-11 and 2026-12-14 (third occurrence). Recovered with `docker compose up -d --no-deps --force-recreate prometheus`; readiness HTTP 200, target up, all three rules `inactive` and healthy (briefly `unknown` immediately after start). Cause not proven; mounting the whole `monitoring/` folder is proposed but not applied |
| 2026-12-19 / Lab | High-5xx alert lifecycle observed live in the lab: `pending` after 29 s, `firing` after 5 min 30 s, `inactive` 4 min 39 s after faults stopped (959 fault requests at about 2/s; single run, about ±20 s resolution). Results in commit `08569d5` |
| 2026-12-19 / Lab | High-latency alert lifecycle observed live in the lab: `pending` after 59 s, `firing` after 5 min 59 s, `inactive` 3 min 43 s after faults stopped (320 slow requests at about 0.67/s; single run, about ±20 s resolution). Results in commit `ff5e232`. Neither run is a production MTTD or MTTR |
| 2026-12-22 / Baseline | After a WSL restart (uptime 2 minutes), `reliantops-prometheus-1` exited with code 127 with the same bind-mount error as on 2026-12-11, 2026-12-14 and 2026-12-19 (fourth occurrence). Recovered with `docker compose up -d --no-deps --force-recreate prometheus`; readiness HTTP 200, target up, three rules `inactive` and healthy. Cause not proven |
| 2026-12-22 / Hardening | Changed the Prometheus service in `compose.yaml` to mount the whole `monitoring/` folder read-only instead of two single files (commit `fa37f78`; backup kept outside the repo). Verified after recreation: Compose config valid, the container contains the three expected files, readiness HTTP 200, target up, three rules `inactive` and healthy |
| 2026-12-22 / Restart test | After a deliberate `wsl --shutdown`, Prometheus started automatically with no mount error and loaded its configuration (one cycle only; the four earlier failures used single-file mounts). Separately, host ports 8000 and 9090 reset connections while 3000 answered, although Prometheus scraped the API over the Docker network. Recovered with `docker compose up -d --no-deps --force-recreate api prometheus`; all four endpoints returned HTTP 200 afterwards and no alert fired. Port-forwarding cause not proven; unknown whether it occurred after earlier restarts. Prometheus recorded an empty block for the shutdown period, so metrics have a gap there |
| 2026-12-22 / Baseline note | The Compose validation command recorded on 2026-12-13 (`--env-file .env.docker`) fails in a fresh shell because `GRAFANA_ADMIN_PASSWORD` is defined in `.env`; the earlier success probably depended on variables exported in that shell session (not confirmed). The valid check is `docker compose config --quiet`. CI validates with a dummy environment file |
| 2026-12-22 / Security | Pinned Trivy v0.76.2 by digest (`aquasec/trivy@sha256:8f6bb947dbc528902e11f2f5be52f7b519f6a39d5d148f41166f2040499768fb`, created 2026-11-05) instead of `latest`, after the March 2026 compromise of Trivy releases and GitHub Action tags. Scans export images with `docker save` and do not mount the Docker socket. Vulnerability database updated 2026-12-22 07:12 UTC; check bundle digest `sha256:b591e9190cff4aa4e385b1a25bccfd9ecf178d3c77fd194e1410b7ce7e1df058` |
| 2026-12-22 / Security | Image scan (HIGH and CRITICAL only) of `reliantops-api:0.1` and `reliantops-api:nonroot-check`: identical results, configured user `appuser`, 0 critical and 64 high, all in the Debian 13.8 base layer (52 affected with no fix, 11 with a fixed version available, 1 fix deferred); 0 findings in the Python packages; no secrets; no high or critical misconfigurations. Counts change daily with the database; no reachability analysis was done |
| 2026-12-22 / Security | Refresh test: the current `python:3.12-slim` (digest `sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14`, created 2026-12-19) scanned alone shows 53 high, none fixable. A test image built from the unchanged Dockerfile (`reliantops-api:refresh-test`) showed the same 53 and user `appuser`, but a rebuild also changed 7 Python packages (fastapi 0.166.0 to 0.168.4, starlette 1.10.0 to 1.11.2, uvicorn 0.56.0 to 0.58.0, prometheus_client 0.26.0 to 0.27.0, prometheus-fastapi-instrumentator 8.1.0 to 8.1.1, idna 3.21 to 3.22, opentelemetry-api 1.46.1 to 1.46.2), which suggests the dependencies are not pinned exactly. In a standalone container on a spare port the test image returned HTTP 200 on both health endpoints, 503 and about 1.5 s on the lab fault routes, with unchanged metric labels (`status` 2xx and 5xx, `le` buckets 0.1, 0.5, 1.0 and +Inf). Not adopted; the alert lifecycle experiments were not re-run on the newer library versions |
| 2026-12-22 / Correction | The 2026-12-13 statements that the running Compose API container was not rebuilt and still used an earlier image were not verified and are superseded: the running `reliantops-api-1` reports uid 999, and the tags `reliantops-api:0.1` and `reliantops-api:nonroot-check` carry the same creation timestamp (2026-12-09T17:10:58Z) and identical scan results. The non-root user was already in the running stack |
| 2026-12-22 / Security | Repository scan with Trivy 0.76.2 of the 63 tracked files at the last commit (MEDIUM and above; no Git history scan): 0 secrets; no dependency findings reported (the scan may not parse `pyproject.toml`, so the image scan is the evidence for Python packages); 2 Terraform misconfigurations: `AWS-0104` (critical) unrestricted egress in `security_group.tf` line 18, and `AWS-0178` (medium) VPC flow logs not enabled in `main.tf`. Not changed: the egress policy review is pending in ADR-003 and ADR-005, no instance uses the security group, and flow logs generally incur charges that conflict with the zero-cost budget. No `terraform plan` or `apply` was run |
| 2026-12-22 / Security | Scan reports are stored outside the repository (`~/trivy-*-2026-12-22.json` and `.txt`); history-wide secret scanning with gitleaks is still pending before any publication |
| 2026-12-23 / Baseline | Test suite re-run in a fresh virtual environment using the versions pinned in `constraints.txt` (fastapi 0.168.4, starlette 1.11.2, uvicorn 0.58.0, prometheus_client 0.27.0, prometheus-fastapi-instrumentator 8.1.1): 18 passed, coverage 99.29 percent (140 of 141 statements) against the 90 percent gate; Python 3.12.3, pytest 9.2.0. The 2026-12-13 run of the same 18 tests used older local library versions (fastapi 0.162.4, uvicorn 0.54.0) and gave the same coverage figure |
| 2026-12-23 / Reproducibility | Added `constraints.txt` (33 packages taken from the tested environment) and pinned the base image `python:3.12-slim` by digest (`sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14`, as built 2026-12-19) in the `Dockerfile` (commit `2a87705`), which addresses the unpinned dependencies noted in the 2026-12-22 refresh test. The built image installs 23 packages, all identical to the pins. Image scan (HIGH and CRITICAL only, database of 2026-12-22): 0 critical, 53 high, none with a fix available, 0 secrets, no misconfigurations, configured user `appuser`. A standalone container returned HTTP 200 on both health endpoints, 503 and about 1.5 s on the lab fault routes, with unchanged metric labels. Adopted as `reliantops-api:0.1` (previous image kept as `0.1-prev`); only the API container was recreated. Afterwards: uid 999, Prometheus target up, three rules `inactive` and healthy, ports 8000, 9090 and 3000 all HTTP 200. The alert lifecycle experiments were not re-run on the newer library versions; scan counts are a dated snapshot, not a statement that the image is secure |
| 2026-12-23 / CI | Draft pull request #1 (`finish-by-dec25` into `main`; not merged) gave the first CI run on these changes (run 51267295301). It failed at the Compose validation step: `.env.api` not found, because `compose.yaml` makes the API service read that untracked file and the step created only a dummy `.env.docker`. The failure stopped the job before the image build, promtool and Trivy steps. Why earlier runs passed is probably that `.env.api` was added to Compose later (not verified) |
| 2026-12-23 / CI | Fix in commit `cff500e` makes the step create a dummy `.env.api` (with a refuse-to-overwrite guard and cleanup) and was simulated locally before pushing. Run 51267922181 on that commit succeeded in 1 m 32 s with every step green: install with `constraints.txt`, tests, Compose validation, image build, promtool `check rules` and `test rules` from a digest-pinned Prometheus image, and a Trivy scan using the digest-pinned scanner that fails on HIGH or CRITICAL findings with an available fix (0 found). Commit `b493d3a` also pinned `actions/checkout` and `actions/setup-python` by full commit SHA. One run, not a trend. The gate says nothing about the 53 high findings that have no fix yet. Not yet done: Terraform checks in CI, version pins for the Prometheus and Grafana images in `compose.yaml` |
| 2026-12-23 / Baseline note | After another WSL restart (uptime 19 minutes when checked) no recovery was needed: all containers were up and ports 8000, 9090 and 3000 returned HTTP 200. This is the second restart in a row without the Prometheus mount error since the folder mount (commit `fa37f78`); two restarts are not proof that the problem is gone |
| 2026-12-23 / Lab | Repeated both live alert lifecycle experiments in the isolated lab on the pinned image `reliantops-api:0.1` (fastapi 0.168.4, starlette 1.11.2, uvicorn 0.58.0, prometheus_client 0.27.0, prometheus-fastapi-instrumentator 8.1.1, uid 999), with the same scripts and parameters as 2026-12-19. The lab `compose.yaml` had used `reliantops-api:nonroot-check` and was changed to `0.1`; the change and the four result files are in commit `fb7a61a`. High-5xx: `pending` after 33 s, `firing` after 5 min 33 s, `inactive` 4 min 47 s after faults stopped (960 fault requests). High-latency: `pending` after 64 s, `firing` after 6 min 4 s, `inactive` 3 min 48 s after faults stopped (320 slow requests). Every figure is within 8 s of the matching 2026-12-19 figure, inside the resolution of about 20 s. Details in section 13.5 |
| 2026-12-23 / Lab limits | One run per alert on this image; two runs per alert are not a statistical sample. The package versions of the image used on 2026-12-19 were not recorded, so the comparison shows consistent behaviour, not a version-by-version difference. `ReliantOpsAPIDown` was not re-run. Isolated lab, synthetic traffic, no Alertmanager, not MTTD or MTTR; recovery time depends on the healthy traffic sent afterwards. This resolves, for the two rules above, the caveat in the 2026-12-23 reproducibility row that the alert lifecycles were not re-run on the newer library versions |
| 2026-12-23 / Backup and restore | Backed up the real Compose database `reliantops_db` (PostgreSQL 16.16; 2 tables, 7.7 MB; `services` 0 rows; `alembic_version` revision `3fab77afbf8b`) with `pg_dump` in custom format run inside the database container: 4,221 bytes in 0.79 s. Roles saved separately without password hashes (540 bytes; the word password does not occur in the file). Restored into a new throwaway PostgreSQL 16 container started from the same image (id `sha256:3950ad7c3148ca2175ef1b6c36c9efbf78957ae8fbe8b3a5d7c35af50500382f`; no network, no volume): 0.8 s including role creation and `createdb`. Tables, owner, migration revision and row counts matched; schema-only dumps of source and restored copy were identical (108 lines each, with the random `\restrict` token lines filtered out); the `services_id_seq` state (5, already used) carried over. A sequence value of 5 with 0 rows means rows were inserted and deleted at some earlier point; the cause is unknown. The real database was only read |
| 2026-12-23 / Backup and restore | Data round trip: the real `services` table is empty, so 10,000 synthetic rows were inserted into the throwaway copy only (2,000 NULL descriptions, 8,000 rows with non-ASCII text, fixed timestamps). An MD5 checksum over every column of every row, ordered by id, was `68556bbaf99e4b2a02cfb4ec6eeef723`. Backed up that copy (267,586 bytes, 0.36 s) and restored it into a second fresh container (0.91 s): row count, checksum, NULL and non-ASCII counts and the sequence state (10005, used) all matched. My first sequence comparison reported a failure only because a boolean converted to text reads `true` and not `t`; a direct comparison showed identical state. The real database still had 0 service rows afterwards |
| 2026-12-23 / Backup and restore | Added `scripts/backup-postgres.sh`, `scripts/restore-check.sh` and `docs/runbooks/backup-restore.md` (commit `29799ec`). The backup script writes to partial files, checks that the dump can be listed and that the roles file holds no password text, then renames them. First run of both scripts on the real database: backup 1.26 s (dump 4,221 bytes), restore check 0.77 s with `alembic_version` 1 row, `services` 0 rows and revision `3fab77afbf8b`; the script removed its own throwaway container. Two backups of identical data have different SHA-256 values because the dump header carries a timestamp, so a checksum shows file integrity only. Syntax checked with `bash -n`; `shellcheck` was not installed and was not run |
| 2026-12-23 / Backup and restore limits | One run on a small local database; not a recovery time or recovery point objective. Restoring into the live Compose volume, and the API reconnecting afterwards, were not tested. Backups are manual: no schedule, retention policy or off-machine copy. Large databases, concurrent writes during a backup and a corrupted dump were not tested. Backups are stored in `~/backups` outside the repository and contain data |
| 2026-12-24 / Baseline note | WSL had restarted about 10 minutes before the session (uptime 10 minutes): all four containers were up, ports 8000, 9090 and 3000 returned HTTP 200 and no Prometheus recovery was needed. This is the third restart in a row without the mount error since the folder mount (commit `fa37f78`); three restarts are not proof that the problem is gone |
| 2026-12-24 / Ansible | Installed `ansible-core` 2.21.7 in a dedicated virtual environment (`~/venvs/ansible`, 60 MB, outside the repository; Python 3.12.3) with nine packages pinned in `ansible/requirements.txt` (cffi 2.1.1, cryptography 51.0.1, Jinja2 3.1.6, MarkupSafe 3.0.4, packaging 26.4, pycparser 3.12, PyYAML 6.0.5, resolvelib 1.2.1 and ansible-core itself). A `CryptographyDeprecationWarning` about DSA, raised in Ansible's own SSH-agent code (not used here), prints at the start of every run. There is no `ansible.cfg`, because Ansible ignores a config file in a world-writable folder and every folder on the Windows-mounted drive looks world-writable from WSL |
| 2026-12-24 / Ansible | Playbook `ansible/node-baseline.yml` (commit `6d27c59`) against one local target through a local connection (no sudo, SSH or AWS). It manages four directories (mode 0750), a settings file written from a template with non-secret settings only (mode 0640), a health check script (mode 0750) and one read-only check that the API answers. First run: `ok=4 changed=3 failed=0` in 6.42 s, and the script then reported OK for the API, the database, Prometheus and Grafana. Second run: `ok=4 changed=0 failed=0` in 6.26 s, and the modification times of the two managed files were identical before and after, to the nanosecond |
| 2026-12-24 / Ansible | Drift test: the timeout in the settings file was changed by hand from 5 to 1 and the script mode from 0750 to 0777. A dry run (`--check --diff`) reported both with the exact differences and `changed=2`, and the files were still drifted afterwards. The repair run reported `changed=2` and restored both; a final run reported `changed=0`. Syntax checked with `--syntax-check`; `ansible-lint` was not run |
| 2026-12-24 / Ansible limits | One local node and user-level files only, two single runs of each kind. Remote hosts, SSH, several nodes, roles, privilege escalation and Ansible Vault were not tested, and this is not a production server baseline. Run times include a small read-only HTTP request to the API |
| 2026-12-24 / Kubernetes tools | Installed `kind` v0.33.0 and `helm` v4.3.3 after the downloads matched their published SHA-256 checksums (this shows the files are intact; it is not an independent check of the publisher). `kubectl` is v1.36.1. Node image pinned as `kindest/node:v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed`, chosen to match the `kubectl` minor version |
| 2026-12-24 / Kubernetes cluster | Compose stack stopped first (four containers, all exit code 0): WSL memory in use fell from 1.1 GiB to 753 MiB. A single-node `kind` cluster was created in 56.6 s after a 42.6 s node image download; the node was Ready, 9 system pods were Running, and 1.2 GiB was in use |
| 2026-12-24 / Docker storage move | Free space on C: fell to 9.1 GiB after the cluster was created, so the Docker Desktop disk was moved to D: after a database backup and a full copy with an identical SHA-256. Free space on C: rose to 22 GiB, the five earlier volumes were still present, and the Compose database row counts were unchanged (`services` 0, `alembic_version` 1). Both drives are partitions of the same physical SSD, so this is not protection against a drive failure |
| 2026-12-24 / Kubernetes deployment | Manifests in `infrastructure/kubernetes/` (commit `cdb4f0e`). The API image in the cluster had the same digest as the pinned `reliantops-api:0.1` (`sha256:12b3f7663f7d3985ffc632b69867a16804ab06c4d7c933713ee9137615d5085c`); PostgreSQL 16 was pinned by digest. PostgreSQL was ready in 15 s, the Alembic migration Job completed in 10 s (version `3fab77afbf8b`) and the API was ready in 7 s. `/health` and `/health/database` returned HTTP 200 through a port-forward. Containers run as uid 999 in a namespace that enforces the `restricted` Pod Security Standard. Memory in use went from 1,286 to 1,357 MiB |
| 2026-12-24 / Kubernetes failure test | With the lab database scaled to 0, the API pod became not ready after 33 s and the Service had no ready endpoint. After a further 75 s it had 0 restarts and `/health` still returned 200 inside the pod. After the database was scaled back to 1, the API was ready again in 6 s and a marker row was still present. A deleted API pod was replaced by a new ready pod in 11 s |
| 2026-12-24 / Helm | Chart in `infrastructure/helm/reliantops/` (commit `023f879`), `helm lint` with 0 failures, installed in a second namespace. Install completed in 30 s (revision 1) and the migration hook created the tables. An upgrade from 1 to 2 API replicas completed in 15 s (revision 2): 2/2 replicas ready, the hook ran again with no migration to apply, a marker row was still present, the database pod was not replaced, and both health checks returned 200. Memory in use went from 1,419 to 1,583 MiB with both deployments running |
| 2026-12-24 / Kubernetes and Helm limits | One local single-node `kind` cluster, single runs, lab databases holding only marker rows, and images loaded beforehand, so deployment times exclude downloads. Memory figures are for the whole WSL VM. The upgrade changed only the replica count. Helm rollback, an application version upgrade, several nodes, node failure, an application crash, ingress, TLS, autoscaling, cluster monitoring and a backup of the cluster databases were not tested. The Secrets hold generated lab passwords; encryption at rest was not configured. Downtime during pod replacement was not measured. Not production evidence |
| 2026-12-24 / Incident summary | Read-only script `scripts/incident_summary.py` (commit `5741da4`, standard Python library only) that combines the alert history and request metrics from Prometheus, the API container logs and current health checks into one text report with rule-based suggestions. 11 tests use fake data; the CI run on that commit passed with 29 tests. The 99.29% coverage figure covers the `reliantops` package only, not this script. On the healthy Compose stack it reported no alerts, no 5xx responses and both health checks at 200 |
| 2026-12-24 / Incident summary check | Run against the retained data of the two lab alerts of 2026-12-23 (section 13.5). 5xx report: `pending` from 07:10:30, `firing` from 07:15:30, last seen 07:22:30, 960 5xx log lines, endpoint `/lab/5xx`. Latency report: `pending` from 07:37:45, `firing` from 07:42:45, last seen 07:48:15, no 5xx log lines, endpoint `/lab/slow`. Start times are within 6 s of the separate alert logger, and the log request totals (1,780 and 1,020) equal the traffic script totals. Reports: `lab/alert-experiments/results/5xx-run2-incident-summary.txt` and `latency-run2-incident-summary.txt` |
| 2026-12-24 / Incident summary limits | Fixed rules, not AI: it points to where to look first and does not confirm a cause. Checked against two past synthetic lab alerts with one faulty endpoint each; it was not run while an alert was firing, the `ReliantOpsAPIDown` suggestion was not tested, and database errors were tested only with made-up log lines. Alert times have a resolution of 15 s, and the API logs do not record request duration. It must be started by hand. No reduction in investigation time was measured, and there is no MTTD or MTTR figure |
| 2026-12-25 / Image pins | Prometheus 3.16.0, Grafana 13.3.2 and PostgreSQL 16.16 pinned by version and digest instead of `latest` and `16` in the main and lab Compose files, the CI workflow and `scripts/restore-check.sh` (commit `cd8c1d9`). The pins are the images already in use, so no version changed. The Docker Hub tag `postgres:16.16` pointed to a different digest that day, which is why the digest is pinned as well. After a backup, the three containers were recreated: all four health checks returned 200, database row counts and an earlier Prometheus sample were unchanged, 3 alert rules were loaded, and the Grafana dashboard was checked by eye |
| 2026-12-25 / CI checks | Added Terraform `fmt -check`, `init -backend=false` and `validate` (v1.17.2) and `helm lint` (v4.3.3) to CI, with both downloads checked against their published SHA-256 (commit `658372c`). The pull request run passed in 2 min 5 s with 29 tests. Run locally, `helm lint` failed on a deliberately broken chart copy (exit code 1) and `terraform fmt -check` failed on an untidy file (exit code 3) |
| 2026-12-25 / Rebuild check | The API image was built without cache from a clean local clone of commit `658372c`, containing no untracked or `.env` files, in 34 s. Python version, user id and installed package versions were identical to the running `reliantops-api:0.1`. Started with a fake database address, it returned 200 on `/health` and `/metrics` and 503 on `/health/database`, as intended |
| 2026-12-25 / Pins, CI and rebuild limits | The rebuild covered the API image only, not the whole stack or its data, and used a local clone rather than a download from GitHub; the images were not compared byte for byte. `terraform validate` checks the code only: no plan or apply was run and AWS was not contacted. `helm lint` does not deploy the chart, and the plain Kubernetes manifests are not checked in CI. CI has no delivery step |
| 2026-12-25 / Operations documents | Added `docs/architecture.md` with two diagrams, one runbook for each of the three alerts and `docs/troubleshooting.md` (commit `ddd8c0a`). The incident summary script now names the matching runbook; its tests went from 11 to 15 and passed locally |
| 2026-12-25 / API-down drill | The Compose API was stopped on purpose. `ReliantOpsAPIDown` was `pending` after 21 s and `firing` after 83 s. The incident summary script, run while the alert was firing, reported the alert, no answer from the API and the container as exited. After the runbook fix, `/health/database` returned 200 in 3 s and the alert was inactive in 28 s. The drill exposed a wrong hint (PostgreSQL named although only the API was down), corrected and covered by a test in commit `ddd8c0a`. Files: `lab/alert-experiments/results/api-down-drill-timeline.txt` and `api-down-drill-incident-summary.txt` |
| 2026-12-25 / Drill and runbook limits | One planned drill with a known cause and a clean stop; the commands were run by a script, not by a person working under pressure. Alert states were read every 5 s. Only the row for a stopped API in the API-down runbook was exercised; the other rows and the two other runbooks have not been used during a live alert. No MTTD or MTTR figure |
| 2026-12-25 / README and quick start | README rewritten with two screenshots, and `scripts/create-local-env.sh` added (commit `73c8d2b`). The setup steps were followed in a clean clone with its own project name and new volumes: settings created with random passwords, stack started, `services` table created by the migration, one service added and listed, Grafana login accepted and the dashboard found. The stack answered 15 s after starting, and the service was still there after `docker compose down` and `up`. Limits: one run on the same laptop, using the existing API image instead of `--build`; the `git clone` from GitHub was not part of it. The screenshots show synthetic traffic and a planned outage |
| 2026-12-25 / Publication review | gitleaks v8.30.1 (download checked against its published SHA-256) scanned all 59 commits on all branches: 0 findings. The scanner first found a planted fake token, which shows that it was working. A search of file names in the history found no environment, key, dump or Terraform state files except the placeholder `.env.example`, and no standalone 12-digit number that could be an AWS account ID. An MIT license was added, internal working notes were removed and AWS resource IDs were hidden in this file; the earlier versions remain in the Git history. One tool on one date is not a guarantee |
| Ongoing | Add verified metrics, evidence and limitations as the project progresses |

## 10. Update Policy

At the completion of each module or meaningful experiment:

1. Record what was implemented.
2. Record what was actually verified.
3. Capture measurements and evidence.
4. Record failures, limitations and inconclusive outcomes.
5. Update the current results in section 8.
6. Update the README only with verified, relevant portfolio information.
7. Identify future improvement ideas separately from completed work.

This tracker is a living document and will evolve with ReliantOps.

## 11. Module 7.4.5 — AWS Deployment Readiness Gap Assessment

**Assessment date:** 2026-12-09
**Scope:** Read-only review of the local application, Docker Compose configuration,
Terraform source/state, and accessible AWS networking configuration.

This assessment compares the accepted deployment requirements with the
implementation and evidence available at the time of review. A design decision
or documented requirement is not treated as an implemented control.

### 11.1 Readiness Summary

| Area | Verified evidence | Assessment |
|---|---|---|
| Application and database | FastAPI application, PostgreSQL, migrations, and Docker Compose services operate locally | Implemented locally; AWS deployment pending |
| API container identity | Image configured as `appuser`; runtime UID/GID 999 verified; health endpoint and database connectivity succeeded | Non-root execution verified; further container hardening pending |
| Automated tests | Latest observed run: 18 tests passed, 99.29% coverage | Local test evidence; revalidate before external claims |
| Terraform networking | Seven networking resources tracked in Terraform state | Network foundation implemented; deployment infrastructure incomplete |
| VPC and subnet | ReliantOps VPC `10.20.0.0/16`; subnet `10.20.1.0/24` in `eu-north-1a` | Existing AWS resources verified |
| Internet gateway and route | Internet gateway attached; public route table associated with subnet and has an active default route to the gateway | Network path configured; instance-level connectivity not verified |
| Security group | No inbound rules; unrestricted IPv4 egress rule | Inbound access is currently closed at this security group; least-privilege egress remains a gap |
| Network ACL | Default network ACL allows all inbound and outbound traffic before its default deny rule | Permissive; subnet-level filtering is not hardened |
| EC2 compute and EBS | No EC2, EBS, or instance-profile resources in the inspected Terraform state/source | Not defined in the inspected Terraform deployment configuration; AWS inventory is incomplete |
| IAM and Systems Manager | Required deployment permissions and instance access configuration not verified | Pending |
| Secrets and KMS | Local environment-file configuration exists; AWS secret-delivery and KMS design remains unselected | AWS implementation pending |
| Reverse proxy and TLS | No deployed reverse proxy or public TLS configuration verified | Pending |
| Monitoring | Prometheus/Grafana and API alerts work locally; dashboard has seven panels | Partial; host, container, disk, and database monitoring gaps remain |
| Backup and recovery | PostgreSQL custom-format dump restored successfully into a temporary test database | Logical backup/restore test passed; automation and off-host recovery remain pending |
| Cost and deployment decision | No itemized deployment cost review completed in this checkpoint | Deferred to Module 7.4.6 |

### 11.2 AWS Network Evidence

The following ReliantOps network resources were observed in `eu-north-1`:

- VPC: `vpc-(ID hidden)`, CIDR `10.20.0.0/16`.
- Subnet: `subnet-(ID hidden)`, CIDR `10.20.1.0/24`,
  availability zone `eu-north-1a`.
- Internet gateway: `igw-(ID hidden)`, attached to the ReliantOps VPC.
- Route table: `rtb-(ID hidden)`, associated with the subnet,
  with an active `0.0.0.0/0` route to the internet gateway.
- VPC DNS support and DNS hostnames are enabled.
- The subnet has `MapPublicIpOnLaunch=false`.
- The ReliantOps security group has no inbound rules and permits all
  IPv4 egress.
- The associated default network ACL permits all inbound and outbound
  traffic in its allow rules.

The route table and internet gateway do not, by themselves, establish that
a future instance will have working internet connectivity. Public IPv4
assignment, host configuration, security controls, and outbound connectivity
still require implementation and testing.

### 11.3 Terraform and AWS Inventory Limitations

The inspected Terraform state contains seven resources, all related to
networking: VPC, subnet, internet gateway, route table, route-table
association, security group, and security-group egress rule.

A search of the inspected development Terraform source found no definitions
for EC2 instances, EBS volumes, IAM instance profiles, instance metadata
options, public-IP association, or user data.

This describes the inspected Terraform state and source only. It does not
prove that no separately created AWS resources exist.

The following AWS inventory or configuration checks were denied by the
current IAM identity:

- `ec2:DescribeInstances`
- `ec2:DescribeVolumes`
- `ssm:DescribeInstanceInformation`
- `ec2:DescribeAddresses`
- `iam:GetUser`
- `ec2:GetEbsEncryptionByDefault`
- `ssm:GetServiceSetting`

Consequently, EC2 instance inventory, EBS volume inventory, Elastic IP
inventory, SSM managed-instance status, EBS encryption-by-default status,
and the SSM activation-tier setting remain unverified. These are access
limitations, not evidence that the corresponding resources or settings
are absent or disabled.

### 11.4 Local Application and Container Evidence

The API image was rebuilt after adding a non-root application user.
The image configuration reported `appuser`, and a temporary test container
reported UID/GID 999. The temporary container started successfully,
returned a healthy `/health` response, and connected to PostgreSQL using
the configured application database connection.

The existing Compose API service was not replaced during this test.

The current Compose configuration retains useful local safeguards:
loopback-only host bindings for the API, Prometheus, and Grafana; no
published PostgreSQL host port; named data volumes; health checks for
the API and database; read-only mounts for monitoring and dashboard
configuration; and restart policies.

Remaining container and deployment gaps include:

- No explicit read-only container root filesystem.
- No explicit capability dropping or additional security options.
- No CPU, memory, or PID resource limits.
- No explicit Compose network segmentation for the planned service boundaries.
- Mutable image tags remain for Prometheus, Grafana, and PostgreSQL.
- No reverse proxy or TLS termination in the current Compose deployment.

The API non-root test does not establish that every service runs as a
non-root user or that the full deployment has been hardened.

### 11.5 Monitoring and Alerting Gaps

Prometheus and Grafana operate locally. The API-down alert was verified
through a down, pending, firing, and recovery sequence. Alert rules for
high 5xx responses and high latency passed validation and simulation.

The following remain unverified or incomplete:

- Live firing and recovery tests for high-5xx and high-latency conditions.
- Alertmanager configuration and notification delivery.
- Host CPU, memory, filesystem, and disk-capacity monitoring.
- Container resource monitoring.
- PostgreSQL health, performance, and capacity monitoring.
- Production alert thresholds and measured detection/recovery objectives.

The existing dashboard and alert evidence should be described as local
application monitoring, not complete infrastructure observability.

### 11.6 Backup and Restore Evidence

A PostgreSQL custom-format dump was created from the local database.
`pg_restore --list` successfully read the archive. The archive was restored
into a separately created temporary database, and the restored database
contained the expected migration record and matched the original database's
observed service-row count. The temporary restore-test database was then
dropped.

This verifies one logical backup-and-restore exercise. It does not verify
scheduled backups, retention, off-host storage, encrypted backup handling,
automated restore procedures, point-in-time recovery, or recovery objectives.
The test dump remains a local temporary artifact and is not an off-site backup.

### 11.7 Outstanding Readiness Gaps

Before a deployment decision, the following require resolution or explicit
acceptance:

1. Confirm the intended EC2 instance, operating system, EBS layout, sizing,
   encryption, and public IPv4 approach.
2. Verify EC2, EBS, and SSM inventory with appropriately scoped read-only
   permissions; resolve the current inventory visibility limitations.
3. Define and validate the minimum host IAM permissions, instance profile,
   Systems Manager access, and outbound HTTPS requirements.
4. Select and configure the AWS secret-delivery service and KMS approach;
   validate root-protected host files and file-backed Compose secrets.
5. Implement and test the reverse proxy, public HTTPS, certificate issuance,
   renewal, and private-key protection.
6. Harden security-group egress and evaluate whether additional network ACL
   restrictions are appropriate.
7. Implement the planned Compose network boundaries and remaining container
   hardening controls.
8. Pin image versions and define a controlled image-update process.
9. Extend infrastructure, container, database, and disk monitoring; validate
   alert notification delivery.
10. Define automated backup, retention, off-host storage, and restore
    validation procedures.
11. Complete an itemized cost review, including compute, EBS, snapshots,
    public IPv4, data transfer, DNS/domain, and supporting services.

### 11.8 Assessment Conclusion

The local application and monitoring foundation has meaningful verified
evidence, and the existing AWS network foundation is present. However,
deployment-critical compute, storage, IAM/SSM, secrets, TLS, monitoring,
backup automation, and hardening controls are either pending, partial,
or not verifiable with the current access.

**Module 7.4.5 remains an evidence-based gap assessment, not a declaration
of deployment readiness.** The findings were reviewed as part of Module
7.4.6. AWS application deployment remains deferred; an itemized estimate
for a future deployment is still required before reconsideration. No AWS
provisioning or deployment expenditure is authorized by this assessment.


## 12. Module 7.4.6 — Deployment Decision

**Decision date:** 2026-12-10
**Decision:** Remain local; defer AWS application deployment.
**Budget constraint:** ₹0 out-of-pocket.

### 12.1 Decision Evidence

The deployment decision was based on the following evidence reviewed
during this checkpoint:

- The agreed deployment budget is strictly ₹0 out-of-pocket.
- No available AWS credits were identified during the account review.
- EC2 Free Tier eligibility was not verified; no free deployment eligibility
  is assumed.
- AWS inventory visibility remains incomplete because the current IAM user
  lacks permissions for several read-only inventory operations.
- The local application, database, monitoring, and reliability foundation
  remains available for continued development and portfolio demonstration.

### 12.2 AWS Billing Review

The December 2026 Cost Explorer query for December 1–10 returned estimated
usage of:

| Service and usage type | Estimated cost |
|---|---:|
| Secrets Manager API requests | USD 0.00001 |
| S3 cross-region data transfer | USD 0.0000000032 |

The expanded December Bills page displayed USD 0.00 for the reviewed
Secrets Manager, S3, and Data Transfer entries. The December bill was
still pending at the time of review.

These findings do not establish that the usage is recurring, identify
the exact originating resource, or confirm a completed payment.
The displayed bill amount is not treated as a guarantee of zero final cost.

### 12.3 Deployment Decision and Rationale

AWS application deployment is deferred because a deployment cannot be
approved within the current strict zero-out-of-pocket budget without
verified cost eligibility and complete resource visibility.

The existing AWS network foundation and Terraform configuration are
retained as project work. The application will continue to be developed
and validated locally.

No AWS provisioning, resource modification, deletion, or deployment
expenditure was authorized or performed as part of this decision.

### 12.4 Conditions for Reconsidering AWS Deployment

A future deployment decision requires:

1. A revised budget or verified funding that satisfies the
   zero-out-of-pocket constraint.
2. An itemized cost and billing review for the proposed deployment.
3. Sufficient read-only inventory visibility to assess existing AWS
   resources and possible ongoing charges.
4. Closure or explicit acceptance of the outstanding readiness gaps
   documented in Module 7.4.5.
5. A deliberate decision before any provisioning or expenditure.

### 12.5 Checkpoint Conclusion

**Module 7.4.6 is completed as a deployment decision checkpoint.**
The decision is to remain local and defer AWS application deployment.
This is not a declaration that the application is AWS deployment-ready.

Future AWS deployment remains a separate activity requiring a new
readiness and cost review and explicit approval.


## 13. Prometheus Recovery and Interrupted High-5xx Experiment

### 13.1 Original Prometheus Recovery — 2026-12-11

**Incident:** The original `reliantops-prometheus-1` container failed to start
with exit code 127. Docker reported an OCI bind-mount error involving the
Prometheus configuration files under `/etc/prometheus`.

**Investigation evidence:**
- Both host configuration paths existed as regular files.
- The current Compose configuration resolved both bind mounts to the expected
  files under `monitoring/`.
- An independent temporary Docker container successfully mounted and read
  `monitoring/alert_rules.yml`.
- Inspection of the stopped Prometheus container showed a Docker Desktop
  temporary mount reference for `prometheus.yml`, while the alert-rules mount
  referenced the project path directly.
- The precise underlying cause of the stale mount reference was not proven.

**Recovery action:** Recreated only the Prometheus service container using
`docker compose up -d --no-deps --force-recreate prometheus`. The existing
named `prometheus_data` volume was retained; no volume-removal command was
run. API, PostgreSQL, and Grafana were not recreated.

**Post-recovery verification:**

| Check | Observed result |
|---|---|
| Prometheus container | Running |
| Readiness endpoint | HTTP 200 — `Prometheus Server is Ready.` |
| `reliantops-api` scrape target | `up` |
| Target scrape error | None |
| `ReliantOpsAPIDown` rule | Loaded; inactive |
| `ReliantOpsHigh5xxRate` rule | Loaded; inactive |
| `ReliantOpsHighLatency` rule | Loaded; inactive |

This verifies Prometheus startup, readiness, API scraping, and rule loading
after recovery. It does not independently verify the integrity or continuity
of all historical TSDB data after the restart.

### 13.2 Isolated High-5xx Alert Experiment — 2026-12-10 to 2026-12-11

The high-5xx experiment used a separate temporary Docker network
(`alert-test-network`) and temporary API and Prometheus containers. It did not
send test errors to the original ReliantOps API or modify the original
Compose configuration.

**Observed experiment results:**
- Generated 119 actual HTTP 503 responses over 60.1 seconds
  (approximately 1.98 responses per second).
- Temporary API metrics recorded the `/test/5xx` handler with status `5xx`.
- Prometheus evaluated `ReliantOpsHigh5xxRate` and reported it in `pending`
  state.
- The observed alert value was `1e+00` (a 100% error ratio at that observation).
- The alert's pending state was observed live.

**Interruption and limitations:**
- The temporary API and Prometheus containers later exited with code 255
  around the time WSL had restarted. The exact shutdown cause was not proven.
- Their temporary source/configuration directories were empty after the restart.
- A subsequent attempt to start the temporary API failed because its mounted
  source directory no longer contained `main.py`; the container exited with
  code 3.
- Temporary Prometheus data used `tmpfs`, so the previous test's in-memory
  and temporary TSDB state was not retained across the restart.
- The full `pending -> firing -> recovery` lifecycle was not verified.
- Live high-5xx detection and recovery durations were not measured.
- The high-latency live alert lifecycle remains untested.

**Evidence classification:** Partial live validation. The experiment confirms
that generated 5xx traffic can cause the alert to enter `pending`; it does not
confirm that the alert reaches `firing` or returns to inactive after recovery.

### 13.3 Follow-up Actions

1. Rebuild the isolated temporary API and Prometheus configuration files.
2. Validate the temporary API and Prometheus target before generating traffic.
3. Repeat the high-5xx experiment and capture pending, firing, and recovery
   states with timestamps.
4. Test the high-latency alert separately using controlled slow requests.
5. Record detection and recovery durations only after collecting timestamps.

Do not describe either live alert lifecycle as fully validated until all
required states have been observed.

### 13.4 Live High-5xx and High-Latency Alert Lifecycle Experiments — 2026-12-19

**Implementation:** An isolated Compose project (`lab/alert-experiments/`, commit
`16ea760`) runs a lab API and a lab Prometheus 3.16.0 (image
`prom/prometheus:latest`, unpinned; revision e2e28adeee2c5883d000fc82aca6008cfbf7e96d).
The lab API uses the hardened `reliantops-api:nonroot-check` image with a wrapper
(`app/lab_main.py`) that imports the unchanged ReliantOps application and adds
test-only `/lab/5xx` (HTTP 503) and `/lab/slow` (1.5 s delay) routes. The lab
Prometheus mounts the project's `monitoring/` folder read-only, so it evaluates the
real `alert_rules.yml` and `prometheus.yml` (15 s scrape and evaluation interval,
target `api:8000`); its data is on a named volume with 2-day and 500 MB retention
limits. The original stack, application code, Compose file and rules were not
modified. No database is used (placeholder `DATABASE_URL`). `alert_logger.py` polled
the Prometheus rules API every 5 s and recorded state changes with UTC timestamps.
`traffic.py` ran a 120 s healthy control, a 480 s fault phase, then healthy traffic
at about 2 requests/s until the alert cleared.

**Pre-run check (2026-12-14):** One request to each fault route confirmed
`status="5xx"` and a duration above the `le="1.0"` bucket in the lab API's metrics.

**Observed results (UTC; times measured from the start of the fault phase):**

| Measure | High-5xx run | High-latency run |
|---|---|---|
| Fault traffic | 959 requests (about 2.0/s) to `/lab/5xx` | 320 requests (about 0.67/s) to `/lab/slow` |
| Fault phase start | 07:46:43 | 08:12:25 |
| `pending` first logged | 07:47:12 (29 s) | 08:13:24 (59 s) |
| `firing` first logged | 07:52:13 (5 min 30 s) | 08:18:24 (5 min 59 s) |
| Fault phase end | 07:54:44 | 08:20:26 |
| `inactive` first logged | 07:59:23 (4 min 39 s after faults stopped) | 08:24:09 (3 min 43 s after faults stopped) |
| Time in `firing` | 7 min 10 s | 5 min 45 s |
| Other alerts | No state change | No state change |

**Limitations:**
- One run per alert; synthetic constant traffic in an isolated lab; not production.
- Timing resolution about ±20 s (15 s rule evaluation plus 5 s polling).
- Recovery times depend on the healthy traffic sent afterwards (about 2 requests/s in
  both runs) because the rules use a 5-minute rate window; they are not fixed
  properties of the alerts.
- Detection time is dominated by the `for: 5m` setting.
- No Alertmanager or notifications are configured.
- An earlier 5xx attempt on 2026-12-14 was stopped by the operator during the healthy
  control phase; its partial files are kept untracked and are excluded from the results.
- These figures must not be presented as production MTTD or MTTR.

**Evidence classification:** Full live lifecycle observed (inactive, pending, firing,
inactive) for `ReliantOpsHigh5xxRate` and `ReliantOpsHighLatency`, one run each, under
lab conditions. This supersedes the "partial" and "simulation-validated" classifications
in section 13.2 and Module 6.11 for those two alerts only.

**Status of section 13.3 follow-up actions:** Items 1-5 completed in the lab (files
rebuilt in a persistent project folder; target validated before traffic; 5xx and
latency experiments repeated with timestamps; durations calculated from logged
timestamps only).

**Evidence sources:** `lab/alert-experiments/results/5xx-run1-*.txt` (commit `08569d5`)
and `latency-run1-*.txt` (commit `ff5e232`).

### 13.5 Repeat of the Lab Alert Lifecycle Experiments on the Pinned Image — 2026-12-23

Same lab, scripts and parameters as section 13.4: healthy control for 120 s, fault for
480 s, then healthy traffic until the alert returned to `inactive`, at 2 requests per
second. Differences: the lab API ran the pinned image `reliantops-api:0.1` (id
`sha256:12b3f7663f7d3985ffc632b69867a16804ab06c4d7c933713ee9137615d5085c`; fastapi
0.168.4, starlette 1.11.2, uvicorn 0.58.0, prometheus_client 0.27.0,
prometheus-fastapi-instrumentator 8.1.1; uid 999) instead of `reliantops-api:nonroot-check`
used on 2026-12-19, whose package versions were not recorded; the gap between the two
runs was about 12 minutes (about 11 on 2026-12-19). The lab `compose.yaml` was changed
accordingly (commit `fb7a61a`).

| Measure | 5xx run 1 (2026-12-19) | 5xx run 2 (2026-12-23) | Latency run 1 (2026-12-19) | Latency run 2 (2026-12-23) |
|---|---|---|---|---|
| Fault requests | 959 | 960 | 320 | 320 |
| `pending` after fault start | 29 s | 33 s | 59 s | 64 s |
| `firing` after fault start | 5 min 30 s | 5 min 33 s | 5 min 59 s | 6 min 4 s |
| `inactive` after faults stopped | 4 min 39 s | 4 min 47 s | 3 min 43 s | 3 min 48 s |
| Time in `firing` | 7 min 10 s | 7 min 15 s | 5 min 45 s | 5 min 45 s |
| Healthy recovery requests | 560 | 580 | 450 | 460 |
| Other alerts | No state change | No state change | No state change | No state change |

Run 2 timestamps (UTC): 5xx fault 07:09:52 to 07:17:53, `pending` first logged 07:10:25,
`firing` 07:15:25, `inactive` 07:22:40. Latency fault 07:36:35 to 07:44:36, `pending`
07:37:39, `firing` 07:42:39, `inactive` 07:48:24.

**Reading:** every run 2 figure is within 8 s of the matching run 1 figure, inside the
resolution of about 20 s (15 s rule evaluation plus 5 s polling), so the alert behaviour
is consistent across the two images. This is not proof that the two are identical.

**Limitations:** one run per alert per image; synthetic constant traffic in an isolated
lab; recovery depends on the healthy traffic sent afterwards because of the 5-minute rate
window; `ReliantOpsAPIDown` was not re-run; no Alertmanager; not production MTTD or MTTR.

**Evidence sources:** `lab/alert-experiments/results/5xx-run2-*.txt` and
`latency-run2-*.txt` (commit `fb7a61a`).

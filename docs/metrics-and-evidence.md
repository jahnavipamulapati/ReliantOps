# ReliantOps — Metrics & Evidence Tracker

## 1. Purpose

This document is the central tracker for measurable outcomes, technical evidence,
reliability experiments, automation improvements, and resume-worthy achievements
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
- Revalidate metrics before including them in a resume.
- Redact credentials, tokens, secrets, and sensitive information from evidence.

## 3. Current Verified Outcomes

| Area | Result | Status | Evidence / Notes |
|---|---|---|---|
| Automated tests | 18 tests (latest known) | Recheck required | Pytest results |
| Test coverage | 99.26% (latest known) | Recheck required | Coverage report |
| Coverage threshold | 90% | Verified previously | Test configuration |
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
| GitHub Actions CI run | Not yet executed remotely | Pending | Workflow requires commit and push |

> Recheck test count and coverage before using them in a resume or public portfolio.

## 4. Module-by-Module Tracking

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

## 8. Resume Metrics Ledger

| Achievement / Metric | Current evidence | Resume readiness |
|---|---|---|
| Automated tests | Latest known 18 tests | Recheck |
| Test coverage | Latest known 99.26% | Recheck |
| Coverage threshold | 90% | Ready after configuration recheck |
| Database persistence | Verified across restart | Qualitative claim supported |
| Database outage detection | Verified HTTP 503 | Qualitative claim supported |
| Database recovery | Recovered without API restart | Qualitative claim supported |
| Restart policy configuration | Both services configured and verified | Configuration claim supported |
| Automatic API crash recovery | Not observed | Do not claim |
| Terraform provisioning improvement | No baseline | Pending measurement |
| CI/CD pipeline speed | No systematic measurement | Pending measurement |
| MTTD / MTTR | No systematic measurement | Pending measurement |
| Automation time savings | No baseline | Pending measurement |
| Security findings remediated | No tracked results yet | Pending measurement |
| AWS cost optimization | No measured results yet | Pending measurement |

Only verified, revalidated outcomes should be converted into resume claims.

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
| Ongoing | Add verified metrics, evidence, limitations and resume candidates as modules progress |

## 10. Update Policy

At the completion of each module or meaningful experiment:

1. Record what was implemented.
2. Record what was actually verified.
3. Capture measurements and evidence.
4. Record failures, limitations and inconclusive outcomes.
5. Update the resume metrics ledger.
6. Update the README only with verified, relevant portfolio information.
7. Identify future improvement ideas separately from completed work.

This tracker is a living document and will evolve with ReliantOps.

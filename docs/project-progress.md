# ReliantOps — Master Project Progress

Last updated: 2026-12-01

## 1. Project Objective

**Project:** ReliantOps — Cloud Infrastructure & Application Reliability Platform.

**Goal:** Build a portfolio project demonstrating Cloud Operations,
AWS infrastructure, automation, monitoring, troubleshooting, and SRE practices.

**Target roles:** Cloud Operations Engineer, Associate Cloud Engineer,
Associate SRE, Junior DevOps Engineer, Platform Operations Engineer.

**Architecture:** Hybrid platform with a Python API, PostgreSQL,
simple web dashboard, and cloud infrastructure.

**Detailed implementation evidence:** `docs/metrics-and-evidence.md`

**Architecture decisions:** `docs/decisions/`

## 2. Implementation Rules

- One step and one command at a time.
- Inspect prerequisites and current state before making changes.
- Explain the purpose and risks before executing a command.
- Review command output before proceeding.
- No silent architecture or technology changes.
- Present better alternatives and trade-offs before implementation.
- Protect database volumes, credentials, and existing configurations.
- Never invent metrics or claim unverified work as complete.
- Keep detailed interview preparation separate until project completion.

## 3. Overall Progress

| Module | Scope | Recorded status |
|---|---|---|
| 1–3 | Foundation, API, database, containers | Completed |
| 4 | CI/CD foundations | Implemented; remote evidence pending |
| 5 | Terraform infrastructure | Implemented; further evidence pending |
| 6 | Local deployment and reliability | Core implementation completed |
| 7.4 | AWS deployment preparation | In progress |

Refer to `metrics-and-evidence.md` for test results, monitoring evidence,
reliability experiments, and measurement limitations.

Revalidate test count and coverage before using them in a resume.

## 4. Module 7.4 Original Roadmap

| Checkpoint | Topic | Status |
|---|---|---|
| 7.4.1 | Target architecture | Previously covered; documentation verification pending |
| 7.4.2 | Network and access design | Previously covered; documentation verification pending |
| 7.4.3 | Security design | In progress |
| 7.4.4 | Deployment requirements | Pending |
| 7.4.5 | Readiness gap assessment | Pending |
| 7.4.6 | Deployment decision | Pending |

This is the original checkpoint sequence. Preserve it.

## 5. Current Checkpoint — 7.4.3 Security Design

### Verified local configuration

- API uses `.env.api`.
- PostgreSQL uses `.env.docker`.
- Root `.env` supports direct local development and Grafana password interpolation.
- `.env`, `.env.api`, and `.env.docker` are excluded from Git and Docker build context.
- `.env.example` was created with placeholders only and is allowed by Git.
- README environment-file instructions were updated.
- Compose validation passed using `docker compose config --quiet`.
- All four Compose services were running; API and PostgreSQL reported healthy.
- API `/health` returned HTTP 200.
- API `/health/database` returned HTTP 200 with database connected.
- API container had `DATABASE_URL` present.
- PostgreSQL container had `DATABASE_URL` absent and its three `POSTGRES_*` variables present.
- API-to-PostgreSQL connectivity was verified.

### AWS security findings

Existing Terraform foundation:
- Region: `eu-north-1`.
- VPC: `10.20.0.0/16`.
- Public subnet: `10.20.1.0/24`.
- Availability Zone: `eu-north-1a`.
- Internet Gateway and default route.
- Automatic public IP assignment disabled.
- Security group has no inbound rules and unrestricted outbound IPv4.
- No compute resource currently uses this security group.

No Terraform IAM role, Parameter Store, Secrets Manager, TLS certificate,
load balancer, private subnet, or NAT Gateway was found.

### Security design proposals

Documented in `docs/decisions/ADR-003-security-design.md`:
- Parameter Store SecureString and Secrets Manager evaluated as candidates.
- No AWS secrets service has been selected or implemented.
- Final selection is deferred until Module 7.4.4 confirms deployment and credential requirements.
- Runtime IAM roles and least-privilege access.
- HTTPS for public endpoints.
- No public access to API port 8000 or database port 5432.
- Review outbound access after deployment dependencies are known.
- KMS key choice remains pending.

These are design requirements and proposals, not implemented AWS controls.


### Remaining 7.4.3 work

1. Recover and document the target architecture and network/access decisions from 7.4.1–7.4.2 so the security design can be reconciled with them.
2. Reconcile TLS termination, public ingress, and internal application/database traffic with that architecture.
3. Keep the AWS secrets-service and KMS selection deferred until Module 7.4.4 establishes credential lifecycle, rotation, audit, and cost requirements.
4. Document that exact outbound firewall rules and IAM policies depend on the selected compute platform and its dependencies.
5. Run final formatting, whitespace, configuration, runtime, and Git diff checks after all documentation changes.
6. Complete the remaining 7.4.3 design work and update this tracker before moving to the next checkpoint.

ADR-003 has been reviewed and remains Proposed because the deployment-dependent security design details are not yet finalized. The local secrets separation and its verification are complete. The six-file documentation and configuration batch was committed as `34a367d`.

Do not add AWS firewall rules or create AWS resources prematurely.


## 6. Future Modules

After Module 7.4, continue with the original overall project roadmap,
including the planned areas:

- AWS application deployment.
- Ansible configuration management.
- Kubernetes and Helm.
- Security scanning and hardening with Trivy.
- Additional reliability testing and automation.
- AI-assisted operational analysis.

Reconcile exact module numbers with the original roadmap before starting
these activities.

## 7. Technical Environment

- Windows with Ubuntu 24.04.3 LTS on WSL2.
- Linux user: `jahna`.
- Project: `/mnt/d/Projects/ReliantOps`.
- Python 3.12 virtual environment: `app/.venv`.
- Docker Desktop with WSL2 integration.
- GitHub repository: `jahnavipamulapati/ReliantOps`.
- Main branch: `main`.
- AWS region: `eu-north-1`.

Main stack: Python, FastAPI, PostgreSQL, SQLAlchemy, Alembic,
Docker, Docker Compose, Prometheus, Grafana, Terraform, GitHub Actions.

## 8. Security Work Commit and Repository State

**Six-file security work commit:** `34a367d`

**Commit message:** `Separate container secrets and document security design`

The commit includes six files:
- `.env.example`
- `README.md`
- `compose.yaml`
- `docs/decisions/ADR-003-security-design.md`
- `docs/metrics-and-evidence.md`
- `docs/project-progress.md`

The commit is on the local `main` branch and has not been pushed to GitHub.

The working tree was verified clean immediately after this commit.
Always run `git status --short` before resuming work.


## 9. Exact Next Actions

Resume in this order:

1. Check the current Git status.
2. Recover the original 7.4.1 target architecture and 7.4.2 network/access decisions from the earlier project work or supporting notes. Do not invent missing decisions.
3. Reconcile ADR-003 TLS termination, ingress, internal traffic, firewall, and IAM requirements with those decisions.
4. Keep AWS secrets-service and KMS selection deferred until 7.4.4 establishes deployment, credential lifecycle, rotation, audit, and cost requirements.
5. Finalize the security design requirements and update ADR-003 and this tracker. Keep ADR-003 Proposed until its design dependencies are resolved.
6. Complete the remaining 7.4.3 exit criteria, then continue 7.4.4, 7.4.5, and 7.4.6 in their original order.

## 10. New-Chat Handover

At the beginning of every new ReliantOps chat:

1. Read this file.
2. Read `docs/metrics-and-evidence.md`.
3. Check Git status.
4. Inspect the current checkpoint's actual implementation.
5. Resume from the exact next action above.

Update this tracker whenever a checkpoint is completed.

The actual repository and verified command output take precedence
over older progress notes.

# ReliantOps — Master Project Progress

Last updated: 2026-12-03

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
| 7.4.1 | Target architecture | Accepted and documented in ADR-004 |
| 7.4.2 | Network and access design | Accepted and documented in ADR-005 |
| 7.4.3 | Security design | Accepted; final documentation commit pending |
| 7.4.4 | Deployment requirements | Pending |
| 7.4.5 | Readiness gap assessment | Pending |
| 7.4.6 | Deployment decision | Pending |

This is the original checkpoint sequence. Preserve it.

## 5. Current Checkpoint — 7.4.3 Security Design

### Architecture decision status

- Module 7.4.1: Accepted in `ADR-004-aws-deployment-architecture.md`.
- Module 7.4.2: Accepted in `ADR-005-network-and-access-design.md`.
- Module 7.4.3: Security baseline Accepted in `ADR-003-security-design.md`; deployment-dependent implementation remains pending.

The initial AWS deployment direction is one EC2 instance running Docker Compose.
No AWS application resources have been provisioned.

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

### Accepted architecture and network boundaries

Documented in ADR-004 and ADR-005:

- Initial deployment uses one EC2 instance running Docker Compose.
- Public application ingress goes through a reverse proxy on TCP 80 and 443.
- SSH 22, API 8000, PostgreSQL 5432, Grafana 3000, and Prometheus 9090
  must not be directly exposed to the public internet.
- AWS deployment requires separate `edge`, `app_data`, `metrics_scrape`,
  and `monitoring_ui` Docker networks.
- Systems Manager Session Manager is the preferred administration method.
- The EC2 instance profile is a host-level identity; ordinary Docker Compose does not provide separate IAM roles for individual containers.
- Application containers must be blocked from EC2 metadata and host instance-profile credentials by a persistent host-level control. IMDSv2 is defense in depth, not the isolation control itself.
- Initial deployment application containers must not use privileged mode,
  host networking, host PID namespaces, unnecessary Linux capabilities,
  or Docker socket access.
- Any exception requires documented security review and separate IMDS
  protection verification.
- Caddy is the preferred reverse-proxy candidate; version and certificate
  strategy remain implementation choices.
- Persistent EBS-backed storage, encryption, and backup/recovery are required.
- Cost review and explicit approval are required before AWS provisioning.
- Synthetic data is required until application access controls are verified.

These are accepted design requirements, not implemented AWS controls.

### Remaining security design decisions

Documented in ADR-003:

- Parameter Store `SecureString` and Secrets Manager remain candidates.
- Secrets-service and KMS selection are deferred until Module 7.4.4.
- Exact host-level IAM policy, deployment automation identity, and any justified workload credential-delivery mechanism remain to be defined. Ordinary Docker Compose does not provide per-container IAM roles.
- Explicitly configure the IMDSv2 PUT-response hop limit to 1 for
  the initial deployment. Select and test the host firewall mechanism,
  IPv6 metadata endpoint policy, and container-mode restrictions.
- Outbound IPv4 is currently unrestricted in Terraform and must be reviewed.
- Certificate issuance, renewal, backup, and private-key protection require
  implementation and testing.

ADR-003 is Accepted as the baseline security design. Deployment-dependent controls remain unimplemented; no AWS security controls have been deployed.

### 7.4.3 Security Design — Exit Criteria and Closure Actions

#### Security design documented

- ADR-004: Accepted single-EC2 Docker Compose target architecture.
- ADR-005: Accepted network and access boundaries.
- ADR-003: Updated security design covering local secrets, AWS secrets
  options, TLS, network boundaries, host IAM, container isolation,
  IMDSv2, storage, backups, and private-data safeguards.
- EC2 host identity is distinguished from application-container access.
- Initial deployment IMDSv2 response hop limit is specified as 1.
- Persistent host-level metadata-access restrictions and container
  execution restrictions are documented.
- Reverse-proxy selection remains open; Caddy is preferred but conditional.
- Cost approval, synthetic-data, encryption, and recovery safeguards
  are documented.

These are design decisions and requirements, not implemented AWS controls.

#### Intentionally deferred to Module 7.4.4 and later

- Final AWS secrets service and KMS selection.
- Exact host and deployment automation IAM policies.
- Any justified application workload credential-delivery mechanism.
- Exact outbound firewall rules after dependency validation.
- Final reverse-proxy and certificate strategy.
- Certificate issuance, renewal, and staging validation.
- Itemized deployment cost estimate before any AWS provisioning.

#### Remaining 7.4.3 closure actions

1. Complete the final cross-ADR and Git diff review, including the two new ADR files.
2. Verify that the evidence log and progress tracker accurately describe the design work.
3. Confirm ADR-003's Accepted status is reflected consistently in the decision records and trackers.
4. Recheck formatting, references, Git status, and the complete documentation change set.
5. Stage only the five reviewed documentation files and inspect the staged diff.
6. Commit the reviewed documentation.
7. Close Module 7.4.3 and proceed to Module 7.4.4 only after these closure actions are complete.

ADR-003, ADR-004, and ADR-005 are Accepted. Their approval covers
the documented design, not AWS implementation or expenditure.
No AWS application compute or security controls have been provisioned.

Do not provision AWS resources or modify Terraform security rules
without an itemized cost review and explicit approval.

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

The clean working-tree statement above describes the state immediately
after commit `34a367d`; it is historical, not the current repository state.

Current staged documentation changes:
- Staged modification: `docs/decisions/ADR-003-security-design.md`
- Staged addition: `docs/decisions/ADR-004-aws-deployment-architecture.md`
- Staged addition: `docs/decisions/ADR-005-network-and-access-design.md`
- Staged modification: `docs/project-progress.md`
- Staged modification: `docs/metrics-and-evidence.md`

No application code, Docker Compose configuration, or Terraform files are
included in this current documentation change set. No AWS resources have
been provisioned. Check `git status --short` before staging or committing.


## 9. Exact Next Actions

Resume in this order:

1. Inspect the complete staged diff for all five documentation files.
2. Confirm the staged change set contains only the intended documentation files.
3. Run the final staged whitespace and status checks.
4. Commit the reviewed architecture and security documentation.
5. Verify the resulting commit, its file summary, and repository status.
6. Update the tracker to record Module 7.4.3 closure and identify
   Module 7.4.4 as the next checkpoint.

Do not push to GitHub unless explicitly requested.

Keep AWS secrets-service and KMS selection deferred until Module 7.4.4.
Do not provision AWS resources or change Terraform security rules without
an itemized cost review and explicit approval.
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

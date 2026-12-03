# ADR-004: AWS Target Deployment Architecture

## Status

Accepted

## Date

2026-12-02

## Context

ReliantOps has a working local application and operational stack built
using FastAPI, PostgreSQL, Docker Compose, Prometheus, and Grafana.

The project requires an initial AWS deployment that demonstrates
Cloud Operations, infrastructure management, container deployment,
monitoring, troubleshooting, and reliability engineering.

The deployment should reuse the existing application and container
architecture wherever practical, avoid unnecessary platform complexity,
and remain cost-conscious.

The existing AWS networking foundation is in eu-north-1:

- VPC CIDR: 10.20.0.0/16.
- Public subnet CIDR: 10.20.1.0/24.
- Availability Zone: eu-north-1a.
- Internet Gateway and default route.
- Automatic public IPv4 assignment disabled.
- Security group with no inbound rules and unrestricted outbound IPv4.

The local Docker Compose stack currently contains:

- FastAPI application.
- PostgreSQL database.
- Prometheus monitoring.
- Grafana dashboards.

The API listens on 0.0.0.0:8000 inside its container.
Prometheus discovers the API using the Compose service name api:8000.
PostgreSQL uses a named persistent volume and has no published host port.
Prometheus and Grafana are currently published only on host loopback.

## Options Considered

### 1. Amazon EC2 with Docker Compose

- Runs the existing containerized application on an EC2 instance.
- Reuses the current Docker Compose deployment model.
- Provides direct control over the Linux operating system,
  Docker Engine, networking, storage, and troubleshooting.
- Requires operating-system, Docker, and instance maintenance.
- A single-instance deployment has a single point of failure.

### 2. Amazon ECS with AWS Fargate

- Runs containers through a managed container execution platform.
- Reduces direct operating-system and server management.
- Requires ECS task definitions, services, networking,
  IAM configuration, and deployment changes.
- Introduces additional platform configuration for the initial deployment.

### 3. Amazon EKS

- Provides managed Kubernetes control-plane capabilities.
- Supports advanced container orchestration and scaling.
- Introduces cluster, networking, worker, and operational complexity.
- Is better aligned with the project's later Kubernetes and Helm learning phase.

## Decision

A single Amazon EC2 instance running Docker Engine and Docker Compose
is selected for the initial AWS deployment.

This is an initial portfolio deployment architecture, not a claim
that the system is highly available or production-ready.

### AWS compute and region

- Use the existing AWS region eu-north-1.
- Place the initial EC2 instance in the existing public subnet
  in eu-north-1a.
- The instance will require an explicitly assigned public IPv4 address
  or another documented public ingress arrangement because automatic
  public IP assignment is disabled for the subnet.
- The public IP and DNS strategy must be selected after evaluating
  domain requirements and cost.
- Instance type, operating system, EBS capacity, and estimated monthly
  cost must be assessed before provisioning.

### Container deployment

The existing Docker Compose application will be reused as the
deployment foundation.

The initial deployment will include:

- FastAPI.
- PostgreSQL.
- Prometheus.
- Grafana.
- A reverse proxy as the public application entry point.

AWS-specific deployment configuration should be separated from
the existing local development configuration where practical.

A deployment-specific Compose override may be used rather than
unnecessarily changing the working local environment.

The reverse proxy software has not yet been selected.
Caddy and Nginx may be evaluated before implementation.

### Application and monitoring access

- Public application traffic must enter through the reverse proxy.
- HTTPS is required for public application access.
- FastAPI port 8000 must not be directly exposed to the public internet.
- The reverse proxy may communicate with FastAPI over the
  internal Docker Compose network using api:8000.
- PostgreSQL port 5432 must remain internal to the application network.
- Prometheus and Grafana must not be publicly exposed.
- Administrative monitoring access should use a controlled method
  such as AWS Systems Manager port forwarding.

The exact certificate, domain, and reverse proxy configuration
remain pending.

### Persistent storage

Persistent application and monitoring data must survive
container recreation and EC2 reboot.

EBS-backed storage will be used for persistent container data.

The detailed storage layout, volume sizing, snapshot schedule,
database backup procedure, and recovery testing will be defined
before deployment.

Database backups and recovery must be validated rather than
assuming that a persistent volume alone provides sufficient backup.

### Administration and access

AWS Systems Manager Session Manager is the preferred
administrative access method.

- Use an EC2 instance profile with the minimum permissions required
  for Systems Manager administration and approved host-level functions.
- Install and maintain SSM Agent and verify required outbound
  HTTPS connectivity to regional Systems Manager endpoints.
- Require IMDSv2 and initially target response hop limit 1, as
  specified in ADR-005. Verify host-level Systems Manager operation
  independently from application-container metadata isolation.
- Standard Docker Compose does not provide separate IAM roles
  for individual containers. The EC2 instance profile is a host
  identity and must not be treated as an application-specific identity.
- Prevent application containers from accessing EC2 instance metadata
  and host instance-profile credentials by default, using a persistent
  host-level restriction that is verified after host and Docker
  networking restarts.
- Do not place long-lived AWS access keys inside application containers.
- Keep deployment automation credentials separate from the EC2 host identity.
- Any application workload requiring AWS API access must have a
  documented and reviewed credential-delivery design before access
  is enabled. Evaluate a platform with native per-workload IAM roles,
  such as ECS task roles, if separate workload identities are required.
- Do not expose SSH port 22 publicly by default; use Systems Manager
  Session Manager.

Exact host permissions, metadata-access restrictions, deployment
automation credentials, and any future workload credential-delivery
mechanism remain subject to implementation review.

### Availability and operational limitations

The initial architecture uses one EC2 instance in one Availability Zone.

Consequences include:

- The instance is a single point of failure.
- An instance or Availability Zone failure can interrupt the entire stack.
- There is no automatic multi-instance failover.
- Maintenance may require application downtime.

Backups, health checks, monitoring, recovery procedures,
and restoration testing are required operational controls.

High availability, autoscaling, and multi-AZ deployment are
future improvements rather than initial deployment requirements.

### Cost control

No AWS compute or networking resources will be provisioned until
an itemized deployment cost estimate has been reviewed and explicit
user approval to proceed has been obtained.

The estimate must consider:

- EC2 compute.
- EBS storage and snapshots.
- Public IPv4 addressing.
- Data transfer.
- DNS and domain costs.
- Monitoring and supporting AWS services.

Available AWS credits and account eligibility may be considered,
but the deployment must not assume that all services are free.

## Rationale

- EC2 with Docker Compose reuses the existing implementation.
- It provides practical Linux, Docker, networking, and infrastructure
  troubleshooting experience.
- Terraform can be extended to provision the application host.
- It avoids introducing ECS or Kubernetes before they are needed.
- The architecture provides a practical first AWS deployment
  while leaving room for later platform evolution.
- It aligns with the project's CloudOps and SRE learning objectives.

## Consequences

### Positive

- Reuses the existing application and Compose configuration.
- Reduces initial container-platform complexity.
- Provides direct AWS infrastructure and Linux operations experience.
- Creates a practical foundation for cloud deployment and monitoring.
- Preserves ECS and EKS as future learning and architecture options.

### Trade-offs

- The EC2 instance requires operating-system and Docker maintenance.
- A single instance does not provide high availability.
- Persistent data requires independent backup and recovery procedures.
- Public HTTPS requires a suitable public DNS name or a supported
  IP-address certificate strategy, together with validated certificate
  issuance and renewal configuration.
- EC2, storage, public addressing, and data transfer may incur charges.
- Operational responsibilities remain with the project operator.

## Implementation Status

### Existing and verified

- Local Docker Compose stack with four services.
- FastAPI and PostgreSQL connectivity.
- Persistent PostgreSQL, Prometheus, and Grafana volumes.
- Prometheus API scraping.
- Grafana monitoring dashboard.
- AWS VPC networking foundation in eu-north-1.
- Terraform-managed subnet, Internet Gateway, route table,
  and baseline security group.

### Planned AWS implementation

- EC2 instance and host-level instance profile with minimum
  Systems Manager permissions.
- Require IMDSv2 and explicitly configure the initial deployment's
  PUT-response hop limit to 1, consistent with ADR-005.
- Persistent host-level restriction preventing application containers
  from accessing EC2 instance metadata and host instance-profile credentials.
- Verification of metadata-access restrictions from relevant containers,
  including after host and Docker networking restarts.
- Verify application containers do not use privileged mode, host networking,
  host PID namespaces, unnecessary Linux capabilities, or Docker socket access.
- Document and separately test any approved exception and its IMDS protection.
- Separate deployment automation credentials from the EC2 host identity.
- Documented and reviewed credential-delivery design for any application
  workload that genuinely requires AWS API access. Standard Docker Compose
  does not provide separate IAM roles for individual containers.
- Public IPv4 and DNS strategy.
- Docker Engine installation and configuration.
- Deployment-specific Compose configuration.
- Reverse proxy and HTTPS.
- EBS persistent storage layout.
- Database backup and recovery procedure.
- Systems Manager administration.
- Security group and outbound network rules.
- AWS secrets service selection and runtime integration.
- Deployment automation and operational verification.

No AWS application compute or deployment resources are created
by this architecture decision.

## Future Considerations

After the initial AWS deployment is operational and verified,
evaluate:

- ECS and Fargate for managed container execution.
- EKS and Helm for Kubernetes orchestration.
- RDS as an alternative to containerized PostgreSQL.
- Multi-AZ architecture and higher availability.
- Load balancing and autoscaling.
- Centralized cloud logging and monitoring.
- Automated deployment and rollback.

These improvements must be evaluated as separate architecture
or implementation decisions.

## References

- Existing project container configuration: compose.yaml
- Existing infrastructure configuration: infrastructure/terraform/
- Existing security design: docs/decisions/ADR-003-security-design.md
- Project progress: docs/project-progress.md
- Metrics and evidence: docs/metrics-and-evidence.md

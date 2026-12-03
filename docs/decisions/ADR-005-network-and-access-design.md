# ADR-005: AWS Network and Access Design

## Status

Accepted

## Date

2026-12-02

## Context

ADR-004 selects a single EC2 instance running Docker Compose for the
initial ReliantOps AWS deployment.

The existing Terraform networking foundation consists of:

- VPC: 10.20.0.0/16.
- Public subnet: 10.20.1.0/24.
- Availability Zone: eu-north-1a.
- Internet Gateway attached to the VPC.
- Public route table with 0.0.0.0/0 directed to the Internet Gateway.
- Automatic public IPv4 assignment disabled for the subnet.
- Security group with no inbound rules and unrestricted outbound IPv4.

The initial application architecture contains FastAPI, PostgreSQL,
Prometheus, Grafana, and a proposed reverse proxy.

The network design must provide public application access while keeping
the API, database, and monitoring interfaces away from direct public
exposure.

## Decision

### 1. Subnet and Internet connectivity

- Use the existing VPC and public subnet.
- Place the initial EC2 instance in eu-north-1a.
- Use the existing Internet Gateway and default IPv4 route.
- Assign a public IPv4 address explicitly to the instance.
- Do not change the subnet's existing automatic public IP setting.
- Do not introduce a NAT Gateway for the initial single-instance design.

The initial public IPv4 approach is a temporary address assigned when
the instance launches.

- If a domain-based HTTPS endpoint is used, update its DNS A record after
  an EC2 stop/start if AWS assigns a different public IPv4 address.
- If an IP-address certificate is used, update the selected reverse
  proxy's site configuration and obtain a new certificate for the
  replacement public IPv4 address.

An Elastic IP may be considered when a stable address is necessary.
Its ongoing public IPv4 cost must be included in the deployment estimate.

If Caddy is selected, domain-based HTTPS is the straightforward default
for its standard automatic HTTPS workflow, provided a public DNS record
points to the server and ports 80 and 443 are reachable.

Domain ownership has not been confirmed. No domain will be purchased
during the architecture design phase.

A domain is not strictly required for publicly trusted HTTPS.
Let's Encrypt IP-address certificates are generally available for
IPv4 and IPv6, but they require the `shortlived` ACME profile and are
valid for 160 hours (just over six days).

If Caddy is selected, use a pinned supported version (2.10.1 or later)
and explicitly configure a public ACME issuer with the Let's Encrypt
`shortlived` profile for IP certificates. Caddy's default local HTTPS
behavior for a bare IP must not be mistaken for a publicly trusted
certificate. If another proxy is selected, verify its IP-certificate
and ACME profile support before choosing this strategy.

Let's Encrypt supports HTTP-01 validation for IP addresses on TCP 80
and TLS-ALPN-01 validation on TCP 443. DNS-01 cannot validate IP addresses.

If Caddy is selected, test the pinned Caddy version, ACME profile,
challenge method, certificate issuance, and automated renewal against
the Let's Encrypt staging environment before production deployment.
Do not use production issuance for initial experiments because ACME
rate limits apply.

If another reverse proxy is selected, perform equivalent staging tests
for its certificate issuance and renewal implementation.

An automatically assigned EC2 public IPv4 address can change after
stop/start. The selected domain-based or IP-based certificate configuration
must be updated accordingly. A stable Elastic IP may be evaluated when
avoiding address changes justifies its associated cost.

The domain-versus-IP certificate strategy is deferred until deployment
readiness and cost review. No domain or Elastic IP will be purchased
during architecture planning.

No IPv6 ingress is included in the initial design.

### 2. Public inbound security-group rules

The EC2 instance security group should permit only the required public
application entry-point traffic.

| Protocol | Port | Source | Purpose |
|---|---:|---|---|
| TCP | 80 | 0.0.0.0/0 | HTTP-to-HTTPS redirect and certificate validation |
| TCP | 443 | 0.0.0.0/0 | Public HTTPS application access |

No public inbound rules should be created for:

| Port | Service | Access decision |
|---:|---|---|
| 22 | SSH | No public access; use Session Manager |
| 8000 | FastAPI | Internal Docker network only |
| 5432 | PostgreSQL | Internal Docker network only |
| 3000 | Grafana | Private administrative access |
| 9090 | Prometheus | Private administrative access |

Security-group rules must be reviewed before provisioning.
Do not modify the current Terraform security group until its plan
and intended changes have been reviewed.

### 3. Reverse proxy and application traffic

The reverse proxy will be the only public application entry point.

- TCP 80 and 443 terminate at the reverse proxy.
- HTTPS requests are forwarded internally to FastAPI.
- FastAPI is accessed through the Docker Compose service name
  api:8000.
- The AWS deployment Compose configuration should not publish
  FastAPI port 8000 to public host interfaces.
- PostgreSQL remains on the internal Compose network.
- PostgreSQL port 5432 must not be published publicly.

Caddy is a preferred reverse-proxy candidate because it supports
automatic certificate provisioning and renewal. The final proxy
product remains subject to implementation review.

#### Persistent state if Caddy is selected

If Caddy is selected, its persistent state must be stored outside the
container's writable layer:

- Persist `/data` on EBS-backed storage. It contains TLS certificates,
  private keys, OCSP staples, and other important state.
- Treat `/data` as critical persistent data, not disposable cache.
  Do not remove it during routine container replacement.
- Persist `/config` on EBS-backed storage when saved-configuration
  resumption and simplified recovery are required. It is useful to
  preserve, but is not a substitute for `/data`.
- Protect Caddy's private-key data using appropriate host permissions
  and protected backup procedures.
- Include Caddy state in storage sizing and backup/recovery planning.

If another reverse proxy is selected, define its equivalent certificate,
private-key, configuration, and renewal-state persistence requirements
before implementation.

#### Deployment-specific Docker network segmentation

The current local Compose configuration places all services on the
automatically created default network. This existing local configuration
will not be changed as part of the architecture decision.

The AWS deployment-specific Compose configuration should introduce
separate networks to reduce unnecessary service-to-service reachability:

| Docker network | Connected services | Purpose |
|---|---|---|
| `edge` | Selected reverse proxy and FastAPI | Public proxy to application |
| `app_data` | FastAPI and PostgreSQL | Application database connectivity |
| `metrics_scrape` | FastAPI and Prometheus | API metrics collection |
| `monitoring_ui` | Prometheus and Grafana | Monitoring dashboard data |

Network membership requirements:

- The selected reverse proxy must not join the database or monitoring networks.
- PostgreSQL must join only the application data network.
- FastAPI must join the edge, application data, and metrics scrape networks.
- Prometheus must join the metrics scrape and monitoring UI networks.
- Grafana must join only the monitoring UI network.
- FastAPI must not publish port 8000 on the EC2 host.
- Grafana and Prometheus may bind to host loopback only when required
  for controlled Session Manager port forwarding.

These Docker networks reduce container-to-container reachability but
are not a substitute for host security, IAM, or AWS network controls.

Container network segmentation does not by itself prevent containers
from reaching the EC2 Instance Metadata Service (IMDS).

- The AWS deployment must include a persistent host-level control that
  blocks application-container access to the EC2 metadata endpoint.
- Require IMDSv2, but do not treat IMDSv2 or its response hop limit as
  a replacement for the explicit metadata-access restriction.
- Explicitly configure the initial deployment with an IMDSv2
  PUT-response hop limit of 1 as a project-specific security choice,
  because application containers are not intended to retrieve instance
  metadata.
- AWS documents that containerized workloads requiring IMDSv2 responses
  may need a hop limit of 2; that is not the access model for this deployment.
  Do not increase the hop limit to enable application-container access.
- Verify that host-level Systems Manager administration and other required
  host processes continue to work with the selected hop limit.
- Reassess the value only if a documented host-level requirement justifies
  changing it; any change must not weaken the container metadata-access
  restriction.
- Verify the metadata restriction from every relevant application
  container and after host or Docker networking restarts.
- Do not run application containers in privileged mode or host-network mode
  in the initial deployment.
- Do not grant application containers host PID or host network namespaces,
  unnecessary Linux capabilities, or access to the Docker socket.
- Any exception requires a documented security review and separately
  verified IMDS protection for that execution mode.
- Do not assume that a Docker bridge-network firewall rule protects
  privileged or host-networked containers.
- Keep the IMDS IPv6 endpoint disabled unless there is a documented need.
  If enabled, apply and verify an equivalent restriction for that endpoint.

A Docker host firewall mechanism such as the DOCKER-USER chain may be
evaluated for bridge-network traffic. Its packet coverage and persistence
must be tested against the actual deployment configuration.

The network configuration must be implemented and verified through
the deployment-specific Compose configuration before AWS deployment.

### 4. Monitoring access

Prometheus and Grafana remain private administrative services.

For the initial EC2 deployment:

- Grafana may bind to host loopback on port 3000.
- Prometheus may bind to host loopback on port 9090.
- Neither service receives a public security-group ingress rule.
- Administrative access should use Systems Manager port forwarding.
- Prometheus continues discovering FastAPI through api:8000.

No direct public monitoring dashboard access is permitted.

### 5. Administrative access

AWS Systems Manager Session Manager is the preferred administration
mechanism.

The EC2 instance must have:

- SSM Agent installed and running.
- An instance profile with the required Systems Manager permissions.
- Outbound HTTPS connectivity to the regional Systems Manager endpoints.
- A compatible SSM Agent version for port-forwarding functionality.

Inbound SSH port 22 will not be opened publicly by default.

The operator can use Session Manager for administrative access and
controlled port forwarding to locally bound monitoring interfaces.

### 6. Outbound traffic

The existing Terraform security group currently allows all outbound
IPv4 traffic.

This policy is not considered a finalized least-privilege egress design.

Outbound requirements must be reviewed before deployment, including:

- Systems Manager regional endpoints over HTTPS.
- Operating-system package repositories and updates.
- Docker image registries and image downloads.
- AWS APIs required by the deployment.
- Public certificate authority endpoints and certificate renewal.
- Any external application dependencies.

The existing unrestricted egress rule may remain temporarily during
planning, but must be explicitly reviewed before provisioning.

Do not narrow outbound rules without validating the actual dependencies
and confirming that administration, updates, image pulls, and certificate
renewal will continue to work.

### 7. Network topology and limitations

The initial design uses one public subnet and one EC2 instance.

- A separate private application subnet is not required for the initial
  single-instance container deployment.
- Deployment-specific Docker networks restrict unnecessary
  service-to-service communication between the proxy, application,
  database, and monitoring services.
- PostgreSQL remains private even though its host runs in a public subnet.
- Future RDS, ECS, or multi-instance designs may require additional
  private subnets and network components.
- Network ACL configuration has not yet been independently assessed
  and must be reviewed before deployment.

### 8. Public IP and cost considerations

AWS charges for public IPv4 addresses, including in-use and idle addresses.

The published AWS rate at the time of this decision is USD 0.005 per
public IPv4 address per hour, approximately USD 3.60 for 30 days
of continuous use.

The initial cost-conscious design therefore uses a temporary public
IPv4 address while the instance is running.

An Elastic IP provides a stable address but remains chargeable while
allocated, including when idle or associated with a stopped instance.

No public IP, Elastic IP, domain, or EC2 resource will be provisioned
until the overall deployment cost estimate is reviewed.

## Acceptance boundaries and safeguards

This decision approves the proposed network and access architecture
for the initial ReliantOps deployment. It does not authorize AWS
resource provisioning or expenditure.

### Cost protection

- Do not provision AWS resources until an itemized deployment cost
  estimate has been reviewed.
- Check applicable account credits and free-plan eligibility without
  assuming that any service or resource will be free.
- Account for EC2, EBS, public IPv4, data transfer, snapshots,
  certificate-related requirements, and any additional AWS services.
- Obtain explicit user approval before creating chargeable resources.
- If acceptable zero out-of-pocket deployment cannot be established,
  continue local development without provisioning AWS resources.

### Private-data protection

- Do not use real personal, customer, or confidential data in the
  initial cloud deployment until application-level access controls
  have been reviewed and verified.
- Use synthetic project data for initial deployment testing.
- Keep database, application, and monitoring interfaces off direct
  public access.
- Require HTTPS for public application traffic.
- Encrypt EBS volumes and snapshots.
- Protect application secrets, reverse-proxy TLS private keys,
  backups, and logs.
- Verify that sensitive credentials and private data are not exposed
  through application responses, documentation endpoints, metrics,
  container logs, or backup files.
- Review application authentication and authorization before exposing
  protected application data to the internet.

These safeguards reduce exposure but do not guarantee absolute security.
Security controls must be implemented and tested before real private
data is introduced.

## Rationale

- Reuses the existing Terraform VPC and public subnet.
- Avoids introducing an unnecessary NAT Gateway or load balancer.
- Exposes only the application entry point.
- Keeps the API, database, and monitoring interfaces private.
- Uses Systems Manager instead of publicly exposed SSH.
- Maintains internal service discovery through Docker Compose.
- Allows outbound requirements to be evaluated before restricting
  traffic and potentially breaking operational dependencies.
- Keeps the initial deployment cost-conscious.

## Consequences

### Positive

- Establishes clear public and private traffic boundaries.
- Reduces unnecessary inbound network exposure.
- Preserves the existing local Docker Compose architecture.
- Supports HTTPS application access.
- Provides private administrative monitoring access.
- Avoids additional network infrastructure during the initial deployment.

### Trade-offs

- A public EC2 instance remains exposed to internet-originated traffic
  on ports 80 and 443.
- A temporary public IPv4 address requires DNS updates after a stop/start.
- A suitable public DNS name or supported IP-address certificate strategy,
  together with successful public certificate issuance and renewal, is
  required for the planned browser-trusted HTTPS setup.
- Session Manager requires instance IAM configuration and outbound
  endpoint connectivity.
- Unrestricted outbound IPv4 remains a security limitation until reviewed.
- A single public subnet does not provide multi-AZ network redundancy.

## Implementation Status

### Existing and verified

- Existing VPC and public subnet.
- Existing Internet Gateway and default route.
- Existing subnet-to-route-table association.
- Automatic public IP assignment disabled.
- Existing security group has no inbound rules.
- Existing security group allows all outbound IPv4.

### Proposed, not yet implemented

- EC2 public IPv4 address and selected address-stability strategy.
- TCP 80 and 443 inbound rules.
- Pin a currently supported version of the selected reverse proxy and
  validate its required certificate and renewal capabilities.
- If Caddy is selected, persistent EBS-backed `/data` storage and
  a decision on `/config` persistence. For another proxy, define
  equivalent certificate and private-key state persistence.
- Protected backup and recovery procedure for the selected reverse
  proxy's certificate and private-key state.
- Deployment-specific Docker network segmentation and connectivity tests.
- Private application and monitoring access configuration.
- Systems Manager host instance profile and agent configuration.
- Require IMDSv2 and explicitly configure the initial deployment's
  PUT-response hop limit to 1.
- Persistent host-level restriction blocking application-container
  access to IMDS, verified from every relevant container.
- Verify application containers do not use privileged mode, host networking,
  host PID namespaces, unnecessary Linux capabilities, or Docker socket access.
- Document and separately test any approved exception, including its IMDS
  protection and host-networking implications.
- Outbound traffic review.
- Domain-based or IP-based public certificate configuration and staging validation.
- Public IPv4 address lifecycle and optional DNS update procedure.

No Terraform resources or AWS network rules are changed by this decision record.

## Future Considerations

- Private subnets for additional application and database workloads.
- RDS or separately hosted PostgreSQL.
- ECS or EKS networking.
- Multi-AZ network availability.
- Centralized ingress through a load balancer.
- More restrictive outbound security controls.
- IPv6 adoption where justified.

## References

- AWS: Add internet access to a subnet:
  https://docs.aws.amazon.com/vpc/latest/userguide/working-with-igw.html
- AWS: Session Manager prerequisites:
  https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html
- AWS: Session Manager port forwarding:
  https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html
- AWS: EC2 stop/start and public IP behavior:
  https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-stop-start-works.html
- AWS: Public IPv4 pricing:
  https://aws.amazon.com/vpc/pricing/
- Caddy: Automatic HTTPS:
  https://caddyserver.com/docs/automatic-https
- Official Caddy Docker image and persistent volumes:
  https://hub.docker.com/_/caddy
- Caddy: Data and configuration directories:
  https://caddyserver.com/docs/conventions
- Caddy: Public IP certificate support:
  https://github.com/caddyserver/caddy/issues/7118
- Caddy: IP certificate challenge integration history:
  https://github.com/caddyserver/caddy/issues/7399
- Let's Encrypt: IP-address and short-lived certificates:
  https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability
- Let's Encrypt: Certificate profiles:
  https://letsencrypt.org/docs/profiles/
- Let's Encrypt: ACME challenge types:
  https://letsencrypt.org/docs/challenge-types/
- Architecture decision: docs/decisions/ADR-004-aws-deployment-architecture.md
- AWS EC2: Configure instance metadata options:
  https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html
- AWS EC2: Limit access to the Instance Metadata Service:
  https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-metadata-limiting-access.html

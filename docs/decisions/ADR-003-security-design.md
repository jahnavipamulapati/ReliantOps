# ADR-003: Security Design

## Status

Accepted

## Date

2026-12-01

## Context

ReliantOps requires a security approach for local development and its
planned AWS deployment.

The security design must address:
- Application and database credentials.
- AWS secret storage and encryption.
- Secure access to the application.
- Network traffic restrictions.
- IAM permissions and administrative access.
- Separation of development and deployment configuration.

The current local Docker Compose environment separates API and PostgreSQL
configuration. The API receives `.env.api`, while PostgreSQL receives
`.env.docker`. The root `.env` file is used by the direct local development
workflow and Docker Compose variable interpolation for Grafana.

The environment files are excluded from Git and the Docker build context.
Their values must not be committed or displayed in logs.

The current AWS network foundation consists of:
- A VPC with CIDR `10.20.0.0/16`.
- One public subnet with CIDR `10.20.1.0/24`.
- An Internet Gateway and a default internet route.
- Automatic public IP assignment disabled for the subnet.
- A security group with no inbound rules and unrestricted outbound IPv4.

No AWS compute resource, load balancer, IAM role, secrets store, or TLS
certificate is currently defined in the Terraform environment.

## Options Considered

### 1. Local Environment Files

- Store development configuration in local environment files.
- Exclude environment files from Git and Docker build contexts.
- Provide an example template containing placeholders only.
- Suitable for local development, but not a complete AWS secrets strategy.

### 2. AWS Systems Manager Parameter Store

- Store application configuration and secrets as parameters.
- Use `SecureString` for sensitive values.
- Retrieve parameters at runtime through an IAM role.
- Provides a centralized option for the initial AWS deployment.

### 3. AWS Secrets Manager

- Store application credentials and secrets centrally.
- Supports managed secret lifecycle capabilities, including rotation
  integrations.
- An alternative when automated rotation or more advanced secret
  lifecycle management is required.

## Decision

### Local secrets handling

Local environment files will remain the development configuration mechanism.

The current separation is:

| File | Purpose |
|---|---|
| `.env` | Direct local development configuration and Grafana password interpolation |
| `.env.api` | API container database connection configuration |
| `.env.docker` | PostgreSQL container initialization configuration |

All environment files containing real values must remain excluded from Git
and the Docker build context.

The committed `.env.example` documents required variable names and
placeholder values only. It must never contain real credentials.

### AWS secrets management

No AWS secrets service has been selected or implemented yet. The final
selection is deferred until Module 7.4.4 confirms the compute model,
database hosting, credential lifecycle, rotation requirements, audit
requirements, and budget.

#### Option A: AWS Systems Manager Parameter Store

- `SecureString` encrypts parameter values using AWS KMS.
- Standard parameters have no additional Parameter Store charge; KMS
  usage may still incur charges.
- Parameter Store does not provide a Secrets Manager-style managed rotation
  workflow; custom automation can be built separately.
- IAM policies must restrict access to the required parameter paths.
- This option may suit static, non-rotating development configuration
  where minimizing recurring service cost is important.

KMS key consideration:

- The default AWS-managed key (`aws/ssm`) grants decryption permission
  to IAM principals in the AWS account.
- Use a customer-managed KMS key when principal-specific KMS decryption
  controls are required.
- Parameter Store IAM permissions must still restrict access to the
  required parameter paths.
- Customer-managed key cost and operational requirements must be assessed.

#### Option B: AWS Secrets Manager

- Purpose-built for credentials such as database usernames, passwords,
  API keys, and other sensitive values.
- Supports automatic rotation, including supported database integrations.
- Provides secret lifecycle and version management capabilities.
- Has recurring per-secret and API-request charges.
- This option is preferable when managed credential rotation and richer
  secret lifecycle controls justify its additional cost.

#### Selection criteria

The final service choice remains deferred until the deployment requirements
and cost constraints are documented.

- Consider Parameter Store `SecureString` for static development
  configuration that does not require automatic rotation.
- Prefer Secrets Manager for database credentials and API keys when
  rotation or richer secret lifecycle controls are required.
- Do not assume that application containers receive temporary AWS
  credentials through a runtime IAM role in the initial Docker Compose
  deployment. Any required AWS access must use a separately reviewed
  credential-delivery mechanism.
- Do not place long-term AWS access keys inside application containers.
- Grant only the minimum permissions to the explicitly selected
  identity or credential-delivery mechanism. Do not grant application
  containers direct access to the EC2 host instance profile.

### TLS and secure application access

- Public application traffic must enter through the reverse proxy on EC2.
- Public HTTP and HTTPS ingress will use TCP ports 80 and 443.
- HTTPS must terminate at the selected reverse proxy.
- Caddy is the preferred candidate; its exact version and configuration
  remain pending implementation review.
- The certificate strategy may use a public DNS name or a publicly trusted
  IP-address certificate, subject to compatibility and staging tests.
- The AWS deployment Compose configuration must not publish FastAPI
  port 8000 on public host interfaces.
- The reverse proxy may reach FastAPI through the internal Docker network
  using the Compose service name `api:8000`.
- Local development may continue using loopback HTTP endpoints.

### Network firewall and access boundaries

The accepted network design is documented in
`docs/decisions/ADR-005-network-and-access-design.md`.

- EC2 security-group ingress should allow public TCP ports 80 and 443
  only for the application entry point.
- Do not allow public inbound SSH port 22, FastAPI port 8000,
  PostgreSQL port 5432, Grafana port 3000, or Prometheus port 9090.
- PostgreSQL must remain internal to the application data network.
- Deployment-specific Docker networks must separate the reverse proxy,
  application, database, and monitoring services.
- The selected reverse proxy must not join the database or monitoring networks.
- FastAPI connects to PostgreSQL through the application data network.
- Prometheus scrapes FastAPI through the metrics network.
- Grafana accesses Prometheus through the monitoring network.
- Grafana and Prometheus remain private and use controlled
  Systems Manager port forwarding for administration.
- No public load balancer or NAT Gateway is required for the initial
  single-instance architecture unless a later decision justifies it.

The initial EC2 instance will use the existing public subnet.
Its public IPv4 assignment and address-stability approach must be
reviewed before provisioning.

The existing Terraform security group has no inbound rules and
unrestricted outbound IPv4. Do not modify it until the proposed
ingress rules and outbound dependencies have been reviewed.

The initial deployment uses one EC2 instance in one Availability Zone
and does not provide high availability.

### IAM least privilege

The initial EC2 and Docker Compose deployment must distinguish
the EC2 host identity from the application containers.

#### EC2 host identity

- Attach an EC2 instance profile with only the permissions required
  for Systems Manager administration and other explicitly approved
  host-level functions.
- Install and maintain SSM Agent and verify the required outbound
  HTTPS connectivity to regional Systems Manager endpoints.
- Require IMDSv2 for instance metadata requests as a defense-in-depth
  measure.
- Initially target IMDSv2 response hop limit 1, as specified in ADR-005.
  Do not increase it to 2 to enable application-container metadata access.
  Verify host-level Systems Manager operation and container isolation
  independently.

#### Container access to instance metadata

- Standard Docker Compose on EC2 does not provide a separate IAM role
  for each application container.
- Do not assume that the EC2 instance profile is an application-specific
  runtime identity.
- Application containers must not receive direct access to EC2 instance
  metadata or host instance-profile credentials by default.
- Implement a persistent host-level firewall restriction that prevents
  container network traffic from reaching the EC2 Instance Metadata Service.
  A Docker `DOCKER-USER` firewall rule or an equivalent reviewed mechanism
  may be evaluated during deployment implementation.
- Verify metadata access restrictions from every relevant container
  and after host or Docker networking restarts.
- Docker network segmentation and IMDSv2 are additional safeguards;
  neither should be treated as a replacement for the explicit
  container-to-metadata access restriction.

#### Deployment automation and future AWS workload access

- Keep deployment automation credentials separate from the EC2 host
  instance profile.
- Prefer short-lived, controlled credentials for deployment automation.
- Do not place long-lived AWS access keys inside application containers.
- Do not grant application containers AWS API permissions unless a
  documented application requirement justifies them.
- If an application component needs AWS services or secrets, define
  and review its credential-delivery mechanism before enabling access.
- Evaluate a protected host-side secret retrieval and delivery mechanism
  or a platform with native per-workload IAM roles, such as ECS task roles,
  if separate workload identities become necessary.
- Do not claim per-container IAM isolation while the deployment remains
  on ordinary EC2 Docker Compose.

Exact host permissions, deployment automation permissions, and any
future workload credential-delivery design remain pending implementation
and the Module 7.4.4 deployment requirements review.

### Data handling, storage, and backups

- Use synthetic project data during initial cloud deployment testing.
- Do not introduce real personal, customer, or confidential data until
  application authentication and authorization have been reviewed
  and verified.
- Encrypt EBS volumes and snapshots.
- Persist PostgreSQL, Prometheus, Grafana, and selected reverse-proxy
  state outside disposable container writable layers.
- Protect the selected reverse proxy's certificates, private keys,
  configuration, and renewal state.
- If Caddy is selected, persist `/data` on EBS-backed storage because
  it contains critical certificate and private-key material.
- If Caddy is selected, consider persistent `/config` storage to support
  configuration recovery; it does not replace `/data`.
- If another reverse proxy is selected, define equivalent persistent
  storage and protected backup requirements before implementation.
- Define database backup, snapshot, restoration, and recovery procedures
  before deployment.
- Protect secrets, private keys, backups, and logs from unauthorized access.
- Review application responses, documentation endpoints, metrics,
  container logs, and backup files for unintended sensitive-data exposure.

Encryption at rest and persistent storage do not replace access controls,
backup protection, or restoration testing.

## Rationale

- Separating local environment files reduces unnecessary sharing of
  application and database configuration.
- EC2 with Docker Compose reuses the existing ReliantOps implementation.
- Restricting public ingress to the reverse proxy reduces unnecessary
  network exposure.
- Deployment-specific Docker networks limit unnecessary communication
  between the proxy, application, database, and monitoring services.
- Systems Manager avoids reliance on publicly exposed SSH.
- EBS encryption, protected certificate state, and tested backups
  improve the protection and recoverability of persistent data.
- The EC2 host instance profile avoids storing long-term AWS credentials
  for approved host-level operations. It does not provide per-container
  IAM isolation; application workload access requires a separate design.
- Deferring secrets-service, KMS, and exact egress choices prevents
  premature implementation before deployment requirements are known.

## Consequences

### Positive

- Establishes a consistent local secrets-handling approach.
- Aligns application security with the accepted EC2 deployment architecture.
- Defines public HTTPS ingress and private internal service boundaries.
- Documents separated Docker network requirements for AWS deployment.
- Establishes Systems Manager administration and least-privilege IAM
  as deployment requirements.
- Requires encryption and protection of persistent data and certificate state.
- Establishes safeguards for initial deployment data.

### Trade-offs

- A public EC2 instance remains reachable on TCP ports 80 and 443.
- A single-instance deployment has a single point of failure.
- EBS volumes and snapshots require encryption, backup, and recovery planning.
- The selected reverse proxy's certificate, private-key, and required
  configuration state must persist across container replacement
  and instance recovery.
- Session Manager requires instance IAM configuration, SSM Agent,
  and outbound endpoint connectivity.
- Unrestricted outbound IPv4 remains a security limitation until reviewed.
- Retrieving secrets from either candidate AWS service requires an
  approved AWS identity and a reviewed credential-delivery integration;
  ordinary Docker Compose does not provide per-container IAM roles.
- TLS implementation depends on the selected reverse proxy and
  verified certificate strategy.
- Deployment automation, EC2 host, and any future workload identities
  require separately scoped permissions and policy management.

## Implementation Status

### Verified locally

- API and database use separate environment files.
- API container receives `DATABASE_URL` through `.env.api`.
- PostgreSQL receives its initialization variables through `.env.docker`.
- PostgreSQL does not receive the API's `DATABASE_URL`.
- Real environment files are excluded from Git; `.env.example` is a
  placeholder-only template permitted in Git.
- Environment files are excluded from the Docker build context.
- API-to-database connectivity was verified.
- API health endpoint returned HTTP 200.
- Compose services were verified running and healthy where applicable.

### Accepted architecture and network decisions

- ADR-004 selects one EC2 instance running Docker Compose.
- ADR-005 establishes the initial network and access boundaries.
- Public ingress is limited by design to reverse-proxy TCP ports 80 and 443.
- API, database, and monitoring services are not intended for direct
  public access.
- Deployment-specific Docker network segmentation is required.
- Systems Manager is the preferred EC2 administration mechanism.
- Cost and private-data safeguards are documented.

### Pending AWS implementation

- EC2 instance, host-level instance profile, SSM Agent, and minimum
  required Systems Manager permissions.
- Require IMDSv2 and explicitly configure the initial deployment's
  PUT-response hop limit to 1, consistent with ADR-005.
- Implement a persistent host-level restriction blocking application-container
  access to the EC2 Instance Metadata Service.
- Verification of metadata-access restrictions from every relevant
  container, including after host or Docker networking restarts.
- Verify application containers do not use privileged mode, host networking,
  host PID namespaces, unnecessary Linux capabilities, or Docker socket access.
- Document and separately test any approved exception and its IMDS protection.
- Separate deployment automation credentials from the EC2 host identity.
- Any justified application workload AWS permissions and credential-delivery
  mechanism, designed and reviewed before access is enabled. Ordinary
  Docker Compose does not provide per-container IAM roles.
- Public IPv4 assignment and address-stability strategy.
- TCP 80 and 443 inbound security-group rules.
- Pinned reverse-proxy version and HTTPS configuration.
- Domain-based or IP-based certificate issuance and staging validation.
- Deployment-specific Docker networks and connectivity tests.
- Private monitoring access through Systems Manager port forwarding.
- Encrypted EBS volumes and snapshots.
- Persistent certificate and private-key storage for the selected
  reverse proxy. If Caddy is selected, persist `/data` and assess
  `/config` persistence as specified in ADR-005.
- Database backup, restoration, and recovery verification.
- Outbound traffic review and least-privilege egress policy.
- AWS secrets-service and KMS selection after Module 7.4.4 requirements
  are established.

The accepted ADRs describe architecture and requirements; they do not
mean that AWS resources or controls have been implemented.

No AWS application compute or deployment resources have been provisioned.

## Future Considerations

The final TLS, firewall, and IAM implementation must be aligned with the
selected AWS deployment architecture.

The final AWS secrets service selection will be made after Module 7.4.4
confirms database hosting, credential lifecycle, rotation requirements,
audit requirements, and budget.

Security controls should be validated after deployment through Terraform
review, configuration inspection, and connectivity tests.


## References

- AWS Systems Manager Parameter Store:
  https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html
- Restricting decryption of SecureString parameter values:
  https://docs.aws.amazon.com/systems-manager/latest/userguide/ps-restrict-decryption.html
- AWS Systems Manager pricing:
  https://aws.amazon.com/systems-manager/pricing/
- AWS Secrets Manager rotation:
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html
- AWS Secrets Manager pricing:
  https://aws.amazon.com/secrets-manager/pricing/

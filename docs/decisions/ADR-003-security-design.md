# ADR-003: Security Design

## Status

Proposed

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
- Use temporary AWS credentials provided by the runtime IAM role.
- Do not place long-term AWS access keys inside application containers.
- Grant the runtime identity access only to the required parameters or
  secrets for its environment.

### TLS and secure application access

- Any publicly accessible application endpoint must use HTTPS.
- TLS must terminate at the selected public ingress component or an
  appropriately configured reverse proxy.
- The API's internal port `8000` must not be exposed directly to the public
  internet.
- Certificate provisioning and TLS termination implementation remain
  pending the deployment entry-point decision.
- Local development may continue using loopback HTTP endpoints.

### Network firewall and access boundaries

- PostgreSQL port `5432` must not be publicly accessible.
- The API port `8000` must not be directly exposed to the public internet.
- If a public load balancer or reverse proxy is selected, public ingress
  should be restricted to the required client-facing ports.
- Application-to-database access should be limited to the application
  workload's security group or equivalent network identity.
- Administrative access should prefer AWS Systems Manager Session Manager
  over publicly exposed SSH when an EC2-based design is selected.
- Outbound traffic should be reviewed and restricted to required
  destinations after deployment dependencies are identified.

The existing Terraform security group will remain unchanged until the
compute and ingress architecture is selected.

### IAM least privilege

- Use separate identities for deployment automation and application runtime.
- Assign workload-specific IAM roles instead of embedding long-term
  access keys in containers.
- Grant the runtime role only the permissions required by the application.
- Restrict access to only the ReliantOps environment-specific parameters or
  secrets required by the workload.
- Restrict KMS decrypt permissions to the required key when a customer-managed
  key is selected.
- Avoid wildcard administrative permissions for application workloads.

The exact IAM roles and policies remain pending the compute and deployment
model.

## Rationale

- Separating local environment files reduces unnecessary sharing of
  application and database configuration.
- Parameter Store and Secrets Manager provide different cost, rotation,
  and lifecycle trade-offs; the final service will be selected after
  deployment requirements are known.
- HTTPS protects client-to-application traffic.
- Restricting database and API ingress reduces unnecessary network exposure.
- Runtime IAM roles avoid distributing long-term AWS credentials.
- Deferring deployment-specific rules avoids creating firewall or IAM
  permissions before their actual requirements are known.

## Consequences

### Positive

- Establishes a consistent local secrets-handling approach.
- Documents candidate AWS secrets services and criteria for selecting one.
- Establishes HTTPS as the requirement for public application access.
- Defines network boundaries for application and database traffic.
- Establishes least-privilege IAM as a deployment requirement.
- Avoids premature exposure of AWS network resources.

### Trade-offs

- Retrieving secrets from either AWS service requires runtime IAM
  authorization and AWS integration.
- TLS implementation depends on the final ingress architecture.
- Restricting outbound traffic requires understanding deployment
  dependencies.
- Separate deployment and runtime identities introduce additional
  configuration and policy management.

## Implementation Status

### Verified locally

- API and database use separate environment files.
- API container receives `DATABASE_URL` through `.env.api`.
- PostgreSQL receives its initialization variables through `.env.docker`.
- PostgreSQL does not receive the API's `DATABASE_URL`.
- Real environment files are excluded from Git; `.env.example` is a
  placeholder-only template that is permitted in Git.
- Environment files are excluded from the Docker build context.
- API-to-database connectivity was verified.
- API health endpoint returned HTTP 200.
- Compose services were verified running and healthy where applicable.

### Pending AWS implementation

- AWS secrets-service resources and encryption configuration (service selection deferred to Module 7.4.4).
- Runtime IAM role and least-privilege policy.
- Deployment automation IAM permissions.
- TLS certificate and HTTPS ingress.
- Compute and application security-group attachment.
- Database network access restrictions.
- Administrative access configuration.
- Outbound traffic review and restrictions.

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

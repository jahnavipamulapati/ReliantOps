# ReliantOps - Terraform Infrastructure

## Overview

This directory contains the Terraform configuration used to provision and manage the AWS infrastructure for the ReliantOps project.

The infrastructure provides a foundational AWS networking environment for future application deployment and cloud reliability operations.

## Technology Stack

- Terraform >= 1.10
- AWS Provider ~> 6.0
- AWS Region: eu-north-1 (Stockholm)
- Infrastructure as Code: Terraform

## Directory Structure

```text
infrastructure/
└── terraform/
    ├── README.md
    ├── environments/
    │   └── dev/
    │       ├── versions.tf
    │       ├── providers.tf
    │       ├── variables.tf
    │       ├── main.tf
    │       ├── subnet.tf
    │       ├── internet_gateway.tf
    │       ├── route_table.tf
    │       ├── security_group.tf
    │       ├── outputs.tf
    │       └── .terraform.lock.hcl
    └── modules/
```

## Infrastructure Components

The development environment contains AWS networking resources.

| Component | Configuration |
|---|---|
| VPC | 10.20.0.0/16 |
| Subnet | 10.20.1.0/24 |
| Availability Zone | eu-north-1a |
| Internet Gateway | Attached to VPC |
| Route Table | Custom route table |
| Default Route | 0.0.0.0/0 |
| Security Group | No ingress rules; all IPv4 egress |

### Networking

- VPC DNS support and DNS hostnames are enabled.
- Automatic public IPv4 assignment is disabled for the subnet.
- An Internet Gateway is attached to the VPC.
- A default route (0.0.0.0/0) directs traffic to the Internet Gateway.
- The subnet is associated with the configured route table.

Note: An Internet Gateway route alone does not make an instance publicly reachable. A suitable public IP address and security configuration are also required.

### Security

The development security group currently has:

- No inbound (ingress) rules.
- Outbound (egress) access for all IPv4 protocols.
- Resource tags for project identification and management.

## Resource Tagging

Resources use consistent tags:

- Name
- Project
- Environment
- ManagedBy = Terraform

## Terraform Workflow

Run Terraform commands from the development environment directory:

```bash
cd infrastructure/terraform/environments/dev
```

### Initialize

```bash
terraform init
```

Initializes the working directory and downloads the required providers.

### Format

```bash
terraform fmt -recursive
```

Formats Terraform configuration files.

### Validate

```bash
terraform validate
```

Checks the Terraform configuration for syntax and configuration errors.

### Plan

```bash
terraform plan
```

Refreshes infrastructure information and previews proposed changes.

Review the execution plan carefully before applying infrastructure changes.

### Apply

```bash
terraform apply
```

Applies the reviewed infrastructure changes.

Do not run this command without reviewing the plan and considering potential AWS costs.

### Destroy

```bash
terraform destroy
```

Destroys Terraform-managed infrastructure.

This is a destructive operation. Review the proposed destruction carefully and confirm that resources are no longer required before proceeding.

## Terraform Outputs

The development configuration exposes six outputs:

- VPC ID
- VPC CIDR block
- Subnet ID
- Internet Gateway ID
- Route Table ID
- Security Group ID

These outputs can be used by subsequent infrastructure and application deployment stages.

## State and Security Considerations

- Terraform state files must not be committed to Git.
- Terraform execution plan files must not be committed.
- The `.terraform/` working directory must not be committed.
- `.terraform.lock.hcl` should remain version-controlled.
- AWS credentials must not be hardcoded into Terraform files.
- State files and plans should be handled securely.

## Current Implementation Status

The development networking infrastructure has been deployed to AWS.

Terraform state currently manages seven infrastructure resources.

A subsequent Terraform plan refreshed infrastructure information but encountered an AWS IAM permission error involving `ec2:DescribeSecurityGroupRules`.

This is a read-permission issue. The required IAM permission should be reviewed before attempting another plan.

No infrastructure changes were made by that failed plan.

## Future Enhancements

Potential improvements for subsequent ReliantOps modules:

- Reusable Terraform modules.
- Environment-specific configurations.
- More restrictive security group rules.
- Remote state management and state locking.
- Infrastructure monitoring and operational automation.
- CI/CD integration for Terraform validation and deployment.

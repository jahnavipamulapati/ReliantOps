resource "aws_security_group" "reliantops" {
  name        = "${var.project_name}-${var.environment}-sg"
  description = "Baseline security group for ReliantOps"
  vpc_id      = aws_vpc.reliantops.id

  tags = {
    Name        = "${var.project_name}-${var.environment}-sg"
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

resource "aws_vpc_security_group_egress_rule" "reliantops_ipv4" {
  security_group_id = aws_security_group.reliantops.id
  description       = "Allow outbound IPv4 traffic"
  ip_protocol       = "-1"
  cidr_ipv4         = "0.0.0.0/0"
}

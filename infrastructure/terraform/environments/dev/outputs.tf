output "vpc_id" {
  description = "ID of the ReliantOps VPC"
  value       = aws_vpc.reliantops.id
}

output "vpc_cidr" {
  description = "CIDR block of the ReliantOps VPC"
  value       = aws_vpc.reliantops.cidr_block
}

output "public_subnet_id" {
  description = "ID of the ReliantOps public subnet"
  value       = aws_subnet.reliantops_public.id
}

output "internet_gateway_id" {
  description = "ID of the ReliantOps Internet Gateway"
  value       = aws_internet_gateway.reliantops.id
}

output "public_route_table_id" {
  description = "ID of the ReliantOps public route table"
  value       = aws_route_table.reliantops_public.id
}

output "security_group_id" {
  description = "ID of the ReliantOps security group"
  value       = aws_security_group.reliantops.id
}

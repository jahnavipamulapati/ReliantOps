resource "aws_route_table" "reliantops_public" {
  vpc_id = aws_vpc.reliantops.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.reliantops.id
  }

  tags = {
    Name        = "${var.project_name}-${var.environment}-public-rt"
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

resource "aws_route_table_association" "reliantops_public" {
  subnet_id      = aws_subnet.reliantops_public.id
  route_table_id = aws_route_table.reliantops_public.id
}

resource "aws_internet_gateway" "reliantops" {
  vpc_id = aws_vpc.reliantops.id

  tags = {
    Name        = "${var.project_name}-${var.environment}-igw"
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

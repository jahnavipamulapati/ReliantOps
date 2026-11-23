variable "project_name" {
  description = "Name of the ReliantOps project"
  type        = string
  default     = "reliantops"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  description = "CIDR block for the ReliantOps VPC"
  type        = string
  default     = "10.20.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the public subnet"
  type        = string
  default     = "10.20.1.0/24"
}

variable "availability_zone" {
  description = "Availability Zone for the ReliantOps subnet"
  type        = string
  default     = "eu-north-1a"
}

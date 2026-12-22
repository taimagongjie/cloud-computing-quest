variable "aws_region" {
  type        = string
  description = "AWS 区域，默认宁夏 cn-northwest-1"
  default     = "cn-northwest-1"
}

variable "vpc_cidr" {
  type        = string
  description = "VPC CIDR 块"
  default     = "10.0.0.0/16"
}

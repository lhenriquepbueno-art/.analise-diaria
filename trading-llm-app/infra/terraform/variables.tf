variable "aws_region"    { default = "us-east-1" }
variable "app_name"      { default = "trading-llm" }
variable "environment"   { default = "production" }
variable "instance_type" { default = "t3.medium" }  # 2 vCPU, 4GB RAM
variable "key_name"      { description = "EC2 Key Pair name" }
variable "domain_name"   { description = "Seu domínio (ex: api.meuapp.com)" }

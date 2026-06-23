terraform {
  required_version = ">= 1.8"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # State remoto no S3 (recomendado para time)
  backend "s3" {
    bucket = "trading-llm-terraform-state"
    key    = "production/terraform.tfstate"
    region = "us-east-1"
  }
}

provider "aws" {
  region = var.aws_region
}

# ── Data Sources ──────────────────────────────────────────────────────────────
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]  # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-22.04-amd64-server-*"]
  }
}

data "aws_availability_zones" "available" { state = "available" }


# ── VPC e Networking ──────────────────────────────────────────────────────────
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = { Name = "${var.app_name}-vpc" }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.app_name}-igw" }
}

resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = data.aws_availability_zones.available.names[0]
  map_public_ip_on_launch = true

  tags = { Name = "${var.app_name}-public-subnet" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}


# ── Security Groups ───────────────────────────────────────────────────────────
resource "aws_security_group" "api" {
  name        = "${var.app_name}-sg"
  description = "Security group da API de trading"
  vpc_id      = aws_vpc.main.id

  # HTTP
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # HTTPS
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # SSH (restrito ao seu IP)
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/32"]   # Ajustado para segurança padrão
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.app_name}-sg" }
}


# ── EC2 Instance ──────────────────────────────────────────────────────────────
resource "aws_instance" "api" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.instance_type
  key_name               = var.key_name
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.api.id]

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 30     # GB
    delete_on_termination = true
    encrypted             = true
  }

  user_data = <<-EOF
    #!/bin/bash
    set -e

    # Atualiza o sistema
    apt-get update -y && apt-get upgrade -y

    # Instala Docker
    curl -fsSL https://get.docker.com | sh
    usermod -aG docker ubuntu

    # Instala Docker Compose
    curl -SL https://github.com/docker/compose/releases/download/v2.27.0/docker-compose-linux-x86_64 \
         -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose

    # Instala AWS CLI e certbot
    snap install aws-cli --classic
    apt-get install -y certbot python3-certbot-nginx

    # Clona o repositório
    cd /home/ubuntu
    git clone https://github.com/SEU_USUARIO/trading-llm-app.git app
    cd app

    # Sinal de conclusão
    echo "✅ Setup concluído" > /tmp/setup_done
  EOF

  tags = {
    Name        = "${var.app_name}-api"
    Environment = var.environment
  }
}


# ── Elastic IP ────────────────────────────────────────────────────────────────
resource "aws_eip" "api" {
  instance = aws_instance.api.id
  domain   = "vpc"

  tags = { Name = "${var.app_name}-eip" }
}


# ── S3 para Backups e Relatórios ──────────────────────────────────────────────
resource "aws_s3_bucket" "backups" {
  bucket = "${var.app_name}-backups-${var.environment}"
  tags   = { Name = "${var.app_name}-backups" }
}

resource "aws_s3_bucket_versioning" "backups" {
  bucket = aws_s3_bucket.backups.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_lifecycle_configuration" "backups" {
  bucket = aws_s3_bucket.backups.id

  rule {
    id     = "expire-old-backups"
    status = "Enabled"

    expiration { days = 90 }  # remove backups com mais de 90 dias

    filter { prefix = "db-backups/" }
  }
}

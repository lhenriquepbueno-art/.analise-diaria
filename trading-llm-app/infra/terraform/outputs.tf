output "instance_public_ip" {
  description = "IP público da instância EC2"
  value       = aws_eip.api.public_ip
}

output "instance_id" {
  description = "ID da instância EC2"
  value       = aws_instance.api.id
}

output "s3_bucket" {
  description = "Bucket S3 para backups"
  value       = aws_s3_bucket.backups.bucket
}

output "api_url" {
  description = "URL base da API"
  value       = "https://${var.domain_name}"
}

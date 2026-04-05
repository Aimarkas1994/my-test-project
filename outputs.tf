output "vpc_id" {
  description = "ID of the VPC."
  value       = aws_vpc.main.id
}

output "public_subnet_id" {
  description = "ID of the public subnet."
  value       = aws_subnet.public.id
}

output "private_subnet_id" {
  description = "ID of the private subnet."
  value       = aws_subnet.private.id
}

output "security_group_id" {
  description = "ID of the security group attached to the EC2 instance."
  value       = aws_security_group.web.id
}

output "instance_id" {
  description = "ID of the EC2 instance."
  value       = aws_instance.web.id
}

output "instance_public_ip" {
  description = "Public IP address of the EC2 instance."
  value       = aws_instance.web.public_ip
}

output "instance_public_dns" {
  description = "Public DNS name of the EC2 instance."
  value       = aws_instance.web.public_dns
}

output "website_url" {
  description = "Base URL for the deployed Flask app."
  value       = "http://${aws_instance.web.public_dns}"
}

output "users_api_url" {
  description = "Users endpoint for the deployed Flask app."
  value       = "http://${aws_instance.web.public_dns}/users"
}

output "app_clone_path" {
  description = "Location on the EC2 instance where the Flask project repository is cloned."
  value       = var.app_clone_path
}

variable "aws_region" {
  description = "AWS region where Terraform will create the resources."
  type        = string
}

variable "project_name" {
  description = "Short name used in resource names and tags."
  type        = string
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC."
  type        = string
}

variable "public_subnet_cidr" {
  description = "CIDR block for the public subnet."
  type        = string
}

variable "private_subnet_cidr" {
  description = "CIDR block for the private subnet."
  type        = string
}

variable "instance_type" {
  description = "EC2 instance type for the public web server. Use a free-tier-eligible type such as t3.micro when possible."
  type        = string
}

variable "key_name" {
  description = "Optional AWS EC2 key pair name for SSH access. Leave null if you do not want to attach a key pair yet."
  type        = string
  default     = null
}

variable "http_ingress_cidr" {
  description = "CIDR block allowed to reach HTTP port 80."
  type        = string
}

variable "ssh_ingress_cidr" {
  description = "CIDR block allowed to reach SSH port 22. For safety, use your own public IP with /32 when possible."
  type        = string
}

variable "app_repo_url" {
  description = "Public Git repository URL cloned onto the EC2 instance during boot so the infrastructure is tied to the existing Flask app repository."
  type        = string
}

variable "app_clone_path" {
  description = "Directory on the EC2 instance where the app repository will be cloned."
  type        = string
}

variable "app_service_name" {
  description = "Systemd service name used to run the Flask app on the EC2 instance."
  type        = string
  default     = "flask-users-api"
}

variable "tags" {
  description = "Extra tags to apply to every resource."
  type        = map(string)
  default     = {}
}

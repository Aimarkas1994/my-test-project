# Beginner Terraform Project for AWS

This repository includes a beginner-friendly Terraform project that creates a small AWS environment and deploys the Flask users API from this repo onto an EC2 instance.

## What gets created

- 1 VPC
- 1 public subnet
- 1 private subnet
- 1 internet gateway
- 1 public route table
- 1 private route table
- 1 security group that allows HTTP (`80`) and SSH (`22`)
- 1 EC2 instance in the public subnet
- tags on all taggable resources

The EC2 instance clones this GitHub repository during startup, installs the Python dependencies, and runs the Flask app as a `systemd` service on port `80`.

---

## Project files

### Terraform files

- `main.tf`  
  Main Terraform resources: provider, VPC, subnets, internet gateway, route tables, security group, and EC2 instance.

- `variables.tf`  
  Input variables you can customize, such as region, CIDR ranges, instance type, SSH settings, and the Git repo URL to clone onto EC2.

- `outputs.tf`  
  Values Terraform prints after deployment, including the instance public IP, DNS name, the root app URL, and the `/users` API URL.

- `terraform.tfvars.example`  
  Example values you can copy into your own `terraform.tfvars` file.

- `user_data.sh.tftpl`  
  The EC2 startup script template. It installs Git and Python, clones this repo, creates a virtual environment, installs dependencies, and starts the Flask app as a service.

### Documentation files

- `README.md`  
  This step-by-step beginner guide.

- `SUMMARY.md`  
  A plain-language explanation of the AWS architecture.

- `index.html`  
  A dark-themed architecture infographic you can open in your browser locally.

### Application files already in the repo

- `app.py`  
  The Flask users API.

- `requirements.txt`  
  Python dependencies for the Flask app.

- `tests/test_app.py`  
  Automated tests for the Flask app.

---

## Important beginner note about cost

This Terraform project is written to be **free-tier friendly**, not cost-proof.

For example, the sample values use `t3.micro`, which is commonly used for AWS Free Tier eligible EC2 usage. But AWS billing depends on things like:

- whether your AWS account is eligible for Free Tier benefits
- how many hours you run the instance
- whether you stay within storage and network limits
- whether your region and account qualify for the current free offer

So: **always check AWS pricing and your Free Tier status before running `terraform apply`.**

---

## Before you begin

You need:

- an AWS account
- Terraform installed
- the AWS CLI installed (recommended)
- permissions to create VPC, subnet, route table, security group, and EC2 resources

Optional but helpful:

- an EC2 key pair if you want SSH access

---

## Step 1: Configure AWS credentials

Terraform needs AWS credentials so it can create resources.

### Option A: Use `aws configure`

This is the easiest option for beginners.

```bash
aws configure
```

AWS CLI will ask for:

- AWS Access Key ID
- AWS Secret Access Key
- default region
- default output format

This usually writes credentials to:

- `~/.aws/credentials`
- `~/.aws/config`

### Option B: Use environment variables

```bash
export AWS_ACCESS_KEY_ID="your-access-key-id"
export AWS_SECRET_ACCESS_KEY="your-secret-access-key"
export AWS_DEFAULT_REGION="us-east-1"
```

---

## Step 2: Create your variables file

Copy the example file:

```bash
cp terraform.tfvars.example terraform.tfvars
```

Then edit `terraform.tfvars`.

Example:

```hcl
aws_region          = "us-east-1"
project_name        = "beginner-terraform-demo"
vpc_cidr            = "10.0.0.0/16"
public_subnet_cidr  = "10.0.1.0/24"
private_subnet_cidr = "10.0.2.0/24"
instance_type       = "t3.micro"
key_name            = "my-aws-keypair"
http_ingress_cidr   = "0.0.0.0/0"
ssh_ingress_cidr    = "203.0.113.10/32"
app_repo_url        = "https://github.com/Aimarkas1994/my-test-project.git"
app_clone_path      = "/opt/beginner-terraform-demo"
app_service_name    = "flask-users-api"

tags = {
  Environment = "dev"
  Owner       = "your-name"
  ManagedFor  = "learning"
}
```

### SSH safety tip

For learning, you *can* allow SSH from anywhere:

```hcl
ssh_ingress_cidr = "0.0.0.0/0"
```

But this is safer:

```hcl
ssh_ingress_cidr = "203.0.113.10/32"
```

That means only your public IP can SSH into the server.

---

## Step 3: Initialize Terraform

Run:

```bash
terraform init
```

What this does:

- downloads the AWS provider
- prepares the project directory
- creates local Terraform metadata files

---

## Step 4: Review the plan

Run:

```bash
terraform plan
```

What this does:

- shows everything Terraform wants to create
- lets you review before anything changes in AWS
- does not create resources yet

---

## Step 5: Apply the infrastructure

Run:

```bash
terraform apply
```

Terraform will ask for confirmation.

Type:

```text
yes
```

Then Terraform will create the resources in AWS.

---

## Step 6: Read the outputs

After apply, Terraform prints helpful values such as:

- `instance_public_ip`
- `instance_public_dns`
- `website_url`
- `users_api_url`
- `vpc_id`
- `public_subnet_id`
- `private_subnet_id`

Open `website_url` in a browser. You should see the Flask app landing page.

Then try the API endpoint:

```bash
curl http://YOUR_PUBLIC_DNS/users
```

Create a user:

```bash
curl -X POST http://YOUR_PUBLIC_DNS/users \
  -H 'Content-Type: application/json' \
  -d '{"name":"Alice","email":"alice@example.com"}'
```

---

## Step 7: SSH into the instance (optional)

If you set a real `key_name`, connect like this:

```bash
ssh -i /path/to/your-key.pem ec2-user@<instance-public-ip>
```

Once connected, useful checks are:

```bash
ls -la /opt/beginner-terraform-demo
systemctl status flask-users-api
curl http://127.0.0.1/users
```

---

## How the Flask app is deployed

During EC2 startup, the user-data script does this:

1. installs Git and Python
2. clones this repository onto the EC2 instance
3. creates a virtual environment
4. installs `requirements.txt`
5. creates a `systemd` service
6. starts the Flask app on port `80`

That means the Terraform project now does more than create network infrastructure: it also brings up the app automatically.

---

## Why the EC2 image changed

The earlier Terraform draft used Amazon Linux 2 as a simple placeholder. To run the current Flask app in this repo more safely, this version now uses the latest Amazon Linux 2023 AMI from AWS Systems Manager public parameters.

That keeps the example simple while also matching the current Python requirements of the app.

---

## Destroy everything later

Before you destroy the environment, use this quick checklist:

### Terraform destroy safety checklist

- make sure you no longer need the EC2 instance or the SQLite data on it
- make sure no one is actively using the app URL
- save any values you still want from `terraform output`
- confirm you are in the correct AWS account and region
- remember that `terraform destroy` removes the infrastructure managed by these Terraform files

When you are ready:

```bash
terraform destroy
```

Terraform will ask for confirmation before removing resources.

This matters because AWS resources can cost money if you leave them running.

---

## Beginner tips

- Run `terraform plan` before `terraform apply`
- Keep your first deployment small and simple
- Restrict SSH to your own IP if possible
- Double-check the instance type in `terraform.tfvars`
- Destroy test resources when you are finished

---

## Good next steps after this

Once you understand this project, you could add:

- a NAT gateway for private subnet outbound access
- an Application Load Balancer
- an RDS database instead of SQLite
- HTTPS with ACM and a load balancer
- CI/CD deployment from GitHub Actions

# Detailed Project Implementation Notes

This document explains, in detail, what was built in this repository, how the work evolved, what files were added or changed, how the infrastructure and app fit together, and what was verified.

---

## 1. What this repository now contains

This repository now combines two related pieces of work:

1. a simple Flask users API backed by SQLite
2. a beginner Terraform project that creates AWS infrastructure and deploys that Flask app onto an EC2 instance

That means the repository is no longer just application code. It is now both:

- an application repository
- an infrastructure-as-code learning project

---

## 2. The Flask application work

The application started as a simple Flask REST API and was later upgraded to use SQLite through Flask-SQLAlchemy.

### Current app behavior

The Flask app now provides:

- `GET /`  
  a simple landing page confirming that the Flask app is running

- `GET /users`  
  returns all users in JSON format

- `POST /users`  
  creates a new user with `name` and `email`

### Database model

The app uses a `User` model with:

- `id`
- `name`
- `email`

The database is SQLite-backed and stored in the Flask `instance/` directory when run locally.

### Validation behavior

The API checks that:

- the request body is JSON
- the JSON body is an object
- `name` exists and is not blank
- `email` exists and is not blank
- duplicate emails are rejected

### Why the root route was added

A `/` route was added so that when the app is deployed on EC2 and you open the instance in a browser, you immediately see a friendly confirmation page rather than just an API-only endpoint.

---

## 3. The AWS Terraform infrastructure work

A beginner Terraform project was added to create a small AWS environment.

### Infrastructure created by Terraform

The Terraform project creates:

- a VPC
- one public subnet
- one private subnet
- an internet gateway
- a public route table
- a private route table
- a security group allowing HTTP and SSH inbound
- one EC2 instance in the public subnet

### Why the project includes both a public and private subnet

Only the public subnet is actively used right now, because the EC2 instance must be reachable from the internet.

The private subnet is included because it teaches the standard AWS pattern of separating public-facing resources from internal-only resources.

### Security group behavior

The security group allows inbound:

- port `80` for HTTP
- port `22` for SSH

It allows outbound internet access so the EC2 instance can install packages and clone the repository.

---

## 4. How the Terraform project ties into the Flask app

This repository was intentionally tied together so the infrastructure project is not separate from the application.

### Startup behavior on EC2

When Terraform creates the EC2 instance, it passes a startup script through `user_data`.

That script does the following:

1. installs Git and Python
2. clones this repository onto the EC2 instance
3. creates a Python virtual environment
4. installs the app dependencies from `requirements.txt`
5. creates a `systemd` service for the Flask app
6. starts the Flask app on port `80`

### Result

After a successful Terraform deployment, the EC2 instance should directly run the Flask app from this repository.

This is more useful than a placeholder landing page because it proves:

- the network is working
- the instance is reachable
- the app is installed
- the app is running
- the API endpoints are live

---

## 5. Why the AMI changed from Amazon Linux 2 to Amazon Linux 2023

The original infrastructure request asked for Amazon Linux 2.

However, the current Flask app in this repository uses newer Python package requirements, and Amazon Linux 2023 is a better fit for those requirements in a straightforward beginner setup.

To keep the project simple and more compatible with the app runtime, the Terraform configuration was adjusted to use the latest Amazon Linux 2023 AMI from AWS Systems Manager public parameters.

### Why this was the practical choice

It avoided:

- manual Python bootstrapping complexity
- awkward compatibility workarounds
- a more fragile beginner experience

So the final result stays true to the spirit of the project while making the automated deployment more realistic.

---

## 6. Cost-related decisions

A specific effort was made to keep the deployment free-tier friendly.

### What was done

- the sample instance type is `t3.micro`
- no load balancer was added
- no NAT gateway was added
- no RDS database was added
- no extra paid networking components were added

### Important limitation

This does **not** guarantee a $0 deployment.

Real AWS cost depends on:

- your AWS account status
- your Free Tier eligibility
- whether you have AWS credits
- how long resources are left running
- region-specific pricing
- whether you exceed free limits

That is why the README now clearly explains that the setup is free-tier friendly, but not cost-guaranteed.

---

## 7. Files added or updated

Below is the current meaning of the main project files.

### Application files

- `app.py`  
  Flask application with:
  - root landing page
  - `/users` GET endpoint
  - `/users` POST endpoint
  - SQLite model support through Flask-SQLAlchemy

- `requirements.txt`  
  Python dependencies for the Flask app.

- `tests/test_app.py`  
  Test suite for the Flask app, including the root route and users API behavior.

### Terraform files

- `main.tf`  
  Core AWS resources and deployment wiring.

- `variables.tf`  
  Input variables for region, VPC CIDRs, instance type, security settings, app repo path, and tags.

- `outputs.tf`  
  Useful deployment outputs such as public DNS, public IP, and `/users` endpoint URL.

- `terraform.tfvars.example`  
  Example values users can copy into a real `terraform.tfvars` file.

- `user_data.sh.tftpl`  
  The EC2 bootstrap script template that installs and starts the Flask app.

- `.terraform.lock.hcl`  
  Provider lock file generated by Terraform after initialization.

### Documentation files

- `README.md`  
  Beginner step-by-step deployment guide.

- `SUMMARY.md`  
  Plain-language AWS architecture explanation.

- `index.html`  
  Dark-themed architecture infographic.

- `IMPLEMENTATION_DETAILS.md`  
  This document.

### Repo hygiene files

- `.gitignore`  
  Updated to exclude local virtualenvs, Terraform state files, local instance data, and OMX state.

---

## 8. Verification performed

The following verification steps were run during the work:

### Python application verification

- Python bytecode compilation for app and tests
- unit tests via:

```bash
python -m unittest discover -s tests -v
```

### Terraform verification

- formatting:

```bash
terraform fmt -recursive
```

- initialization:

```bash
terraform init -backend=false
```

- validation:

```bash
terraform validate
```

### Verification result

The Flask tests passed, and the Terraform configuration validated successfully.

### What was not verified live

A real `terraform apply` was **not** run against a live AWS account from this environment.

That means these parts were not live-tested end-to-end here:

- actual EC2 creation in AWS
- user-data execution on a real instance
- final public DNS reachability from an AWS deployment

---

## 9. GitHub work completed

The repository was uploaded to GitHub and then updated again after the Terraform deployment work.

### Repository

- `https://github.com/Aimarkas1994/my-test-project`

### What was intentionally excluded

Some local-only files were intentionally not published, such as:

- local OMX state
- local runtime artifacts
- unrelated scratch files like `hello.py`

That kept the repository focused on the application and Terraform work.

---

## 10. What a beginner should do next

If you are using this repository for learning, the easiest next path is:

1. read `README.md`
2. read `SUMMARY.md`
3. open `index.html` in your browser to see the architecture diagram
4. copy `terraform.tfvars.example` to `terraform.tfvars`
5. configure AWS credentials
6. run `terraform init`
7. run `terraform plan`
8. if the cost and plan look acceptable, run `terraform apply`
9. test the deployed app with the root URL and `/users`
10. run `terraform destroy` when finished

---

## 11. Remaining limitations and risks

This repository is a strong beginner starter project, but it still has limitations.

### App limitations

- SQLite is local to the EC2 instance
- if the instance is destroyed, the database data is lost
- there is no authentication
- there is no HTTPS yet
- there is no production-grade WSGI server or reverse proxy

### Infrastructure limitations

- no NAT gateway for the private subnet
- no load balancer
- no auto scaling
- no RDS database
- no domain name or TLS certificate

### Operational limitations

- deployment depends on instance startup script success
- no CI/CD workflow yet
- no live monitoring or logging setup beyond the system service itself

---

## 12. Final state of the project

At this point, the repository has been turned into a complete beginner demo that includes:

- a working Flask users API
- SQLite persistence
- automated tests
- Terraform-based AWS networking and compute
- EC2 bootstrapping for the Flask app
- beginner documentation
- a plain-language architecture summary
- a polished visual diagram

That means the project is now in a strong handoff/finalized state for a beginner learner or reviewer.

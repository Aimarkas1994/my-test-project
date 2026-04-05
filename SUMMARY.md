# Architecture Summary in Plain Language

## What is this project?

This project creates a small AWS setup using Terraform and runs the Flask app from this repository on an EC2 instance.

You can think of it as a beginner cloud environment for a web app.

It gives you:

- one private network in AWS
- one public subnet for internet-facing resources
- one private subnet for future internal resources
- one EC2 server that runs the Flask app

---

## What is a VPC?

A **VPC** stands for **Virtual Private Cloud**.

It is your own private network inside AWS.

A VPC lets you control things like:

- IP address ranges
- which resources can reach the internet
- which resources stay private
- how traffic moves through the network

In this project, the VPC is the large boundary that contains the subnets, route tables, security group, and EC2 instance.

---

## Why do we need subnets?

A **subnet** is a smaller section of the VPC.

We use two subnets to separate jobs.

### Public subnet

The **public subnet** is for resources that need internet access from outside AWS.

The EC2 instance lives here because:

- people need to open the app in a browser on port 80
- you may want to SSH into the server on port 22

### Private subnet

The **private subnet** is for resources that should not be reachable directly from the internet.

This project includes one private subnet even though nothing is deployed there yet. That helps you learn the common AWS pattern of separating public and private workloads.

Later, you might place these there:

- a database
- background workers
- internal-only services

---

## What does the internet gateway do?

The **internet gateway** is the connection between your VPC and the public internet.

Without it, internet users cannot reach the public subnet.

In this project:

- the gateway is attached to the VPC
- the public route table sends `0.0.0.0/0` traffic to that gateway

That is what makes the public subnet truly public.

---

## What does the security group do?

A **security group** is a virtual firewall.

It controls which traffic is allowed to reach the EC2 instance.

This project allows inbound:

- **HTTP (80)** so browsers can reach the Flask app
- **SSH (22)** so you can log into the server

It allows outbound traffic so the instance can download packages and reach other services if needed.

---

## How does traffic flow?

The traffic path is:

1. a user opens the EC2 public URL
2. the request reaches the **internet gateway**
3. the **public route table** sends the traffic into the public subnet
4. the **security group** checks whether port 80 is allowed
5. the request reaches the **EC2 instance**
6. the Flask app running on the EC2 instance sends the response back

SSH follows the same path, but on port 22.

---

## Where does the Flask app fit in?

The Flask app is part of this same repository.

When the EC2 instance starts up, Terraform passes a startup script that:

- installs Python and Git
- clones this repository onto the server
- installs the Python dependencies
- starts the Flask app as a `systemd` service

So this project now includes both:

- the cloud infrastructure
- the app deployment step

---

## Why keep the private subnet if the app is public?

Because it teaches a real architecture pattern.

In many real systems:

- the public subnet holds web-facing servers or load balancers
- the private subnet holds databases and internal services

Even though this project is small, keeping the private subnet helps you learn how production systems are usually structured.

---

## The big picture

This project teaches four important ideas:

1. **Networking** - resources live inside a VPC
2. **Separation** - public and private subnets serve different roles
3. **Access control** - the security group limits inbound traffic
4. **Deployment** - the EC2 instance runs the Flask application from this repo

If you understand those four pieces, you understand the core of many beginner AWS deployments.

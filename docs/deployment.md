# Deployment

This document covers **local Docker deployment** and **AWS production deployment** using Terraform and ECS.

---

## Local Deployment (Docker)

Local development uses Docker Compose:

- **Postgres** container for the database.
- **API** container for FastAPI + Uvicorn.
- On startup, the API runs **Aerich migrations** automatically.

Relevant files:
- `docker-compose.yml`
- `entrypoint.sh` (runs migrations, then starts API)

Typical run:
```bash
DOCKER_DEFAULT_PLATFORM=linux/amd64 docker compose up --build -d
```

---

## AWS Production Deployment (Terraform)

Terraform code lives under `terraform/`. Production environment lives at:
```
terraform/environments/prod
```

### AWS Services Used

- **S3**: Terraform remote state storage (prod backend bucket).
- **VPC + Subnets**: Isolated networking with public and private subnets.
- **Internet Gateway + NAT Gateway**: Public ingress and outbound access from private subnets.
- **ALB (Application Load Balancer)**: Public entry point and health checks for ECS tasks.
- **ECS (Fargate)**: Runs the API container without managing servers.
- **ECR**: Stores Docker images for ECS.
- **RDS (PostgreSQL)**: Managed relational database.
- **Secrets Manager**: Stores DB credentials, LangSmith, and OpenAI keys.
- **CloudWatch Logs**: Centralized container logs.
- **IAM Roles/Policies**: Permissions for ECS to pull from ECR and read Secrets Manager.

### Deployment Flow (Prod)

1. **Bootstrap remote state + init**
   Creates the S3 backend bucket and initializes Terraform.
   ```bash
   sh scripts/terraform_bootstrap_prod.sh
   ```

2. **Provision AWS infrastructure**
   ```bash
   cd terraform/environments/prod
   terraform apply -auto-approve -var-file=terraform.tfvars
   ```

3. **Build & push Docker image to ECR (prod)**
   ```bash
   bash scripts/docker-build-push.sh prod latest
   ```

4. **Deploy image to ECS**
   ```bash
   bash scripts/deploy.sh prod latest
   ```

### Terraform Architecture Diagram

```mermaid
flowchart TB
  subgraph AWS["AWS (eu-west-1)"]
    VPC["VPC"]
    PUB["Public Subnets"]
    PRIV["Private Subnets"]
    IGW["Internet Gateway"]
    NAT["NAT Gateway"]
    ALB["ALB"]
    ECS["ECS Service (Fargate)"]
    ECR["ECR Repo"]
    RDS["RDS Postgres"]
    SM["Secrets Manager"]
    CW["CloudWatch Logs"]

    VPC --> PUB
    VPC --> PRIV
    PUB --> IGW
    PRIV --> NAT
    ALB --> ECS
    ECS --> RDS
    ECS --> SM
    ECS --> CW
    ECS --> ECR
  end
```

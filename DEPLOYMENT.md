# Deployment Guide - backend-ai-template

Guide to deploy the FastAPI backend on AWS using ECS Fargate.

## Architecture

```
Internet -> ALB -> ECS Fargate -> RDS PostgreSQL
                 -> ECR (Docker Images)
                 -> Secrets Manager (DB + API credentials)
```

## Prerequisites

- AWS CLI configured with profiles:
  - `backend-staging` for staging
  - `backend-prod` for production
- Docker installed
- Terraform installed (>= 1.0)

## Staging Deployment

### 1. Deploy Infrastructure

```bash
cd terraform
make init-staging
make plan-staging
make apply-staging
```

### 2. Build and Push Image

```bash
cd ..
make ecr-deploy-staging
```

### 3. Verify Deployment

```bash
curl http://$(cd terraform/environments/staging && terraform output -raw alb_dns_name)/health
```

## Production Deployment

### 1. Deploy Infrastructure

```bash
cd terraform
make init-prod
make plan-prod
make apply-prod
```

### 2. Build and Push Image

```bash
cd ..
make ecr-deploy-prod
```

### 3. Verify Deployment

```bash
curl http://$(cd terraform/environments/prod && terraform output -raw alb_dns_name)/health
```

## Secrets

DB credentials are stored in AWS Secrets Manager and referenced by ECS. Additional secrets are stored for:

- `LANGSMITH_API_KEY`
- `OPENAI_API_KEY`

To inspect the DB secret:

```bash
aws secretsmanager get-secret-value \
  --secret-id backend-template-staging-db-password \
  --region eu-central-1 \
  --profile backend-staging \
  --query SecretString \
  --output text
```

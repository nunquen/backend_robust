# Terraform Infrastructure - backend-ai-template

This directory contains Terraform configuration for a staging and production backend stack.

## Structure

```
terraform/
├── modules/
│   ├── alb/
│   ├── ecr/
│   ├── ecs/
│   ├── networking/
│   ├── rds/
│   └── secrets/
└── environments/
    ├── staging/
    └── prod/
```

## AWS Profiles

- **Staging**: `backend-staging`
- **Prod**: `backend-prod`

Configure in `~/.aws/credentials`:

```ini
[backend-staging]
aws_access_key_id = YOUR_STAGING_ACCESS_KEY
aws_secret_access_key = YOUR_STAGING_SECRET_KEY

[backend-prod]
aws_access_key_id = YOUR_PROD_ACCESS_KEY
aws_secret_access_key = YOUR_PROD_SECRET_KEY
```

## Usage

### Deploy Staging

```bash
cd terraform/environments/staging
terraform init -backend-config="profile=backend-staging"
terraform plan
terraform apply
```

### Deploy Production

```bash
cd terraform/environments/prod
terraform init -backend-config="profile=backend-prod"
terraform plan
terraform apply
```

## Outputs

After apply, Terraform outputs include:

- ECR repository URL/name
- ALB DNS name and URL
- ECS cluster/service/log group
- VPC and subnet IDs
- RDS endpoint and Secrets Manager ARN
- Secrets Manager ARNs for LangSmith and OpenAI

## Destroy

```bash
cd terraform/environments/staging
terraform destroy
```

```bash
cd terraform/environments/prod
terraform destroy
```

## CI/CD

In CI/CD, omit the profile and use IAM roles or env vars:
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

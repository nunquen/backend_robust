# Staging Deployment Procedure

1. Initialize Terraform:

```bash
terraform init -backend-config="profile=backend-staging"
```

2. Plan and apply:

```bash
terraform plan
terraform apply
```

3. Review outputs:

```bash
terraform output
```

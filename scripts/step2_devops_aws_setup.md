# AWS DEPLOYMENT STEPS
## Step0: validate that backend-prod profile is set in local aws cli
aws configure list-profiles| grep backend-pro
### If not present
  aws configure --profile backend-prod
## Step1: Bootstrap Terraform backend + init prod
sh scripts/terraform_bootstrap_prod.sh
## Step2: Provision AWS infrastructure (prod)
cd terraform/environments/prod
terraform apply -auto-approve -var-file=terraform.tfvars
## Step3: Build and push Docker image to ECR (prod)
bash scripts/docker-build-push.sh prod latest
## Step4: Deploy the image to ECS (prod)
bash scripts/deploy.sh prod latest

## After including any new variable in terraform.tfvars
cd terraform/environments/prod
terraform plan -var-file=terraform.tfvars
terraform apply -var-file=terraform.tfvars

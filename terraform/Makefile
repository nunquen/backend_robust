.PHONY: help init-staging init-prod plan-staging plan-prod apply-staging apply-prod destroy-staging destroy-prod output-staging output-prod

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Staging targets
init-staging: ## Initialize Terraform for staging environment
	cd environments/staging && terraform init -backend-config="profile=backend-staging" -reconfigure

plan-staging: ## Show Terraform plan for staging environment
	cd environments/staging && terraform plan

apply-staging: ## Apply Terraform changes for staging environment
	cd environments/staging && terraform apply

apply-ecr-staging: ## Apply only ECR module for staging environment
	cd environments/staging && terraform init -backend-config="profile=backend-staging" -reconfigure && terraform apply -target=module.ecr

destroy-staging: ## Destroy staging environment resources
	cd environments/staging && terraform destroy

output-staging: ## Show outputs for staging environment
	cd environments/staging && terraform output

# Production targets
init-prod: ## Initialize Terraform for prod environment
	cd environments/prod && terraform init -backend-config="profile=backend-prod" -reconfigure

plan-prod: ## Show Terraform plan for prod environment
	cd environments/prod && terraform plan

apply-prod: ## Apply Terraform changes for prod environment
	cd environments/prod && terraform apply

apply-ecr-prod: ## Apply only ECR module for prod environment
	cd environments/prod && terraform init -backend-config="profile=backend-prod" -reconfigure && terraform apply -target=module.ecr

destroy-prod: ## Destroy prod environment resources
	cd environments/prod && terraform destroy

output-prod: ## Show outputs for prod environment
	cd environments/prod && terraform output

# Format and validate
fmt: ## Format all Terraform files
	terraform fmt -recursive

validate-staging: ## Validate staging Terraform files
	cd environments/staging && terraform validate

validate-prod: ## Validate prod Terraform files
	cd environments/prod && terraform validate

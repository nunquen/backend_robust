#!/bin/sh

set -euo pipefail

ROOT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
BOOTSTRAP_DIR="$ROOT_DIR/terraform/bootstrap/prod-state"
PROD_DIR="$ROOT_DIR/terraform/environments/prod"
BUCKET_NAME="terraform-state-backend-prod-237733826785"
AWS_PROFILE="backend-prod"

echo "Bootstrapping Terraform state bucket for prod..."
cd "$BOOTSTRAP_DIR"
terraform init

HEAD_OUTPUT="$(aws s3api head-bucket --bucket "$BUCKET_NAME" --profile "$AWS_PROFILE" 2>&1)" || true
if [ -z "$HEAD_OUTPUT" ]; then
  echo "S3 bucket $BUCKET_NAME already exists. Skipping create."
elif echo "$HEAD_OUTPUT" | grep -qiE "Forbidden|AccessDenied|NotAuthorized"; then
  echo "S3 bucket $BUCKET_NAME exists but access is denied. Skipping create."
  echo "If this bucket is not yours, choose a different bucket name in terraform/environments/prod/backend.tf."
else
  terraform apply -auto-approve -var="bucket_name=$BUCKET_NAME"
fi

echo "Initializing Terraform in prod environment..."
cd "$PROD_DIR"
terraform init -backend-config="profile=$AWS_PROFILE" -backend-config="bucket=$BUCKET_NAME"

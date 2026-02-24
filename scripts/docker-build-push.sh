#!/bin/bash

# Build and push Docker image to ECR for staging or prod.

set -e

if ! command -v jq &> /dev/null; then
  echo "Error: jq is required but not installed"
  exit 1
fi

if ! command -v aws &> /dev/null; then
  echo "Error: AWS CLI is required but not installed"
  exit 1
fi

ENV=${1:-staging}
TAG=${2:-latest}

if [[ "$ENV" != "staging" && "$ENV" != "prod" ]]; then
  echo "Error: Environment must be 'staging' or 'prod'"
  exit 1
fi

if [[ "$ENV" == "staging" && "$TAG" == "latest" ]]; then
  if [[ -n "$GITHUB_HEAD_REF" ]]; then
    BRANCH_NAME="$GITHUB_HEAD_REF"
  elif [[ -n "$GITHUB_REF_NAME" ]]; then
    BRANCH_NAME="$GITHUB_REF_NAME"
  else
    BRANCH_NAME=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "main")
  fi
  TAG=$(echo "$BRANCH_NAME" | sed 's/[^a-zA-Z0-9._-]/_/g')
fi

if [[ "$ENV" == "staging" ]]; then
  AWS_REGION="eu-central-1"
  if [[ -z "$AWS_ACCESS_KEY_ID" ]]; then
    AWS_PROFILE="backend-staging"
    PROFILE_FLAG="--profile $AWS_PROFILE"
    PROFILE_DISPLAY="$AWS_PROFILE"
  else
    AWS_PROFILE=""
    PROFILE_FLAG=""
    PROFILE_DISPLAY="(using CI/CD credentials)"
  fi
else
  AWS_REGION="eu-west-1"
  if [[ -z "$AWS_ACCESS_KEY_ID" ]]; then
    AWS_PROFILE="backend-prod"
    PROFILE_FLAG="--profile $AWS_PROFILE"
    PROFILE_DISPLAY="$AWS_PROFILE"
  else
    AWS_PROFILE=""
    PROFILE_FLAG=""
    PROFILE_DISPLAY="(using CI/CD credentials)"
  fi
fi

PROJECT_NAME="backend-template"
REPO_NAME="${PROJECT_NAME}-${ENV}-backend"

if ! aws sts get-caller-identity --region $AWS_REGION $PROFILE_FLAG > /dev/null 2>&1; then
  echo "Error: AWS credentials are not configured correctly"
  exit 1
fi

REPO_CHECK_OUTPUT=$(aws ecr describe-repositories \
  --repository-names $REPO_NAME \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --output json 2>&1)

REPO_CHECK_STATUS=$?

if [[ $REPO_CHECK_STATUS -eq 0 ]]; then
  REPO_EXISTS=$(echo "$REPO_CHECK_OUTPUT" | jq -r '.repositories[0].repositoryUri // empty')
elif echo "$REPO_CHECK_OUTPUT" | grep -q "RepositoryNotFoundException"; then
  REPO_EXISTS=""
else
  echo "Error checking ECR repository:"
  echo "$REPO_CHECK_OUTPUT"
  exit 1
fi

if [[ -z "$REPO_EXISTS" ]]; then
  CURRENT_DIR=$(pwd)
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
  cd "$PROJECT_ROOT/terraform/environments/$ENV"

  if [[ ! -d ".terraform" ]]; then
    if [[ -n "$AWS_PROFILE" ]]; then
      terraform init -backend-config="profile=${AWS_PROFILE}" -reconfigure
    else
      terraform init -reconfigure
    fi
  fi

  terraform apply -target=module.ecr -auto-approve
  cd "$CURRENT_DIR"
fi

if [[ -n "$REPO_EXISTS" ]]; then
  ECR_REPO_URL="$REPO_EXISTS"
else
  ECR_REPO_URL=$(aws ecr describe-repositories \
    --repository-names $REPO_NAME \
    --region $AWS_REGION \
    $PROFILE_FLAG \
    --output json 2>/dev/null | jq -r '.repositories[0].repositoryUri')
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

aws ecr get-login-password --region $AWS_REGION $PROFILE_FLAG | \
  docker login --username AWS --password-stdin $ECR_REPO_URL

IMAGE_NAME="${PROJECT_NAME}-${ENV}-backend"

if [[ "${NO_CACHE:-true}" == "true" ]]; then
  docker build --platform linux/amd64 --no-cache --pull -t $IMAGE_NAME:$TAG .
else
  docker build --platform linux/amd64 -t $IMAGE_NAME:$TAG .
fi

docker tag $IMAGE_NAME:$TAG $ECR_REPO_URL:$TAG

docker push $ECR_REPO_URL:$TAG

echo "IMAGE_TAG=$TAG" > /tmp/ecr-deploy-${ENV}.env
echo "ECR_REPO_URL=$ECR_REPO_URL" >> /tmp/ecr-deploy-${ENV}.env

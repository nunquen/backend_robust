#!/bin/bash

# Deploy a specific image tag to ECS (staging or prod)

set -e

if ! command -v jq &> /dev/null; then
  echo "Error: jq is required but not installed"
  exit 1
fi

ENV=${1:-staging}
IMAGE_TAG=${2:-}

if [[ "$ENV" != "staging" && "$ENV" != "prod" ]]; then
  echo "Error: Environment must be 'staging' or 'prod'"
  exit 1
fi

if [[ -z "$IMAGE_TAG" ]]; then
  ENV_FILE="/tmp/ecr-deploy-${ENV}.env"
  if [[ -f "$ENV_FILE" ]]; then
    source "$ENV_FILE"
    if [[ -z "$IMAGE_TAG" ]]; then
      IMAGE_TAG="latest"
    fi
  else
    IMAGE_TAG="latest"
  fi
fi

if [[ "$ENV" == "staging" ]]; then
  AWS_REGION="eu-central-1"
  if [[ -z "$AWS_ACCESS_KEY_ID" ]]; then
    AWS_PROFILE="backend-staging"
    PROFILE_FLAG="--profile $AWS_PROFILE"
  else
    AWS_PROFILE="(using CI/CD credentials)"
    PROFILE_FLAG=""
  fi
else
  AWS_REGION="eu-west-1"
  if [[ -z "$AWS_ACCESS_KEY_ID" ]]; then
    AWS_PROFILE="backend-prod"
    PROFILE_FLAG="--profile $AWS_PROFILE"
  else
    AWS_PROFILE="(using CI/CD credentials)"
    PROFILE_FLAG=""
  fi
fi

PROJECT_NAME="backend-template"
CLUSTER_NAME="${PROJECT_NAME}-${ENV}-cluster"
SERVICE_NAME="${PROJECT_NAME}-${ENV}-backend-service"
TASK_FAMILY="${PROJECT_NAME}-${ENV}-backend"
REPO_NAME="${PROJECT_NAME}-${ENV}-backend"

SERVICE_EXISTS=$(aws ecs describe-services \
  --cluster $CLUSTER_NAME \
  --services $SERVICE_NAME \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --query 'services[0].serviceName' \
  --output text 2>/dev/null || echo "None")

if [[ "$SERVICE_EXISTS" == "None" || -z "$SERVICE_EXISTS" ]]; then
  echo "Error: ECS service '$SERVICE_NAME' does not exist in cluster '$CLUSTER_NAME'"
  echo "Please ensure the Terraform infrastructure is deployed first:"
  echo "  cd terraform/environments/$ENV"
  echo "  terraform apply"
  exit 1
fi

ECR_REPO_URL=$(aws ecr describe-repositories \
  --repository-names $REPO_NAME \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --query 'repositories[0].repositoryUri' \
  --output text 2>/dev/null || echo "")

if [[ -z "$ECR_REPO_URL" ]]; then
  echo "Error: ECR repository '$REPO_NAME' not found"
  exit 1
fi

FULL_IMAGE_URI="${ECR_REPO_URL}:${IMAGE_TAG}"

IMAGE_EXISTS=$(aws ecr describe-images \
  --repository-name $REPO_NAME \
  --image-ids imageTag=$IMAGE_TAG \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --query 'imageDetails[0].imageTags[0]' \
  --output text 2>/dev/null || echo "None")

if [[ "$IMAGE_EXISTS" == "None" || -z "$IMAGE_EXISTS" ]]; then
  echo "Error: Image with tag '$IMAGE_TAG' not found in ECR repository"
  exit 1
fi

CURRENT_TASK_DEF=$(aws ecs describe-services \
  --cluster $CLUSTER_NAME \
  --services $SERVICE_NAME \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --query 'services[0].taskDefinition' \
  --output text)

TASK_DEF_JSON=$(aws ecs describe-task-definition \
  --task-definition $CURRENT_TASK_DEF \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --query 'taskDefinition')

NEW_TASK_DEF=$(echo $TASK_DEF_JSON | jq --arg IMAGE "$FULL_IMAGE_URI" \
  '.containerDefinitions[0].image = $IMAGE |
   del(.taskDefinitionArn, .revision, .status, .requiresAttributes, .compatibilities, .registeredAt, .registeredBy)')

NEW_TASK_DEF_ARN=$(aws ecs register-task-definition \
  --cli-input-json "$NEW_TASK_DEF" \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --query 'taskDefinition.taskDefinitionArn' \
  --output text)

if [[ -z "$NEW_TASK_DEF_ARN" ]]; then
  echo "Error: Failed to register new task definition"
  exit 1
fi

UPDATE_RESULT=$(aws ecs update-service \
  --cluster $CLUSTER_NAME \
  --service $SERVICE_NAME \
  --task-definition $NEW_TASK_DEF_ARN \
  --force-new-deployment \
  --region $AWS_REGION \
  $PROFILE_FLAG \
  --output json 2>&1)

if [[ $? -ne 0 ]]; then
  echo "Error: Failed to trigger deployment"
  echo "$UPDATE_RESULT"
  exit 1
fi

if [[ -n "$WAIT_FOR_DEPLOYMENT" ]]; then
  aws ecs wait services-stable \
    --cluster $CLUSTER_NAME \
    --services $SERVICE_NAME \
    --region $AWS_REGION \
    $PROFILE_FLAG
fi

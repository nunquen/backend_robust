CI ?= false
PWD := $(dir $(abspath $(firstword $(MAKEFILE_LIST))))

SOURCE_DIR = src
TEST_DIR = tests
PROJECT_DIRS = $(SOURCE_DIR) $(TEST_DIR)

PROJECT_VERSION ?= $(shell poetry version -s)
PROJECT_NAME ?= $(shell poetry version | cut -d' ' -f1)
PYTHON_VERSION ?= $(shell cat .python-version)

ENV_TAG ?= staging
ifeq ($(ENV_TAG),prod)
	AWS_REGION = eu-west-1
	REPO_NAME = backend-template-prod-backend
else
	AWS_REGION = eu-central-1
	REPO_NAME = backend-template-staging-backend
endif

DOCKER_TAGS ?= $(shell echo "${PROJECT_VERSION}")

.PHONY: install install-poetry install-pre-commit
install: | install-poetry install-pre-commit

install-poetry:
	poetry install --no-root

install-pre-commit:
	poetry run pre-commit install

.PHONY: build-docker
build-docker:
	@echo "Building Docker image for $(REPO_NAME)..."
	docker build \
		--platform linux/amd64 \
		$(foreach tag,$(DOCKER_TAGS),-t "$(REPO_NAME):$(tag)") \
		--build-arg PYTHON_VERSION=${PYTHON_VERSION} \
		"${PWD}"

.PHONY: rm-build-docker
rm-build-docker:
	docker image rm "$(REPO_NAME)" $(foreach tag,$(DOCKER_TAGS),"$(REPO_NAME):$(tag)")

.PHONY: clean
clean:
	find "${PWD}/" -name "__pycache__" -type d -exec rm -rfv {} +

.PHONY: test
test:
	./scripts/pytest_clean.sh --cov=$(SOURCE_DIR) --cov-report xml -s --capture=no $(TEST_DIR)

.PHONY: pre-commit lint
lint: pre-commit
pre-commit:
	poetry run pre-commit run --all-files

.PHONY: info
info:
	@echo "Project:            ${PROJECT_NAME}"
	@echo "Version:            ${PROJECT_VERSION}"
	@echo "Python Version:     ${PYTHON_VERSION}"
	@echo "Environment:        ${ENV_TAG}"
	@echo "AWS Region:         ${AWS_REGION}"
	@echo "ECR Repository:     ${REPO_NAME}"

.PHONY: serve
serve:
	poetry run uvicorn --host=0.0.0.0 --port=3001 --reload 'src.app.instances.api:api'

.PHONY: ecr-push-staging ecr-push-prod
ecr-push-staging:
	@./scripts/docker-build-push.sh staging ${TAG}

ecr-push-prod:
	@./scripts/docker-build-push.sh prod ${TAG}

.PHONY: ecr-deploy-staging ecr-deploy-prod
ecr-deploy-staging:
	@./scripts/docker-build-push.sh staging
	@./scripts/deploy.sh staging

ecr-deploy-prod:
	@./scripts/deploy-prod.sh

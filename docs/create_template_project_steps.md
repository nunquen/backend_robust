# Python Backend Template - Creation Steps (Based on wflow-backend)

This document captures the architecture patterns, project structure, and a step-by-step plan to build a reusable Python backend template. It is based on the existing project at `/Users/saulmaldonado/Projects/orbidi/wflow-backend`, with explicit focus on Poetry, FastAPI, dependency injection, Tortoise + Aerich migrations, LangSmith integration, tests, deployment scripts, and Terraform for staging/prod.

## Architecture Snapshot (from wflow-backend)

- Architectural style: DDD + Clean Architecture + Hexagonal (domain/application/infrastructure separation).
- Dependency Injection: `dependency-injector` with module containers, provider types, and a root application container.
- FastAPI entrypoint: `src/app/instances/api.py` creates the `Application` singleton and builds the API with a lifespan that initializes resources.
- Routing: each module exposes a router via a `RouteProvider`; the application aggregates routes dynamically from the DI container.
- ORM: Tortoise ORM with Aerich for migrations, configured via config YAML and environment variables.
- Configuration: YAML-based environment configuration loaded by `Application` with optional overrides from environment variables.
- Tests: `pytest` with `unitary` and `functional` suites, reusable fixtures in `conftest.py`.
- Deployment: Docker image build, ECR push, ECS deploy scripts; Terraform for infrastructure.
- Health: a simple `GET /health` endpoint that returns HTTP 200 for load balancers and uptime checks.
- Local dev/testing: a `docker-compose.yml` that runs Postgres and the API with `APP_CONFIGURATION_FILE=/opt/config/docker-compose.yaml`.

## Target Template Structure

```text
.
├─ src/
│  ├─ app/
│  │  ├─ application.py
│  │  ├─ container.py
│  │  ├─ fast_api.py
│  │  ├─ instances/api.py
│  │  ├─ logger.py
│  │  ├─ sentry.py
│  │  └─ utils.py
│  ├─ config/
│  │  ├─ app.py
│  │  ├─ sentry.py
│  │  └─ langsmith.py
│  └─ module/
│     ├─ common/
│     │  ├─ application/http/ (status + health)
│     │  ├─ infrastructure/tortoise/
│     │  └─ container.py
│     ├─ example/ (reference module)
│     ├─ providers.py
│     └─ container.py
├─ config/
│  ├─ development.yaml
│  ├─ local.yaml
│  ├─ docker-compose.yaml
│  ├─ functional-test.yaml
│  ├─ staging.yaml
│  └─ production.yaml
├─ tests/
│  ├─ unitary/
│  └─ functional/
├─ terraform/
│  ├─ modules/
│  └─ environments/
│     ├─ staging/
│     └─ prod/
├─ scripts/
│  ├─ docker-build-push.sh
│  ├─ deploy.sh
│  └─ deploy-prod.sh
├─ Dockerfile
├─ docker-compose.yml
├─ entrypoint.sh
├─ Makefile
├─ pyproject.toml
└─ pytest.ini
```

## Step Plan to Build the Template

1. Create the repository skeleton and initialize Poetry. ✅
Create the project directory, add `.python-version`, and initialize Poetry with Python 3.13. Add core dependencies used in `wflow-backend`: `fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`, `dependency-injector`, `tortoise-orm[asyncpg]`, `aerich`, `python-dotenv`, `httpx`, and optional `sentry-sdk`. Add dev/test dependencies: `pytest`, `pytest-asyncio`, `pytest-cov`, `pre-commit`.

2. Define the architecture and source layout. ✅
Create the `src/app`, `src/config`, and `src/module` folders. Add a top-level `README.md` describing DDD/Clean/Hex patterns and the expected directory structure. Mirror the `wflow-backend` layout to keep separation between domain, application, and infrastructure layers.

3. Implement DI providers and container hierarchy. ✅
Add `src/module/providers.py` with `ApplicationScoped`, `RequestScoped`, `RouteProvider`, `UseCaseProvider`, `RepositoryProvider`, `ServiceProvider`. Create `src/module/container.py` to wire `common`, `example`, and other modules. In `src/app/container.py`, build the root container with `config`, `logger`, `app_config`, `sentry`, module containers, and `fastapi` provider. Use `providers.Resource` for lifecycle-managed resources.

4. Build the `Application` singleton and FastAPI wiring. ✅
Implement `src/app/application.py` to load YAML config (`APP_CONFIGURATION_FILE`) and build the container. Provide `init`, `shutdown`, and `fastapi` methods. Implement `src/app/fast_api.py` to build the router and app. Implement `src/app/instances/api.py` as the uvicorn entrypoint that loads `.env` or `dot.env` and uses a lifespan context manager to call `Application.init()` and `Application.shutdown()`.

5. Add configuration models and YAML configs. ✅
Add `src/config/app.py`, `src/config/sentry.py`, and `src/config/langsmith.py` (see wflow-backend for LangSmith patterns). Create YAML files in `config/` for `development`, `local`, `docker-compose`, `functional-test`, `staging`, and `production`. Ensure YAML values map to module config sections (e.g., `module.common.tortoise`, `module.<your_module>.langsmith`).

6. Implement Tortoise ORM integration and Aerich migrations. ✅
Create `src/module/common/infrastructure/tortoise/config.py` with `TortoiseDatabaseConfig` and a `TORTOISE_ORM` constant for Aerich. Add `src/module/common/infrastructure/tortoise/models.py` as a registry importing all domain models. Add `src/module/common/infrastructure/tortoise/container.py` to initialize and close Tortoise. Register `tortoise_init` as a `providers.Resource` in `CommonContainer`. Configure Aerich in `pyproject.toml` `[tool.aerich]`. Create `migrations/` and run `poetry run aerich init -t src.module.common.infrastructure.tortoise.config.TORTOISE_ORM` and `poetry run aerich init-db`.

7. Create baseline modules with DDD layout. ✅
Create `src/module/common` with health and status endpoints. Include a `GET /health` endpoint that returns HTTP 200 with a minimal JSON body (e.g., `{"status": "healthy"}`) for ALB/uptime checks. Create an `example` module with `domain`, `application`, `infrastructure`, and `container.py` showing how to define repositories, use cases, and HTTP controllers. Use `RouteProvider` to expose module routers and `UseCaseProvider` to wire use cases.

8. Add LangSmith integration (optional but supported by template). ✅
Implement `src/config/langsmith.py` and a `LangSmithManager` service similar to `wflow-backend`. Wire it inside a module container (e.g., `webflow_container`) and expose it at the top level for `Application` to initialize. Ensure environment variable overrides for `LANGSMITH_API_KEY` and add YAML config for project, prompt key, and tracing options.

9. Add Docker runtime and entrypoint. ✅
Create `Dockerfile` that installs Poetry, installs dependencies, and uses `entrypoint.sh`. In `entrypoint.sh`, run `aerich upgrade` before starting the API. Add `docker-compose.yml` for local development with Postgres and the API container. Use `APP_CONFIGURATION_FILE=/opt/config/docker-compose.yaml` and set `POSTGRES_HOST=postgres` for containerized DB connectivity.

10. Add deployment scripts and Makefile automation. ✅
Add `scripts/docker-build-push.sh` to build and push images to ECR and `scripts/deploy.sh`/`scripts/deploy-prod.sh` to update ECS task definitions. Add Makefile targets for `install`, `serve`, `test`, `ecr-deploy-staging`, and `ecr-deploy-prod`. Mirror the `wflow-backend` flow, but rename the environment from `dev` to `staging`.

11. Add tests, fixtures, and example parametrized tests. ✅
Create `pytest.ini` matching `wflow-backend`. Add `tests/unitary` and `tests/functional`. Add `tests/functional/conftest.py` that builds an `Application` with `functional-test.yaml` and returns a FastAPI `TestClient`. Add a minimal `healthcheck` test and an example request test. Include at least one `pytest.mark.parametrize` test in the template to show how to use parametrized inputs alongside fixtures.

12. Add Terraform for staging and prod only. ✅
Copy the `wflow-backend` Terraform module structure and environments, but keep only `staging` and `prod`. Include `networking`, `ecr`, `ecs`, `alb`, `rds`, and `secrets` modules. Provide `terraform/Makefile` targets for `init-staging`, `plan-staging`, `apply-staging`, `init-prod`, `plan-prod`, `apply-prod`. Ensure outputs include ALB URL, ECR URL, ECS cluster/service names, and RDS endpoint/secret.

13. Document deployment flow and environment setup. ✅
Add `DEPLOYMENT.md` and `terraform/README.md` based on `wflow-backend`, updated for `staging` and `prod`. Provide the full workflow: `terraform apply` -> build/push image -> deploy -> healthcheck. Include steps to retrieve DB credentials from Secrets Manager.

14. Final verification checklist.
Run `poetry install`, `poetry run pytest`, `docker compose up`, `aerich upgrade`, and validate health endpoints. Ensure the Docker image runs `entrypoint.sh` and that ECS deployment scripts point to the right environment names and regions.

## Notes and Adaptations Required for the Template

- Rename the `dev` environment to `staging` across Terraform, scripts, and Makefile targets.
- Remove any Terraform configuration for local development; local should be Docker-only.
- Keep the `example` module as a minimal reference for DDD structure and DI usage.
- Ensure all config references are deterministic and only depend on `APP_CONFIGURATION_FILE` plus environment variable overrides.
- Keep Aerich configuration in `pyproject.toml` aligned with the Tortoise config path.

This plan should result in a reusable, deployment-ready backend template with the same architecture and operational patterns as `wflow-backend`, but aligned to your desired staging/prod infrastructure split.

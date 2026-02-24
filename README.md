# Backend AI Template

Reusable Python backend template built around FastAPI, dependency injection, and a DDD/Clean Architecture structure. It includes Tortoise ORM + Aerich migrations, Dockerized local development, Terraform for staging/prod, and a practical testing setup with pytest.

## Architecture

This project follows a layered structure:

- **Domain**: entities, value objects, and interfaces.
- **Application**: use cases and orchestration.
- **Infrastructure**: technical adapters (DB, external services).

The intent is to keep domain/application logic independent of frameworks and infrastructure details, improving testability and long-term maintainability.

## Structure (high level)

```text
src/
├─ app/
├─ config/
└─ module/
   ├─ common/
   └─ example/
```

## Quick start

```bash
poetry install
poetry run uvicorn --host=0.0.0.0 --port=3001 --reload 'src.app.instances.api:api'
```

## Docker (local)

```bash
docker compose up --build
```

## Tests

```bash
poetry run pytest
```

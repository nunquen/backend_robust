# Architecture

This project follows **Clean Architecture** principles with a **Hexagonal (Ports & Adapters)** structure and **Dependency Injection** for composition.

The goal is to keep domain and application logic independent of frameworks, infrastructure, and delivery mechanisms.

---

**Architecture Style**

- **Domain-first**: Entities and rules live in `src/module/*/domain` and do not depend on external frameworks.
- **Use cases**: Application logic lives in `src/module/*/application/use_case`.
- **Adapters**: HTTP handlers and repositories are adapters for delivery and persistence.
- **Dependency Injection**: `dependency_injector` wires modules together at startup (`src/app/container.py`, `src/module/*/container.py`).

---

**Module Layout**

```
src/
  app/                        # Composition root and FastAPI wiring
  module/
    common/                   # Cross-cutting infrastructure (Tortoise, status, config)
    example/                  # Sample module
    item/                     # Item module
      domain/                 # Entities, enums, repository interfaces
      application/use_case/   # Use cases
      application/http/       # FastAPI routes (adapters)
      infrastructure/         # Tortoise repositories (adapters)
```

---

**Hexagonal View (Ports & Adapters)**

```mermaid
flowchart LR
  subgraph Domain
    ItemEntity["Item (Entity)"]
    RepoPort["ItemRepository (Port)"]
  end

  subgraph Application
    PromoteUC["PromoteItemUseCase"]
  end

  subgraph Adapters
    HttpAdapter["FastAPI Router (/item)"]
    RepoAdapter["TortoiseItemRepository"]
  end

  HttpAdapter --> PromoteUC
  PromoteUC --> RepoPort
  RepoAdapter -. implements .-> RepoPort
  PromoteUC --> ItemEntity
```

---

**Dependency Injection Wiring**

```mermaid
flowchart TD
  Main["MainContainer (app/container.py)"]
  Common["CommonContainer"]
  Example["ExampleContainer"]
  Item["ItemContainer"]

  Main --> Common
  Main --> Example
  Main --> Item

  Item --> ItemRepos["ItemRepositoryContainer"]
  Item --> ItemUCs["ItemUseCaseContainer"]

  ItemRepos --> TortoiseRepo["TortoiseItemRepository"]
  ItemUCs --> PromoteUC["PromoteItemUseCase"]
  PromoteUC --> TortoiseRepo
```

---

**Runtime Request Flow**

```mermaid
sequenceDiagram
  participant Client
  participant API as FastAPI
  participant UC as UseCase
  participant Repo as Repository
  participant DB as Postgres

  Client->>API: HTTP request
  API->>UC: Call UseCase
  UC->>Repo: Load/Save domain entity
  Repo->>DB: SQL via Tortoise ORM
  DB-->>Repo: Data
  Repo-->>UC: Domain entity
  UC-->>API: Response DTO
  API-->>Client: HTTP response
```

---

## Notes

- **Health checks** run through ALB and the `/health` endpoint.
- **Migrations** run at container startup via `entrypoint.sh`.
- **Secrets** are injected into ECS using Secrets Manager and task definition `secrets`.

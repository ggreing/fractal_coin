# Cryptocurrency Fractal Analysis & Prediction Service

## Project Structure & Architecture

This project follows a **Clean Architecture** approach to ensure separation of concerns, testability, and maintainability.

### Directory Structure

```
.
├── src/
│   ├── app/           # Application Layer: Use Cases, Orchestration
│   ├── domain/        # Domain Layer: Entities, Business Logic
│   ├── infra/         # Infrastructure Layer: Database, External APIs (Binance, Gemini)
│   ├── interface/     # Interface Layer: API Routes, Schemas (DTOs)
│   ├── analysis/      # Domain Service: Fractal Analysis Engine (Core Logic)
│   ├── ingestion/     # Application/Infra Service: Data Ingestion
│   └── ai/            # Application/Infra Service: AI Integration
├── tests/             # Unit and Integration Tests
├── docker-compose.yml
├── Dockerfile
└── README.md
```

### Roles & Responsibilities

1.  **Domain Layer (`src/domain`)**:
    -   Contains the core business entities (e.g., `OHLCV`, `Pattern`).
    -   Pure Python objects, no dependencies on frameworks or external libraries (mostly).

2.  **Application Layer (`src/app`, `src/analysis`)**:
    -   `src/analysis`: Contains the core mathematical logic for Fractal Analysis (Normalization, Similarity, NMS). This is the "Brain" of the application.
    -   Orchestrates data flow between the Interface and Infrastructure.

3.  **Infrastructure Layer (`src/infra`, `src/ingestion`, `src/ai`)**:
    -   `src/infra`: Database connections, Repository implementations.
    -   `src/ingestion`: Connects to Binance API to fetch market data.
    -   `src/ai`: Connects to Google Gemini API.

4.  **Interface Layer (`src/interface`)**:
    -   FastAPI routers and Pydantic schemas.
    -   Handles HTTP requests and responses.

## Architecture Principles

-   **Separation of Concerns**: Business logic is isolated from the web framework and database.
-   **Dependency Injection**: Used heavily to allow swapping implementations (e.g., swapping the real Binance API for a mock during testing).
-   **Test-Driven**: Core logic in `src/analysis` is heavily tested.

## Tech Stack

-   **Backend**: Python 3.10+, FastAPI, SQLAlchemy (Async), Pydantic, Pandas/NumPy.
-   **Database**: PostgreSQL (TimescaleDB).
-   **AI**: Google Gemini Pro API.
-   **Infrastructure**: Docker.

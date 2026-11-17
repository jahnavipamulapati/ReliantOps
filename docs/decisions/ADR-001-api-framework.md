
# ADR-001: API Framework Selection

## Status
Accepted

## Date
2026-11-12

## Context

ReliantOps requires a Python-based backend API to support its
cloud infrastructure and application reliability platform.

The backend will initially provide application health checks
and API endpoints. As the project evolves, it will integrate
with PostgreSQL, monitoring systems, infrastructure automation,
incident management, and AI-assisted operational analysis.

The framework should be beginner-friendly, lightweight,
maintainable, and suitable for building APIs.

## Options Considered

### 1. FastAPI
- Designed specifically for building APIs.
- Supports Python type hints and request validation.
- Automatically generates OpenAPI documentation.
- Provides interactive API documentation through Swagger UI.
- Supports asynchronous endpoints when required.

### 2. Flask
- Lightweight Python web framework.
- Flexible and relatively simple.
- Requires additional extensions or decisions for several API
  capabilities, including validation and documentation.

### 3. Django
- Full-featured Python web framework.
- Includes an ORM, authentication, and an administration interface.
- Provides more built-in functionality than the initial
  ReliantOps API requires.

## Decision

FastAPI was selected as the backend framework for ReliantOps.

It provides a lightweight API-first foundation, automatic
interactive documentation, type-based validation, and a clear
path for future integrations.

## Consequences

### Positive
- Automatic API documentation.
- Built-in request and response validation using type hints.
- Suitable for integration with PostgreSQL and other services.
- Supports both synchronous and asynchronous endpoints.
- Keeps the initial backend relatively lightweight.

### Trade-offs
- Some Python concepts, including type hints and asynchronous
  programming, require additional learning.
- Database integration and authentication still require
  separate implementation decisions.
- FastAPI does not provide a complete application structure
  or administration system by default.

## Implementation

The initial FastAPI foundation has been implemented.

- Python 3.12 environment configured.
- FastAPI application initialized.
- Uvicorn configured as the local ASGI server.
- `/health` endpoint implemented and verified.
- Interactive Swagger UI verified at `/docs`.

## Future Considerations

Database integration, authentication, application structure,
logging, monitoring, and error handling will be addressed
through separate implementation tasks and architecture decisions
where appropriate.

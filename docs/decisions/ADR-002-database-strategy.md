
# ADR-002: Database Strategy

## Status
Accepted

## Date
2026-11-14

## Context

ReliantOps requires persistent storage for operational information
such as services, health checks, incidents, incident history,
runbooks, and AI-assisted incident analysis.

The database must integrate with the existing Python and FastAPI
application and support the project's future CloudOps and SRE
capabilities.

The database integration will be introduced incrementally,
beginning with local PostgreSQL setup and progressing through
database connectivity, schema design, migrations, and API
integration.

## Options Considered

### 1. PostgreSQL with SQLAlchemy
- PostgreSQL provides relational data storage.
- SQLAlchemy provides Python database models and query management.
- Supports relationships, transactions, and structured data access.

### 2. PostgreSQL with Direct SQL
- Uses PostgreSQL with the psycopg Python driver.
- SQL queries are written and managed directly in Python.
- Provides explicit control over database queries.

### 3. SQLite Initially, PostgreSQL Later
- SQLite provides local file-based storage.
- Requires a later transition to PostgreSQL.
- Introduces additional compatibility and migration considerations.

## Decision

PostgreSQL has been selected as the relational database.

SQLAlchemy 2.x will be used as the Python database toolkit,
with psycopg 3 as the PostgreSQL driver.

Alembic will be used for database schema migrations.

## Rationale

- PostgreSQL provides persistent relational storage.
- SQLAlchemy integrates with the existing FastAPI application.
- psycopg provides PostgreSQL connectivity.
- Alembic supports controlled database schema migrations.
- This approach provides a suitable foundation for future
  operational data and application features.

## Consequences

### Positive
- Establishes a consistent database technology direction.
- Supports structured operational records and relationships.
- Avoids introducing a temporary database that must later
  be replaced.
- Provides a scalable foundation for future application features.

### Trade-offs
- Database-backed application features require additional
  implementation and configuration.
- SQLAlchemy and database session management introduce
  additional components to maintain.

## Implementation Status

Implemented. PostgreSQL runs as a Docker Compose container with a named volume.

The components in use:

- PostgreSQL
- SQLAlchemy 2.x
- psycopg 3
- Alembic
- Database connection configuration
- Database session management
- Database models and CRUD operations

## Deployment Considerations

The local PostgreSQL installation method remains undecided.

Native Ubuntu installation and Docker-based deployment will
be evaluated before database installation.

No cloud database or paid infrastructure is required
for the initial local implementation.

# ReliantOps
## Cloud Infrastructure & Application Reliability Platform

ReliantOps is a hands-on cloud and infrastructure operations project designed to demonstrate practical skills in cloud infrastructure management, automation, monitoring, deployment, troubleshooting, and reliability engineering.

## Project Objective

The objective is to build and operate a cloud-native application platform while learning and implementing real-world CloudOps, DevOps, and Site Reliability Engineering practices.

The project combines application development with infrastructure automation, observability, incident management, security, and reliability engineering.

## Technology Stack

### Implemented
- Operating System: Ubuntu Linux (WSL2)
- Programming Language: Python 3.12
- API Framework: FastAPI
- ASGI Server: Uvicorn
- Database: PostgreSQL 16
- ORM: SQLAlchemy 2.x
- Database Migrations: Alembic
- Database Driver: Psycopg 3
- Data Validation: Pydantic
- Version Control: Git and GitHub
- Python Package Management: pip and virtual environments

### Planned
- Containerization: Docker and Docker Compose
- Infrastructure as Code: Terraform
- CI/CD: GitHub Actions
- Monitoring: Prometheus and Grafana
- Orchestration: Kubernetes and Helm
- Cloud Platform: Amazon Web Services (AWS)
- Configuration Management: Ansible
- Security: Trivy and secure secrets management
- AI-assisted operational analysis

## Current Implementation

### 1. FastAPI Application Foundation

- Created a Python project using the `src/` package layout.
- Configured the project using `pyproject.toml`.
- Created and activated a Python virtual environment.
- Installed ReliantOps as an editable Python package.
- Initialized the FastAPI application.
- Configured Uvicorn for local application execution.
- Implemented application health-check functionality.
- Enabled interactive API documentation through Swagger UI.

### 2. PostgreSQL Database Integration

- Installed and configured PostgreSQL locally on Ubuntu.
- Created the ReliantOps application database and database user.
- Configured database connectivity using SQLAlchemy.
- Implemented database session management.
- Configured environment-based database connection settings.
- Created the Service database model.
- Initialized Alembic for database migration management.
- Generated and applied the initial database migration.

### 3. Service Management API

Implemented REST API operations for service management:

- Create a service.
- Retrieve a service by ID.
- List all services.
- Update service details.
- Delete a service.

Additional functionality:
- Pydantic request and response validation.
- Duplicate service-name handling.
- HTTP 404 handling for nonexistent services.
- HTTP 422 validation error handling.
- Database transaction rollback and error handling.

### 4. Health Checks

- Application health endpoint.
- Database connectivity health endpoint using a database query.

## Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Application health |
| GET | `/health/database` | Database connectivity |
| POST | `/api/v1/services/` | Create a service |
| GET | `/api/v1/services/` | List services |
| GET | `/api/v1/services/{service_id}` | Retrieve a service |
| PUT | `/api/v1/services/{service_id}` | Update a service |
| DELETE | `/api/v1/services/{service_id}` | Delete a service |
| GET | `/docs` | Interactive Swagger UI |

## Run Locally

Prerequisites:
- Ubuntu Linux or Ubuntu WSL2
- Python 3.12
- PostgreSQL 16
- Project dependencies installed
- Local `.env` configuration containing `DATABASE_URL`

From the project root:

```bash
source app/.venv/bin/activate
uvicorn reliantops.main:app --reload
```

Open these URLs in your browser:

- Application health: http://127.0.0.1:8000/health
- Database health: http://127.0.0.1:8000/health/database
- Swagger UI: http://127.0.0.1:8000/docs

Stop the development server with `Ctrl+C`.

**Security note:** The `.env` file contains local configuration and must not be committed to Git.

## Key Learning Areas

- Linux system administration
- Networking fundamentals
- Python application development
- REST API development
- PostgreSQL database management
- Database migrations
- Infrastructure provisioning
- Application deployment
- Container management
- CI/CD automation
- Infrastructure monitoring
- Incident investigation and troubleshooting
- Security and configuration management
- Reliability engineering and operational documentation

## Project Roadmap

The project will progressively introduce containerization, infrastructure as code, CI/CD, monitoring, Kubernetes, AWS deployment, security practices, incident management, and AI-assisted operational analysis.

These capabilities will be documented as they are implemented and verified.

## Project Status

**Current phase:** Application and Database Foundation

**Completed:**
- Initial development environment setup.
- Python package structure.
- FastAPI application.
- PostgreSQL integration.
- SQLAlchemy models and database sessions.
- Alembic database migrations.
- Service Management REST API.
- API CRUD and error-handling verification.
- Application and database health checks.

**Next focus:** Automated testing and application quality improvements.

The remaining technologies and capabilities are planned and should not be considered implemented yet.

## Author

Jahnavi

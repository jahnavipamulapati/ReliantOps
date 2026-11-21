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
- Containerization: Docker
- Container Orchestration (local): Docker Compose

### Planned
- Infrastructure as Code: Terraform
- CI/CD: GitHub Actions
- Monitoring and Observability: Prometheus and Grafana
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

### 5. Automated Testing and Code Coverage

- Implemented automated API tests.
- Configured pytest for test execution.
- Configured code coverage measurement.
- Used a separate test database to isolate testing from development data.
- Verified API functionality and error-handling behavior through automated tests.

**Current test result:** 14 tests passed with 93% code coverage.

### 6. Docker Containerization

- Created a Dockerfile for packaging the ReliantOps API.
- Built the ReliantOps Docker image.
- Configured the application to run inside a Docker container.
- Used a Python 3.12 slim base image.
- Installed application dependencies during image building.
- Configured the container to run Uvicorn.

### 7. Docker Compose Deployment

- Configured the API and PostgreSQL as separate Compose services.
- Created a Compose-managed application network.
- Configured environment variables through a local environment file.
- Implemented a PostgreSQL health check.
- Configured API startup dependency on database health.
- Used a Docker named volume for PostgreSQL persistence.
- Restricted host API port exposure to `127.0.0.1:8000`.
- Kept the PostgreSQL port internal to the Compose network.

### 8. Container Operations and Recovery

Practiced Docker operational workflows:

- Starting and stopping containers.
- Reviewing container status.
- Inspecting application and database logs.
- Restarting application and database containers.
- Recreating containers using Docker Compose.
- Verifying API health after restarts.
- Testing database persistence after container removal and recreation.
- Using Docker resource statistics to observe container CPU, memory, network, block I/O, and process usage.

### 9. Container Persistence and Resource Observations

- Verified that PostgreSQL data persisted after Compose containers were removed and recreated without deleting the named volume.
- Verified that application records remained available after database container recreation.
- Observed container resource utilization using `docker stats`.

Resource observations were captured during an idle state and are baseline snapshots, not load-test results or performance benchmarks.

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

### Prerequisites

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

## Run with Docker Compose

### Prerequisites

- Docker Desktop with WSL2 integration enabled, or a Linux Docker Engine installation
- Docker Compose
- Local Docker environment configuration file (`.env.docker`)

### Start the application

From the project root:

```bash
docker compose up -d --build
```

### Verify container status

```bash
docker compose ps
```

### View application logs

```bash
docker compose logs -f api
```

To view database logs:

```bash
docker compose logs -f db
```

### Verify application health

- Application health: http://127.0.0.1:8000/health
- Database health: http://127.0.0.1:8000/health/database
- Swagger UI: http://127.0.0.1:8000/docs

### Stop and start services

Stop the services:

```bash
docker compose stop
```

Start the existing services again:

```bash
docker compose start
```

### Remove containers and network

```bash
docker compose down
```

The default `docker compose down` command does not delete the PostgreSQL named volume, so database data persists when the containers are recreated.

**Warning:** Removing volumes with `docker compose down -v` deletes the Compose-managed database volume and its stored data. Use this only when intentionally resetting the database.

### Security considerations

- The API is published on `127.0.0.1:8000`, rather than all host network interfaces.
- PostgreSQL is not published to the host and is accessible through the internal Compose network.
- `.env.docker` contains local configuration and must not be committed.
- `.env.docker` is excluded from the Docker build context through `.dockerignore`.
- Container resource limits have not yet been configured.
- Running the application container as a non-root user is a planned hardening improvement.

## Key Learning Areas

- Linux system administration
- Networking fundamentals
- Python application development
- REST API development
- PostgreSQL database management
- Database migrations
- Automated testing and code coverage
- Docker image building
- Docker container management
- Docker Compose service orchestration
- Container networking and port exposure
- Persistent storage and volumes
- Container health checks
- Container logs and resource monitoring
- Infrastructure provisioning
- Application deployment
- CI/CD automation
- Infrastructure monitoring
- Incident investigation and troubleshooting
- Security and configuration management
- Reliability engineering and operational documentation

## Project Roadmap

The project will progressively introduce:

- Infrastructure as Code using Terraform.
- CI/CD automation using GitHub Actions.
- Monitoring and observability using Prometheus and Grafana.
- Cloud deployment using AWS.
- Configuration management using Ansible.
- Container orchestration using Kubernetes and Helm.
- Security scanning and hardening.
- Incident management and reliability practices.
- AI-assisted operational analysis.

These capabilities will be documented as they are implemented and verified.

## Project Status

**Current phase:** Application Foundation, Automated Testing, and Containerization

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
- Automated API testing.
- Separate test database configuration.
- Pytest and code coverage configuration.
- 14 passing tests and 93% code coverage.
- Dockerfile and Docker image build.
- API containerization.
- Docker Compose API and PostgreSQL deployment.
- PostgreSQL health check and API startup dependency.
- Docker named-volume persistence verification.
- Container restart and recreation recovery testing.
- Container logs and resource usage observation.
- Localhost-only API port exposure.
- Docker configuration and Git exclusion review.

**Next focus:** Progressively implement infrastructure automation, observability, operational monitoring, and reliability engineering capabilities.

Technologies and capabilities listed under the planned roadmap should not be considered implemented until they have been built and verified.

## Author

Jahnavi

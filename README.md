# ReliantOps
## Cloud Infrastructure & Application Reliability Platform

ReliantOps is a hands-on cloud and infrastructure operations project designed to demonstrate practical skills in cloud infrastructure management, automation, monitoring, deployment, troubleshooting, and reliability engineering.

## Project Objective

The objective is to build and operate a cloud-native application platform while learning and implementing real-world CloudOps, DevOps, and Site Reliability Engineering practices.

The project combines application development with infrastructure automation, observability, incident management, security, and reliability engineering.

## Key Project Achievements

### Testing and Quality
- **18 automated tests passed**.
- **99.29% code coverage**, exceeding the configured **90% coverage threshold**.
- 100% coverage across service routes, main application, models, schemas, and database session.

### Infrastructure and Automation
- Implemented Terraform configuration for an AWS networking foundation covering **7 AWS resource types**.
- Implemented a GitHub Actions CI workflow; **workflow run #10 passed** after resolving Compose environment configuration.
- Docker image built in **47.3 seconds**, with an image size of approximately **278 MB**.

### Monitoring and Reliability
- Implemented **3 Prometheus alert rules**.
- Validated **3 alert-rule simulation scenarios**.
- Built a Grafana overview dashboard with **7 panels**.
- Verified the API-down alert lifecycle from target-down detection through firing, recovery, and alert inactivity.
- Verified database persistence across container restarts and database recovery without restarting the API.
- Operated a local Docker Compose stack with **4 services/containers**: API, PostgreSQL, Prometheus, and Grafana.

Metrics represent local development and validation evidence, not production performance or availability measurements.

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
- Infrastructure as Code: Terraform
- Cloud Infrastructure: AWS networking foundation
- CI/CD: GitHub Actions
- Monitoring and Observability: Prometheus and Grafana

### Planned
- Cloud application deployment on AWS
- Configuration Management: Ansible
- Container Orchestration: Kubernetes and Helm
- Security scanning and hardening: Trivy
- Advanced secrets management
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

**Security note:** `.env` and `.env.*` files containing real configuration or
credentials must not be committed to Git. The `.env.example` file is a
placeholder-only template and may be committed.

## Run with Docker Compose

### Prerequisites

- Docker Desktop with WSL2 integration enabled, or a Linux Docker Engine installation
- Docker Compose
- Local environment files used by Docker Compose:
  - `.env` — Grafana admin password interpolation.
  - `.env.api` — API container database connection.
  - `.env.docker` — PostgreSQL initialization settings.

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
- `.env`, `.env.api`, and `.env.docker` contain local configuration or credentials and must not be committed.
- These environment files are excluded from Git through `.gitignore` and from the Docker build context through `.dockerignore`.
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

### Completed
- Application foundation and Service Management REST API.
- PostgreSQL integration and database migrations.
- Automated testing and coverage enforcement.
- Docker image creation and Docker Compose deployment.
- Container persistence, health checks, recovery, and operational observations.
- Terraform AWS networking foundation.
- GitHub Actions CI workflow.
- Prometheus monitoring and metrics scraping.
- Grafana datasource and overview dashboard.
- Prometheus alert rules and alert simulation testing.
- API-down alert lifecycle verification.
- Reliability evidence and operational documentation.

### Next
- Deploy the application infrastructure and services on AWS.
- Implement configuration management using Ansible.
- Introduce Kubernetes and Helm.
- Add security scanning and hardening.
- Expand operational reliability testing and evidence collection.
- Explore AI-assisted operational analysis.

## Project Status

**Current phase:** Cloud Infrastructure, CI/CD, Monitoring, and Reliability Engineering

### Completed
- Initial development environment setup.
- Python project structure and FastAPI application.
- PostgreSQL integration, SQLAlchemy models, and Alembic migrations.
- Service Management REST API and CRUD/error-handling verification.
- Application and database health checks.
- Automated API testing and separate test database configuration.
- **18 passing tests with 99.29% code coverage** and a 90% coverage threshold.
- Dockerfile and Docker image build.
- Docker Compose API and PostgreSQL deployment.
- PostgreSQL health check and API startup dependency.
- Docker named-volume persistence verification.
- Container restart and recreation recovery testing.
- Container logs and resource usage observation.
- Localhost-only API port exposure and database port isolation.
- Terraform AWS networking foundation.
- GitHub Actions CI workflow, with successful workflow run #10.
- Prometheus metrics collection and scraping.
- Grafana datasource configuration and 7-panel overview dashboard.
- 3 Prometheus alert rules.
- 3 alert-rule simulation scenarios passed.
- API-down alert lifecycle verification.
- Final local stack verification with API, PostgreSQL, Prometheus, and Grafana.
- Metrics, reliability evidence, and operational documentation.

### Next Focus
AWS application deployment, Ansible configuration management, Kubernetes/Helm, security hardening, and AI-assisted operational analysis.

Project metrics reflect verified development and test evidence. Production uptime, load/performance benchmarks, measured MTTR/MTTD, cost savings, and automation time savings have not yet been established.

## Author

Jahnavi

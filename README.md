# IndependentWork7

A versioned Flask REST API for submission processing with Docker-based deployment, automated testing, CI/CD, monitoring, structured logging, and load testing.

## Project Overview

IndependentWork7 demonstrates a deployment workflow for a versioned web service. It includes two application versions, shared persistent storage, failure simulation, automated tests, monitoring, and rollback verification.

The main goal is to evaluate application reliability and demonstrate how a new version can be tested, deployed, monitored, and rolled back without losing previously saved data.

## Technology Stack

- **Language:** Python 3.15
- **Web framework:** Flask 3.1
- **Database:** SQLite
- **Application server:** Gunicorn
- **Testing:** pytest, Testinfra
- **Containerization:** Docker, Docker Compose
- **Monitoring:** Prometheus
- **HTTP client:** Requests
- **CI/CD:** GitHub Actions

## Architecture

The application consists of the following components:

- **Flask API:** handles health checks and submission operations.
- **SQLite database:** stores submissions and supports duplicate request detection.
- **JSONL logging:** records structured application events.
- **Docker containers:** run application versions and isolated staging services.
- **Prometheus:** collects application metrics.
- **CLI utility:** runs automated tests and generates reports from JSONL logs.
- **Load testing utility:** measures response times, error rates, SLI, and SLO compliance.

### Application Versions

| Component | Port | Description |
|---|---:|---|
| API v1 | 5001 | Stable application version |
| API v2 | 5002 | Version with simulated confirmation failures |
| Staging | 5003 | Isolated staging environment |
| Prometheus | 9090 | Metrics collection and monitoring |

API v1 and v2 use the same Docker image with different environment configuration. Both application versions share persistent database and log volumes. Staging uses separate volumes.

## API Endpoints

### Health Check

`GET /health`

Returns the application health status.

### Create Submission

`POST /submissions`

Example request:

```json
{
  "group_code": "SE-12",
  "submission_key": "submission-001"
}
```

Validation rules:

- `group_code` must match the `SE-\\d{2}` pattern.
- `submission_key` is required.
- Duplicate submission keys are handled idempotently.

A new submission returns HTTP `201 Created`. A repeated request with the same key returns the existing submission instead of creating another record.

### Get Submission

`GET /submissions/{id}`

Returns a previously saved submission by its identifier.

### Metrics

`GET /metrics`

Exposes Prometheus metrics, including submission request counts labelled by application version and HTTP status.

## Failure Simulation and Persistence

Version 2 supports simulated confirmation failures through the environment variable:

`SIMULATE_CONFIRMATION_FAILURE=true`

When enabled:

1. The submission is saved to SQLite.
2. The confirmation operation is simulated as failed.
3. The API returns HTTP `503 Service Unavailable`.
4. The saved submission remains available in the database.

This demonstrates that a failure during confirmation does not necessarily mean that the original operation was lost.

Retrying the same submission key returns the existing record, preventing duplicate creation.

## Running the Project

Build and start the application:

```bash
docker compose up -d --build
```

Check running containers:

```bash
docker compose ps
```

Check API health:

```bash
curl http://localhost:5001/health
curl http://localhost:5002/health
```

Enable failure simulation for v2 in PowerShell:

```powershell
$env:V2_SIMULATE_FAILURE = "true"
docker compose up -d --force-recreate api-v2
```

Disable failure simulation:

```powershell
$env:V2_SIMULATE_FAILURE = "false"
docker compose up -d --force-recreate api-v2
```

Start the staging profile:

```bash
docker compose --profile staging up -d staging
```

Stop the services:

```bash
docker compose down
```

Persistent Docker volumes are retained unless explicitly removed.

## Automated Testing

The project includes application tests and container-level tests.

Application tests cover:

- Group code validation.
- Submission creation and retrieval.
- Duplicate submission handling.
- Health check.
- Invalid JSON.
- Missing submission key.
- Version 2 failure and data persistence.

Run application tests:

```bash
python -m pytest -v -p no:cacheprovider tests/test_api.py tests/test_failure.py
```

Run the same tests through the CLI:

```bash
python scripts/cli.py test
```

The CLI supports a configurable timeout:

```bash
python scripts/cli.py test --timeout 120
```

Container tests use Testinfra inside a dedicated Linux helper container:

```powershell
docker run --rm `
    -v /var/run/docker.sock:/var/run/docker.sock `
    -v "${PWD}:/workspace" `
    -w /workspace `
    independentwork7-testinfra `
    python -m pytest -p no:cacheprovider tests/test_container.py -v
```

The container tests verify application files, Python version, Flask installation, and application port availability.

## CLI Reporting

The CLI reads structured JSONL logs and aggregates request events by application version and request ID.

Generate a report:

```bash
python scripts/cli.py report
```

Specify another log file:

```bash
python scripts/cli.py report --log-file logs/service.jsonl
```

The report handles missing files and malformed JSON records.

## Monitoring

Prometheus is configured to scrape application metrics from both API versions every five seconds.

Open the Prometheus interface:

`http://localhost:9090`

The primary application metric is:

`submission_requests_total`

It tracks submission requests by version and HTTP status.

## Load Testing

The load testing utility supports three scenarios:

| Scenario | Description |
|---|---|
| `baseline` | 200 requests through v1 |
| `mixed` | 180 requests through v1 and 20 through v2 |
| `rollback` | 200 requests through v1 after rollback |

Run the scenarios:

```bash
python scripts/load_test.py --scenario baseline --requests 200
python scripts/load_test.py --scenario mixed --requests 200
python scripts/load_test.py --scenario rollback --requests 200
```

Each run saves a JSON report in the `artifacts/` directory.

### Performance and Reliability Criteria

- Maximum accepted p95 response time: 500 ms.
- SLI: percentage of all attempted requests receiving HTTP 201 within one second.
- SLO target: at least 99% successful requests within one second.
- Error rate includes HTTP 5xx responses and requests without a response.

### Recorded Results

| Metric | Baseline | Mixed | Rollback |
|---|---:|---:|---:|
| Requests | 200 | 200 | 200 |
| HTTP 201 | 200 | 180 | 200 |
| HTTP 503 | 0 | 20 | 0 |
| Error rate | 0% | 10% | 0% |
| p95 | 39.36 ms | 47.37 ms | 33.71 ms |
| SLI | 100% | 90% | 100% |
| SLO | Passed | Failed | Passed |

All three scenarios met the p95 threshold of 500 ms.

The mixed scenario intentionally failed the SLO because 10% of requests were routed to v2 with simulated confirmation failures enabled.

After rollback, the service returned to 100% SLI and met the 99% SLO target.

## CI/CD Pipeline

The GitHub Actions workflow performs the following stages:

1. Checkout the source code.
2. Build the Testinfra helper image.
3. Run application tests.
4. Build the application Docker image.
5. Start the application and verify its health.
6. Run container-level tests.
7. Create v1 and v2 image artifacts.
8. Generate SHA256 checksums.
9. Upload both artifacts.
10. Deploy v2 to staging and verify its response.
11. Promote the same Docker image to production and verify it.

The staging and production deployments in this educational workflow run as separate containers on the GitHub Actions runner. They demonstrate artifact promotion and verification rather than deployment to external production servers.

The workflow is defined in `.github/workflows/ci.yml`.

## Docker Resource Monitoring

Container resource usage can be inspected with:

```bash
docker stats --no-stream
```

Docker storage usage can be inspected with:

```bash
docker system df
```

These commands provide CPU, memory, network, block I/O, and storage usage information.

## Project Structure

```text
IndependentWork7/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── logging_config.py
│   └── routes.py
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_failure.py
│   └── test_container.py
├── scripts/
│   ├── cli.py
│   └── load_test.py
├── deploy/
│   ├── Dockerfile
│   └── Dockerfile.testinfra
├── monitoring/
│   └── prometheus.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── artifacts/
├── data/
├── logs/
├── app.py
├── docker-compose.yml
├── requirements.txt
├── README.md
└── CHANGELOG.md
```

## AI Assistance

AI tools were used as development assistance for:

- Reviewing implementation approaches.
- Troubleshooting Python and Docker configuration.
- Improving automated tests and CI/CD workflow.
- Reviewing load testing results.
- Preparing project documentation.

All generated changes and commands were reviewed and tested in the project environment.

## Conclusion

IndependentWork7 demonstrates a versioned Flask service with automated testing, containerization, monitoring, structured logging, CI/CD artifact promotion, failure simulation, and rollback verification.

The load testing results demonstrate that the stable version meets the defined reliability target, while the simulated failure scenario allows the impact of an unsuccessful deployment to be measured and evaluated.
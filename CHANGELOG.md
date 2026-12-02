# Changelog

All notable changes to this project are documented in this file.

## [1.0.0] - 2026-12-01

### Added

- Flask REST API with health check and submission endpoints.
- SQLite persistence for submission records.
- Submission key validation and idempotent duplicate handling.
- Version-specific application configuration for v1 and v2.
- Simulated confirmation failures in v2.
- Persistent JSONL application logging with request IDs.
- Prometheus metrics for submission requests.
- Dockerfile and Docker Compose configuration.
- Isolated staging environment with separate persistent volumes.
- pytest application and failure-handling tests.
- Testinfra container-level tests.
- CLI utility for running tests with a timeout.
- CLI JSONL report generation.
- Load testing utility with baseline, mixed, and rollback scenarios.
- p95, error rate, SLI, and SLO calculations.
- GitHub Actions CI/CD workflow.
- Docker image artifacts for v1 and v2.
- SHA256 checksums for generated image archives.
- Staging deployment and production artifact promotion checks.
- Project documentation.

### Verified

- 17 application tests passed.
- 4 container-level tests passed.
- Prometheus metrics collection verified.
- Baseline and rollback scenarios achieved 100% SLI.
- Mixed scenario reproduced the expected 503 failures.
- Rollback restored successful service responses.
- Previously saved submissions remained available after simulated confirmation failures.
- Repeated requests with the same submission key returned the existing submission.
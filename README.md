# Vision-LLM SaaS Platform

This repository provides a reference implementation of a multi-stage SaaS platform that combines Ultralytics YOLO-based computer vision with Microsoft's BitNet language model. The system is delivered as a FastAPI application orchestrated with Docker Compose and includes persistence, Firebase integrations, RabbitMQ-backed post-processing, monitoring, and a growing automated test-suite.

## Table of Contents
- [Architecture Overview](#architecture-overview)
- [Services](#services)
- [Stage Mapping](#stage-mapping)
- [Local Development](#local-development)
- [Running the Test Suite](#running-the-test-suite)
- [Containerization & Deployment](#containerization--deployment)
- [Environment Variables](#environment-variables)
- [API Usage](#api-usage)
- [Post-processing Service](#post-processing-service)
- [Monitoring](#monitoring)
- [Security](#security)
- [Cost Estimation](#cost-estimation)
- [GitFlow Notes](#gitflow-notes)

## Architecture Overview

The platform exposes a unified API for two AI workloads:

1. **Vision** – powered by Ultralytics YOLO (default: `yolov8n.pt`) to analyse images and return detections.
2. **Language** – powered by Microsoft's BitNet LLM. A stub implementation is provided for local development; enabling the full model requires additional configuration.

Additional capabilities include:

- SQLite-backed persistence for all authenticated requests (Stage 4).
- Firebase-backed storage for model outputs with CRUD endpoints (Stage 5).
- RabbitMQ-enabled asynchronous post-processing microservice (Stage 6).
- Firebase-based authentication middleware (Stage 7).
- Prometheus monitoring endpoint for metrics scraping (Stage 9).
- Automated tests for services and APIs (Stage 10).

## Services

| Component | Description |
|-----------|-------------|
| `app` | FastAPI application exposing `/vision`, `/llm`, `/history`, `/firebase`, and `/metrics` endpoints. |
| `postprocess_service` | Standalone worker consuming RabbitMQ messages and persisting post-processed content. |
| `rabbitmq` | Message broker used to connect the main API with the worker service. |
| `db` | SQLite database (mounted volume) storing request logs. |
| `firebase` | External dependency used for authentication and storage (stubbed locally). |

## Stage Mapping

| Stage | Feature | Implementation Reference |
|-------|---------|--------------------------|
| 1 | Base inference code | `app/services/yolo_service.py`, `app/services/bitnet_service.py` |
| 2 | Containerization | `Dockerfile`, `services/postprocess_service/Dockerfile` |
| 3 | API exposure | `app/main.py`, routers in `app/routers/` |
| 4 | Persistence | `app/services/database.py`, `/history` endpoint |
| 5 | Firebase integration | `app/services/firebase_service.py`, `/firebase` endpoints |
| 6 | Second service & RabbitMQ | `services/postprocess_service/app.py`, `app/services/rabbitmq_client.py`, `docker-compose.yml` |
| 7 | Authentication | `app/dependencies.py` leveraging Firebase | 
| 8 | Cost estimation | [Cost Estimation](#cost-estimation) section |
| 9 | Monitoring | Prometheus instrumentation in `app/main.py` |
| 10 | Tests | `tests/` directory |
| 11 | Security | Authentication, CORS, and secrets management via environment variables |

## Local Development

Install the dependencies (Python 3.10+ recommended):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the FastAPI application locally:

```bash
export APP_STUB_MODE=1
export APP_BITNET_ENABLED=0
uvicorn app.main:app --reload
```

Authentication in development uses the stub token `test-token` defined in `FirebaseClient.verify_token`.

## Running the Test Suite

```bash
pytest
```

## Containerization & Deployment

### Build images

```bash
docker compose build
```

### Run the full stack

```bash
docker compose up
```

The Compose stack launches:

- `api`: FastAPI application.
- `postprocess`: RabbitMQ consumer worker.
- `rabbitmq`: message broker used between services.

SQLite data and Firebase stub storage are persisted under the `data/` directory mounted into containers.

### FastAPI Documentation

Once the stack is up, the OpenAPI docs are available at `http://localhost:8000/docs` and the metrics endpoint at `http://localhost:8000/metrics`.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_STUB_MODE` | `1` | When set to `0`, enables real integrations for YOLO, BitNet, Firebase, and RabbitMQ. |
| `APP_YOLO_MODEL` | `yolov8n.pt` | Ultralytics model to load. |
| `APP_BITNET_ENABLED` | `0` | Set to `1` to attempt loading a local BitNet model. |
| `APP_BITNET_MODEL` | `microsoft/BitNet-small` | Hugging Face identifier for the BitNet model. |
| `APP_DATABASE_URL` | `sqlite:///./data/app.db` | SQLAlchemy database URL. |
| `APP_FIREBASE_CREDENTIALS` | _unset_ | Path to Firebase service account credentials (JSON). |
| `APP_FIREBASE_PROJECT_ID` | _unset_ | Firebase project identifier. |
| `RABBITMQ_URL` | `amqp://guest:guest@rabbitmq//` | RabbitMQ connection string used by the API service. |

When running in production mode (`APP_STUB_MODE=0`) ensure the Firebase credentials are mounted inside the container and the BitNet weights are accessible on disk.

## API Usage

All endpoints require a Bearer token. For local testing use `test-token`.

### Vision Detection

```bash
curl -X POST \
  -H "Authorization: Bearer test-token" \
  -F "file=@examples/sample.jpg" \
  http://localhost:8000/vision/predict
```

Response:

```json
{
  "detections": [
    {
      "class_name": "object",
      "confidence": 0.42,
      "box": {"xmin": 0, "ymin": 0, "xmax": 10, "ymax": 10}
    }
  ]
}
```

### LLM Generation

```bash
curl -X POST \
  -H "Authorization: Bearer test-token" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Summarise the uploaded image", "max_new_tokens": 32}' \
  http://localhost:8000/llm/generate
```

Response:

```json
{"output": "Stub response to: Summarise the uploaded image"}
```

### History Retrieval

```bash
curl -H "Authorization: Bearer test-token" http://localhost:8000/history/
```

### Firebase Storage

```bash
curl -X POST \
  -H "Authorization: Bearer test-token" \
  -H "Content-Type: application/json" \
  -d '{"key": "image-1", "payload": {"summary": "..."}}' \
  http://localhost:8000/firebase/store
```

## Post-processing Service

The worker consumes messages published on the `llm_postprocess` queue by the `/llm/generate` endpoint. The default implementation appends the payload to `data/postprocess.log`. Replace this behaviour with domain-specific business logic as needed.

## Monitoring

Prometheus metrics are exposed on `/metrics`. Combine with Grafana or other tooling for dashboards. RabbitMQ also offers an administrative UI when the management plugin is enabled.

## Security

- Firebase-based authentication ensures that only verified tokens can access the API (Stage 7).
- CORS middleware restricts cross-origin access.
- Secrets such as Firebase credentials are provided via environment variables.
- All external services are isolated within Docker networks when using Docker Compose.

## Cost Estimation

Let:

- `Cv` be the monthly compute cost for the YOLO service to serve 100 users.
- `Cl` be the monthly compute cost for the BitNet service to serve 100 users.
- `Cr` be the cost for the RabbitMQ-based post-processing service scaled to 100,000 users.
- `F` be the fixed Firebase storage cost (Stage 8 requirement).

The total monthly cost is:

```
Total = Cv + Cl + Cr + F
```

If auto-scaling introduces per-request pricing with unit costs `pv`, `pl`, and `pr` respectively, and requests per month are `Rv`, `Rl`, `Rr`, the extended formula becomes:

```
Total = (Cv + pv * Rv) + (Cl + pl * Rl) + (Cr + pr * Rr) + F
```

Discuss these components in video deliverables by substituting realistic pricing based on the chosen infrastructure provider (e.g., Azure, AWS, GCP).

## GitFlow Notes

- Create feature branches from `develop`.
- Merge into `main` only after QA is complete.
- Version tags follow semantic versioning (`vX.Y.Z`).

# AI-Powered DevOps & Incident Management Platform

An intelligent incident management platform designed to assist software engineering teams with application log analysis, incident detection, contextual diagnostics, and approval-based remediation planning.

## Key Features

- Structured application log ingestion
- Automated error-spike detection
- Rule-based incident classification
- Service-level log analysis
- Trace ID tracking
- AI-assisted diagnostic recommendations
- Runbook-based contextual investigation
- Incident severity and status tracking
- Remediation approval workflows
- Prometheus-compatible monitoring metrics
- Optional Grafana monitoring configuration
- Authentication and audit logging

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React.js, Vite, CSS |
| Backend | Python, FastAPI |
| AI Integration | Google Gemini API |
| Database | SQLite, PostgreSQL |
| Monitoring | Prometheus, Grafana |
| Containerization | Docker, Docker Compose |
| CI | GitHub Actions |

## System Architecture

```mermaid
flowchart TD
    A[Application Logs] --> B[Log Ingestion API]
    B --> C[Incident Detection Engine]
    C --> D[Incident Management]
    D --> E[Log and Runbook Retrieval]
    E --> F[Gemini AI Diagnostics]
    F --> G[Remediation Proposal]
    G --> H[Human Approval]
    D --> I[(Database)]
    B --> J[Prometheus Metrics]
    J --> K[Grafana]
```

## Project Structure

```text
.
├── app.py
├── frontend/
│   └── src/
├── observability/
│   └── prometheus.yml
├── tests/
├── .github/workflows/
├── .env.example
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── compose.observability.yaml
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12+
- Node.js 22+
- npm
- Docker (optional)

### Installation

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment.

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Build the frontend:

```bash
cd frontend
npm ci
npm run build
cd ..
```

Start the application:

```bash
uvicorn app:app --host 127.0.0.1 --port 8083
```

Access the application at `http://localhost:8083`.

## Environment Configuration

Create a `.env` file using `.env.example` as a template.

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.5-flash
```

The platform supports simulated incidents and deterministic diagnostic responses without a Gemini API key.

## Local Demo Accounts

| Role | Username | Password |
|---|---|---|
| Administrator | admin | demo-admin-2026 |
| Viewer | viewer | demo-viewer-2026 |

These credentials are intended for local testing only.

## API Documentation

- Swagger UI: `http://localhost:8083/docs`
- Health endpoint: `http://localhost:8083/api/health`
- Monitoring metrics: `http://localhost:8083/metrics`

## Docker Deployment

Configure the environment variables in `.env` and run:

```bash
docker compose up --build
```

## Monitoring and Observability

To start the optional monitoring services, configure the Grafana password in `.env` and run:

```bash
docker compose -f compose.yaml -f compose.observability.yaml up --build
```

| Service | URL |
|---|---|
| Application | http://localhost:8083 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Configure `http://prometheus:9090` as the Grafana Prometheus data source.

## Testing

```bash
python tests/smoke.py
python tests/test_provider.py
```

Tests cover log ingestion, incident detection, approval workflows, authorization, persistence, monitoring endpoints, and mocked Gemini API requests.

## Project Scope

Incident detection uses rule-based analysis of structured logs. AI diagnostics provide investigation recommendations rather than confirmed root causes. Remediation approvals record human decisions without automatically executing infrastructure changes.

Live distributed tracing, machine learning-based anomaly detection, and distributed infrastructure are outside the current implementation.

Local functionality tests have passed. Live Gemini requests, PostgreSQL deployment, and the optional monitoring stack require separate verification.
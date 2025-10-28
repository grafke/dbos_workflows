# DBOS Workflows

A standalone web UI for monitoring and managing DBOS workflows. This application connects directly to the DBOS system database and provides a clean interface for viewing workflow status, steps, queues, and more.

## Features

- **Real-time Workflow Monitoring**: View all workflows with filtering and search
- **Workflow Details**: Inspect workflow steps, inputs, outputs, and events
- **Workflow Management**: Cancel, resume, and restart workflows
- **Queue Monitoring**: View workflows in queues with their status
- **No CORS Issues**: Standalone app that serves both the UI and API
- **Multiple Deployment Options**: Run locally with Python or in Docker

## Architecture

This is a standalone FastAPI application that:
1. Connects to your DBOS system database using `DBOSClient`
2. Provides REST API endpoints for workflow management
3. Serves a modern web UI for visualization and control

Unlike the DBOS admin server (which has CORS restrictions), this standalone app serves both the frontend and backend from the same origin, eliminating CORS issues entirely.

## Prerequisites

- Python 3.13+ (for local deployment)
- Docker (for containerized deployment)
- Access to a DBOS system database

## Quick Start

### Option 1: Run Locally

1. Install dependencies:
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

2. Start the server:
```bash
# Using the default database from the example app
make start

# Or specify a custom database
DBOS_SYSTEM_DATABASE_URL=postgresql://user:pass@localhost/dbos make start

# Or run on a different port
PORT=9000 make start
```

3. Open your browser to http://localhost:8080

### Option 2: Run with Docker

1. Build and start:
```bash
make docker-up
```

2. View logs:
```bash
make logs
```

3. Stop the container:
```bash
make docker-down
```

## Makefile Commands

| Command | Description |
|---------|-------------|
| `make start` | Start the UI server locally with Python |
| `make down` | Stop the local Python server |
| `make build` | Build the Docker image |
| `make docker-up` | Start the UI in a Docker container |
| `make docker-down` | Stop and remove the Docker container |
| `make logs` | View Docker container logs |
| `make clean` | Remove Python cache and Docker images |
| `make help` | Show help message with examples |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DBOS_SYSTEM_DATABASE_URL` | Database connection string | `sqlite:///./demo.sqlite` |
| `PORT` | Server port | `8080` |

## Connection String Examples

### SQLite (Local Development)
```bash
DBOS_SYSTEM_DATABASE_URL=sqlite:///path/to/database.sqlite
```

### PostgreSQL (Production)
```bash
DBOS_SYSTEM_DATABASE_URL=postgresql://username:password@host:5432/database
```

### PostgreSQL (with SSL)
```bash
DBOS_SYSTEM_DATABASE_URL=postgresql://username:password@host:5432/database?sslmode=require
```

## Usage Guide

### Viewing Workflows

1. Navigate to the **Workflows** tab
2. Use filters to search by:
   - Workflow ID or prefix
   - Status (PENDING, SUCCESS, ERROR, etc.)
   - Workflow name
   - Limit results
3. Click **Search** to apply filters
4. Click **Refresh** to reload the current view

### Viewing Workflow Details

1. Click **View Details** on any workflow card
2. See comprehensive information:
   - Workflow status and metadata
   - Input and output values
   - All events published by the workflow
   - Step-by-step execution details
   - Errors (if any)

### Managing Workflows

- **Cancel**: Stop a running workflow
- **Resume**: Continue a cancelled or failed workflow
- **Restart**: Create a new workflow execution from the beginning

### Monitoring Queues

1. Navigate to the **Queues** tab
2. Filter by queue name or status
3. View all workflows currently enqueued
4. Click on any workflow to see its details

## API Endpoints

The application exposes these REST API endpoints:

### Workflow Management
- `POST /api/workflows` - List workflows with filters
- `GET /api/workflows/{workflow_id}` - Get workflow details
- `GET /api/workflows/{workflow_id}/steps` - Get workflow steps
- `POST /api/workflows/{workflow_id}/cancel` - Cancel a workflow
- `POST /api/workflows/{workflow_id}/resume` - Resume a workflow
- `POST /api/workflows/{workflow_id}/restart` - Restart a workflow
- `POST /api/workflows/{workflow_id}/fork` - Fork a workflow from a step

### Queue Management
- `POST /api/queues` - List enqueued workflows

### Events and Messages
- `GET /api/workflows/{workflow_id}/events` - Get all workflow events
- `GET /api/workflows/{workflow_id}/event/{key}` - Get a specific event
- `POST /api/workflows/{workflow_id}/send` - Send a message to a workflow

### Health
- `GET /api/health` - Health check and database info

## Connecting to Multiple Databases

You can run multiple instances of the monitor to connect to different DBOS applications:

```bash
# Monitor app 1 on port 8080
DBOS_SYSTEM_DATABASE_URL=sqlite:///app1.sqlite PORT=8080 make start

# Monitor app 2 on port 8081 (in another terminal)
DBOS_SYSTEM_DATABASE_URL=postgresql://localhost/app2 PORT=8081 make start
```

## Docker Deployment

### Build and Run
```bash
# Build the image
docker build -t dbos-workflow-monitor .

# Run with SQLite (mount database file)
docker run -d \
  -p 8080:8080 \
  -v $(pwd)/../../dbos:/data \
  -e DBOS_SYSTEM_DATABASE_URL=sqlite:///data/dbos_admin_demo.sqlite \
  dbos-workflow-monitor

# Run with PostgreSQL
docker run -d \
  -p 8080:8080 \
  -e DBOS_SYSTEM_DATABASE_URL=postgresql://user:pass@host:5432/dbos \
  dbos-workflow-monitor
```

### Docker Compose Example
```yaml
version: '3.8'

services:
  dbos-workflows:
    build: .
    ports:
      - "8080:8080"
    environment:
      - DBOS_SYSTEM_DATABASE_URL=postgresql://user:pass@postgres:5432/dbos
    depends_on:
      - postgres

  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: dbos
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## Troubleshooting

### Cannot connect to database
- Verify `DBOS_SYSTEM_DATABASE_URL` is correct
- For PostgreSQL, ensure the host is reachable
- For SQLite, ensure the file path exists and is readable

### Port already in use
```bash
# Use a different port
PORT=9000 make start
```

### Docker container won't start
```bash
# Check logs
make logs

# Rebuild the image
make clean
make build
```

## Development

The application structure:
```
dbos_ui/
├── app.py              # FastAPI application with DBOSClient
├── static/
│   └── index.html      # Web UI (HTML/CSS/JS)
├── requirements.txt    # Python dependencies
├── Dockerfile          # Container image definition
├── Makefile           # Build and run commands
└── README.md          # This file
```

### Adding New Features

1. Add API endpoints in `app.py`
2. Add UI functionality in `static/index.html`
3. Test locally with `make start`
4. Rebuild Docker image with `make build`

## License

This is a standalone monitoring tool for DBOS applications.

## Support

For DBOS documentation, visit: https://docs.dbos.dev

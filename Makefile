.PHONY: start down build clean logs help compose-up compose-down

# Default DBOS system database URL (can be overridden)
# Note: SQLite uses 3 slashes for relative paths, 4 for absolute on Unix/macOS
DBOS_SYSTEM_DATABASE_URL ?= 
PORT ?= 8080

help:
	@echo "DBOS Workflows - Available Commands:"
	@echo ""
	@echo "Local Development (Python):"
	@echo "  make start         - Start the UI server (Python/FastAPI)"
	@echo "  make down          - Stop the UI server"
	@echo ""
	@echo "Docker (single container):"
	@echo "  make build         - Build the Docker image"
	@echo "  make docker-up     - Start the UI server in Docker"
	@echo "  make docker-down   - Stop the Docker container"
	@echo "  make logs          - View Docker container logs"
	@echo ""
	@echo "Docker Compose (recommended):"
	@echo "  make compose-up    - Start with docker-compose"
	@echo "  make compose-down  - Stop docker-compose stack"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean         - Remove Python cache and Docker images"
	@echo ""
	@echo "Environment Variables:"
	@echo "  DBOS_SYSTEM_DATABASE_URL  - Database connection string"
	@echo "  PORT                      - Server port (default: 8080)"
	@echo ""
	@echo "Examples:"
	@echo "  make start"
	@echo "  DBOS_SYSTEM_DATABASE_URL=postgresql://user:pass@localhost/dbos make start"
	@echo "  PORT=9000 make compose-up"

# Start the server locally (non-Docker)
start:
	@echo "Starting DBOS Workflows on http://localhost:$(PORT)"
	@echo "Database: $(DBOS_SYSTEM_DATABASE_URL)"
	@DBOS_SYSTEM_DATABASE_URL=$(DBOS_SYSTEM_DATABASE_URL) PORT=$(PORT) uv run app.py

# Stop the server (if running in background)
down:
	@echo "Stopping DBOS Workflows..."
	@pkill -f "uv run app.py" || echo "No running server found"

# Build Docker image
build:
	@echo "Building Docker image..."
	docker build --no-cache -t dbos-workflow-monitor:latest .
	@echo "Build complete!"

# Start in Docker
docker-up: build
	@echo "Starting DBOS Workflows in Docker..."
	docker run -d \
		--name dbos-workflows \
		-p $(PORT):8080 \
		-e DBOS_SYSTEM_DATABASE_URL=$(DBOS_SYSTEM_DATABASE_URL) \
		dbos-workflow-monitor:latest
	@echo "Monitor running at http://localhost:$(PORT)"
	@echo "Use 'make logs' to view logs"
	@echo "Use 'make docker-down' to stop"

# Stop Docker container
docker-down:
	@echo "Stopping and removing Docker container..."
	docker stop dbos-workflows || true
	docker rm dbos-workflows || true
	@echo "Stopped!"

# View Docker logs
logs:
	docker logs -f dbos-workflows

# Start with Docker Compose
compose-up:
	@echo "Starting DBOS Workflows with Docker Compose..."
	DBOS_SYSTEM_DATABASE_URL=$(DBOS_SYSTEM_DATABASE_URL) PORT=$(PORT) docker-compose up -d
	@echo "Monitor running at http://localhost:$(PORT)"
	@echo "Use 'make logs' or 'docker-compose logs -f' to view logs"
	@echo "Use 'make compose-down' to stop"

# Stop Docker Compose
compose-down:
	@echo "Stopping Docker Compose stack..."
	docker-compose down
	@echo "Stopped!"

# Clean up
clean:
	@echo "Cleaning up..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@docker rmi dbos-workflow-monitor:latest 2>/dev/null || true
	@docker-compose down --rmi all 2>/dev/null || true
	@echo "Clean complete!"

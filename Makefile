.PHONY: help setup install test ingest run clean docker-up docker-down

# Default target
help:
	@echo "SiteGPT Makefile Commands:"
	@echo "  make setup      - Initial setup (create venv, install deps)"
	@echo "  make install    - Install Python dependencies"
	@echo "  make test       - Run setup verification test"
	@echo "  make ingest     - Ingest all documents"
	@echo "  make run        - Start the Chainlit app"
	@echo "  make docker-up  - Start Qdrant container"
	@echo "  make docker-down - Stop Qdrant container"
	@echo "  make clean      - Clean cache and temporary files"

# Setup virtual environment and install dependencies
setup:
	@echo "Creating virtual environment..."
	python3 -m venv sitegpt_env
	@echo "Activating environment and installing dependencies..."
	. sitegpt_env/bin/activate && pip install --upgrade pip
	. sitegpt_env/bin/activate && pip install -r requirements.txt
	@echo "Setup complete! Activate with: source sitegpt_env/bin/activate"

# Install/update dependencies
install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt

# Run setup verification
test:
	@echo "Running setup verification..."
	python scripts/test_setup.py

# Ingest documents
ingest:
	@echo "Ingesting documents..."
	python scripts/ingest_documents.py

# Run the application
run:
	@echo "Starting SiteGPT..."
	chainlit run src/app.py

# Docker commands
docker-up:
	@echo "Starting Qdrant container..."
	cd docker && docker-compose -f qdrant-docker-compose.yml up -d

# Stop docker containers
docker-down:
	@echo "Stopping Qdrant container..."
	cd docker && docker-compose -f qdrant-docker-compose.yml down

# Clean temporary files
clean:
	@echo "Cleaning temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .chainlit/cache 2>/dev/null || true
	@echo "Clean complete!"
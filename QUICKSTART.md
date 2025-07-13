# SiteGPT Quick Start Guide

## Prerequisites

- Python 3.8+
- Docker
- Access to AI Workhorse (for Qdrant and Ollama)
- Mac Mini M4 (for development)

## Step 1: Environment Setup

```bash
# Clone the repository
cd ~/Desktop/projects/sitegpt

# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# - Set WORKHORSE_IP to your AI Workhorse IP address
# - Update other settings as needed

# Create virtual environment
make setup
# OR manually:
python3 -m venv sitegpt_env
source sitegpt_env/bin/activate
pip install -r requirements.txt
```

## Step 2: Start Qdrant on Workhorse

```bash
# SSH to your AI Workhorse
ssh workhorse

# Navigate to project (or copy docker files)
cd ~/sitegpt/docker

# Start Qdrant
docker-compose -f qdrant-docker-compose.yml up -d

# Verify it's running
docker ps
curl http://localhost:6333/health
```

## Step 3: Install Ollama on Workhorse

```bash
# Still on Workhorse
curl -fsSL https://ollama.com/install.sh | sh

# Pull a model
ollama pull llama2

# Test the model
ollama run llama2 "Hello"
```

## Step 4: Add Sample Documents

```bash
# Back on Mac Mini
cd ~/Desktop/projects/sitegpt

# Create sample documents
mkdir -p data/siteA_docs data/global_docs

# Add some test documents (see data/README.md for examples)
echo "Site A emergency procedures..." > data/siteA_docs/safety_manual.txt
echo "Company policies..." > data/global_docs/company_policies.txt
```

## Step 5: Run Document Ingestion

```bash
# Ensure virtual environment is activated
source sitegpt_env/bin/activate

# Run ingestion
python scripts/ingest_documents.py

# You should see:
# - Documents being processed
# - Vectors uploaded to Qdrant
# - Verification results
```

## Step 6: Start the Application

```bash
# Start Chainlit app
chainlit run src/app.py

# OR use make
make run
```

## Step 7: Test the System

1. Open browser to http://localhost:8000
2. You'll see the SiteGPT interface
3. Try these test queries:
   - "Where is the emergency power switch?"
   - "What is the current temperature?" (tests telemetry)
   - "/site Global" (switches to global context)
   - "What are the company policies?"

## Troubleshooting

### Can't connect to Qdrant
- Check WORKHORSE_IP in .env
- Ensure Qdrant container is running on Workhorse
- Test connectivity: `curl http://<WORKHORSE_IP>:6333/health`

### Ollama not responding
- Verify Ollama is installed: `ollama --version`
- Check if model is downloaded: `ollama list`
- Test API: `curl http://<WORKHORSE_IP>:11434/api/tags`

### No documents found
- Ensure documents exist in data/ directories
- Check file extensions (.txt, .pdf, .md)
- Run ingestion script again

### Import errors
- Activate virtual environment
- Run `pip install -r requirements.txt`
- Use `make test` to verify setup

## Next Steps

- Add more documents to the data directories
- Configure additional sites
- Set up production deployment
- Integrate real telemetry data
- Add Telegram bot interface
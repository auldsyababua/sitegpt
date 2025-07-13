# SiteGPT MVP

## Overview

SiteGPT is a site-specific Retrieval-Augmented Generation (RAG) AI assistant tailored for bitcoin mining operations. It functions as an intelligent chatbot that can answer questions using both stored documentation and live operational data.

## Key Features

- **Site-Specific Document Q&A**: Query manuals, procedures, and records specific to each mining site
- **Global Knowledge Access**: Access company-wide policies and best practices
- **Real-time Telemetry Integration**: Check live SCADA readings, miner performance, and weather conditions
- **Multi-Site Support**: Switch between different site contexts with isolated knowledge bases
- **Chat Interface**: User-friendly web interface built with Chainlit

## Architecture

### Components

1. **LLM Backend** (AI Workhorse)
   - Local LLM model serving (Ollama or similar)
   - High-performance inference on RTX 5090

2. **Vector Store** (AI Workhorse)
   - Qdrant vector database for document embeddings
   - Site-specific filtering via metadata

3. **RAG Orchestrator** (Mac Mini M4)
   - Chainlit-based web interface
   - Document retrieval and prompt construction
   - Telemetry integration

4. **Storage** (Unraid NAS)
   - Document storage
   - Logs and feedback data
   - Backup services

## Quick Start

### Prerequisites

- Python 3.x
- Docker
- 10GbE network connection between Mac Mini and AI Workhorse
- Sufficient GPU memory (32GB recommended)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd sitegpt
```

2. Create virtual environment:
```bash
python3 -m venv sitegpt_env
source sitegpt_env/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start Qdrant on Workhorse:
```bash
cd docker
docker-compose -f qdrant-docker-compose.yml up -d
```

5. Ingest documents:
```bash
python scripts/ingest_documents.py
```

6. Run the application:
```bash
chainlit run src/app.py
```

## Project Structure

```
sitegpt/
├── data/               # Document storage
│   ├── siteA_docs/    # Site A specific documents
│   └── global_docs/   # Company-wide documents
├── docker/            # Docker compose files
├── docs/              # Project documentation
├── logs/              # Application logs
├── scripts/           # Utility scripts
│   └── ingest_documents.py
├── src/               # Main application code
│   └── app.py        # Chainlit application
└── tests/             # Test files
```

## Development Phases

### Phase 1: Environment Setup ✓
- Python environment configuration
- Docker installation
- Network connectivity verification

### Phase 2: Vector Database Setup ✓
- Qdrant deployment on Workhorse
- Connectivity testing

### Phase 3: Document Ingestion ✓
- Text extraction and chunking
- Embedding generation
- Vector storage with metadata

### Phase 4: LLM Backend ✓
- Model deployment (Ollama)
- API configuration

### Phase 5: Basic Chat Interface ✓
- Chainlit setup
- Basic message handling

### Phase 6: RAG Integration ✓
- Document retrieval
- Context-aware responses

### Phase 7: LLM Generation ✓
- Prompt construction
- Streaming responses

### Phase 8: Telemetry Integration ✓
- Live data fetching
- Context augmentation

### Phase 9: Multi-Site Support ✓
- Site context switching
- Isolated knowledge bases

### Phase 10: Logging & Feedback ✓
- Usage logging
- Performance monitoring

## Usage

1. Access the chat interface at http://localhost:8000
2. Select the active site from the dropdown
3. Ask questions about:
   - Site procedures: "How do I restart miner #12?"
   - Live status: "What's the current hashrate?"
   - Company policies: "What's the emergency contact procedure?"

## Configuration

### Environment Variables

```bash
# Workhorse connection
WORKHORSE_IP=<workhorse-ip>
QDRANT_PORT=6333
OLLAMA_PORT=11434

# Site configuration
DEFAULT_SITE=SiteA
```

### Adding New Sites

1. Create document directory: `data/siteB_docs/`
2. Add site documents
3. Run ingestion: `python scripts/ingest_documents.py --site siteB`
4. Update telemetry configuration in `app.py`

## Deployment

### Hardware Requirements

- **AI Workhorse**: AMD Ryzen 9950X, RTX 5090, 128GB RAM
- **Mac Mini M4**: Control plane and UI hosting
- **Network**: 10GbE direct connection recommended

### Network Architecture

- Mac Mini ↔ AI Workhorse: 10GbE direct link
- Storage: NAS accessible via 2.5GbE
- External access: Via Tailscale VPN

## Troubleshooting

### Common Issues

1. **Connection to Qdrant fails**
   - Verify Docker container is running
   - Check firewall settings
   - Confirm network connectivity

2. **Model responses are slow**
   - Check GPU utilization
   - Consider smaller model or quantization
   - Verify 10GbE link is active

3. **Document retrieval returns empty**
   - Verify ingestion completed
   - Check site filter in queries
   - Confirm embeddings were generated

## Contributing

This is an internal MVP project. For questions or issues, contact the development team.

## License

Internal use only - not for distribution.

## Acknowledgments

- Qdrant for vector search
- Chainlit for chat interface
- Ollama for local LLM serving
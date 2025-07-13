# SiteGPT Implementation Phases

This document contains the step-by-step implementation plan from the design document.

## Phase 1: Environment & Dependencies Setup ✓

**Description**: Prepare the development environment by installing required software and ensuring all prerequisite services are available.

**Tasks**:
1. Install Python 3.x on Mac Mini
2. Create virtual environment
3. Install required packages (chainlit, langchain, qdrant-client, etc.)
4. Verify Docker installation
5. Test network connectivity between Mac and Workhorse

**Status**: Complete

---

## Phase 2: Launch Vector Database (Qdrant) on Workhorse

**Description**: Deploy the Qdrant vector database to store document embeddings.

**Tasks**:
1. Create Docker Compose file for Qdrant
2. Start Qdrant container on Workhorse
3. Test connectivity from Mac Mini
4. Create test collection
5. Verify persistence

**Commands**:
```bash
# On Workhorse
cd ~/sitegpt/docker
docker-compose -f qdrant-docker-compose.yml up -d

# On Mac
python scripts/test_qdrant_connection.py
```

---

## Phase 3: Document Ingestion & Embedding Pipeline

**Description**: Implement script to ingest documents and store embeddings.

**Tasks**:
1. Create ingestion script
2. Implement text extraction (PDF, TXT)
3. Add text chunking logic
4. Generate embeddings
5. Store in Qdrant with metadata
6. Verify with test query

**Commands**:
```bash
python scripts/ingest_documents.py
```

---

## Phase 4: Model Backend Deployment (LLM Server)

**Description**: Set up local LLM model serving on Workhorse.

**Tasks**:
1. Install Ollama on Workhorse
2. Download suitable model (e.g., Llama-2-7b)
3. Start model server
4. Test from Mac via API
5. Verify streaming capability

**Commands**:
```bash
# On Workhorse
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama2

# Test
curl http://workhorse:11434/api/generate -d '{"model": "llama2", "prompt": "Hello"}'
```

---

## Phase 5: Basic Chainlit Chat Interface

**Description**: Create basic web-based chat interface.

**Tasks**:
1. Create app.py with Chainlit
2. Implement basic message handler
3. Test UI loads correctly
4. Verify message flow

**Commands**:
```bash
chainlit run src/app.py
```

---

## Phase 6: Integrate Document Retrieval into Chat

**Description**: Add RAG capabilities to retrieve relevant documents.

**Tasks**:
1. Connect to Qdrant from Chainlit
2. Implement query embedding
3. Add retrieval logic with site filtering
4. Display retrieved chunks
5. Test with known queries

---

## Phase 7: Incorporate LLM Generation with Context

**Description**: Generate answers using retrieved context.

**Tasks**:
1. Build prompt template
2. Connect to Ollama API
3. Stream responses to UI
4. Handle errors gracefully
5. Test context-aware answers

---

## Phase 8: Real-Time Telemetry Integration

**Description**: Add live data capabilities.

**Tasks**:
1. Create telemetry data structure
2. Implement keyword detection
3. Add telemetry to context
4. Test with status queries
5. Simulate data updates

---

## Phase 9: Multi-Site Agent Switching UI

**Description**: Add site context switching.

**Tasks**:
1. Add site selector to UI
2. Implement context switching
3. Clear conversation on switch
4. Test isolation between sites
5. Add switch logging

---

## Phase 10: Logging and Feedback Collection

**Description**: Implement usage logging.

**Tasks**:
1. Create log file handler
2. Log all interactions
3. Add site switch events
4. Implement log rotation
5. Test log analysis

---

## Post-MVP Enhancements

### Telegram Integration
- Create Telegram bot
- Connect to existing backend
- Handle authentication

### Production Deployment
- Containerize Chainlit app
- Set up Nginx reverse proxy
- Configure SSL/TLS
- Add authentication layer

### Additional Sites
- Create ingestion scripts per site
- Update telemetry configuration
- Test site isolation

### Performance Optimization
- Implement caching layer
- Optimize embedding batch size
- Add connection pooling
- Monitor resource usage
# Task Definition
Deploy the Qdrant vector database on the AI Workhorse server using Docker, configure it for SiteGPT's document storage needs, and verify connectivity from the Mac Mini development machine.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: Vector database deployment for RAG system
- **Tech Stack**: Qdrant v1.10.1, Docker, Python qdrant-client
- **Key Dependencies**: Docker on Workhorse, qdrant-client on Mac

## Relevant File Locations
### Primary Files to Modify
- `docker/qdrant-docker-compose.yml`: Docker Compose configuration for Qdrant
- `scripts/test_qdrant_connection.py`: (to be created) Connection test script

### Reference Files (Read-Only)
- `.env`: Contains QDRANT_HOST and QDRANT_PORT settings
- `scripts/ingest_documents.py`: Shows how Qdrant will be used (lines 34-36)
- `src/app.py`: Shows Qdrant client initialization (line 33)

## Current Implementation Details
### Existing Code Structure
```yaml
# From docker/qdrant-docker-compose.yml
version: '3.8'

services:
  qdrant:
    image: qdrant/qdrant:v1.10.1
    container_name: sitegpt_qdrant
    restart: unless-stopped
    ports:
      - "6333:6333"
      - "6334:6334"  # gRPC port
    volumes:
      - ./qdrant_data:/qdrant/storage:z
    environment:
      - QDRANT__SERVICE__GRPC_PORT=6334
      - QDRANT__LOG_LEVEL=INFO
    networks:
      - sitegpt_net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:6333/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

```python
# From src/app.py - Qdrant client initialization
qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
```

## Data Flow
1. Docker Compose starts Qdrant container on Workhorse
2. Qdrant binds to port 6333 (HTTP) and 6334 (gRPC)
3. Data persists to ./qdrant_data volume
4. Mac Mini connects via network to Workhorse:6333
5. Python client performs vector operations

## Specific Requirements

### Functional Requirements
- Qdrant must run on Workhorse (192.168.1.199)
- Persistent storage in docker/qdrant_data directory
- Accessible from Mac Mini via HTTP API on port 6333
- Health check endpoint responding at /health
- Support for cosine similarity metric
- Handle vectors of dimension 384 (all-MiniLM-L6-v2)

### Technical Constraints
- Performance: Use 10GbE link for vector operations
- Security: Only accessible within local network
- Compatibility: Qdrant v1.10.1 for client compatibility
- Storage: NVMe on Workhorse for speed

## Integration Points

### Network Configuration
- Workhorse IPs:
  - Router Network: 192.168.1.199
  - Direct 10GbE: 10.0.0.2
- Ports:
  - HTTP API: 6333
  - gRPC: 6334 (optional)

### Docker Environment
- Docker Networks on Workhorse:
  - ai-stack-network: 172.19.0.1/16
  - Can create sitegpt_net or use existing

## Implementation Guidelines

### Code Patterns to Follow
1. Docker Compose: Use version 3.8 format
2. Volume Mounts: Use :z suffix for SELinux if needed
3. Health Checks: Include health check configuration

### Avoid These Patterns
1. Host Networking: Use bridge networking instead
2. Root User: Run container as non-root if possible

## Testing Requirements
- Connection Test: HTTP GET to health endpoint
- Client Test: Create and query test collection
- Persistence Test: Data survives container restart

## Step-by-Step Implementation Plan

1. **Copy Docker Files to Workhorse**
   - File: docker/qdrant-docker-compose.yml
   - Action: `scp docker/qdrant-docker-compose.yml 192.168.1.199:~/sitegpt/docker/`
   - Validation: File exists on Workhorse

2. **Create Data Directory on Workhorse**
   - File: SSH session
   - Action: `ssh 192.168.1.199 'mkdir -p ~/sitegpt/docker/qdrant_data'`
   - Validation: Directory created with correct permissions

3. **Start Qdrant Container**
   - File: docker-compose on Workhorse
   - Action: `ssh 192.168.1.199 'cd ~/sitegpt/docker && docker-compose -f qdrant-docker-compose.yml up -d'`
   - Validation: Container running (docker ps shows sitegpt_qdrant)

4. **Verify Container Health**
   - File: Terminal
   - Action: `curl http://192.168.1.199:6333/health`
   - Validation: Returns {"title":"qdrant - vector search engine","status":"ok"}

5. **Create Test Script**
   - File: scripts/test_qdrant_connection.py
   - Action: Create script with connection test
   - Validation: Script created with proper imports

6. **Test From Mac Mini**
   - File: scripts/test_qdrant_connection.py
   - Action: Run test script
   - Validation: Successfully creates collection and performs search

7. **Verify Persistence**
   - File: Docker on Workhorse
   - Action: Restart container and check data
   - Validation: Collections persist after restart

### Test Script Content
```python
#!/usr/bin/env python3
"""Test Qdrant connection and basic operations"""

import os
import sys
from pathlib import Path
import numpy as np

sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

load_dotenv()

QDRANT_HOST = os.getenv('QDRANT_HOST', '192.168.1.199')
QDRANT_PORT = int(os.getenv('QDRANT_PORT', 6333))

def test_qdrant():
    print(f"Connecting to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}...")
    
    # Initialize client
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
    
    # Test connection
    collections = client.get_collections()
    print(f"✓ Connected! Found {len(collections.collections)} collections")
    
    # Create test collection
    test_collection = "test_connection"
    if not any(col.name == test_collection for col in collections.collections):
        client.create_collection(
            collection_name=test_collection,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )
        print(f"✓ Created test collection: {test_collection}")
    
    # Insert test point
    test_vector = np.random.rand(384).tolist()
    client.upsert(
        collection_name=test_collection,
        points=[
            PointStruct(
                id=1,
                vector=test_vector,
                payload={"test": "data", "source": "test"}
            )
        ]
    )
    print("✓ Inserted test vector")
    
    # Search test
    results = client.search(
        collection_name=test_collection,
        query_vector=test_vector,
        limit=1
    )
    print(f"✓ Search successful! Found {len(results)} results")
    
    # Cleanup
    client.delete_collection(test_collection)
    print(f"✓ Cleaned up test collection")
    
    print("\n✅ All Qdrant tests passed!")

if __name__ == "__main__":
    test_qdrant()
```

## Success Criteria
- ✓ Qdrant container running on Workhorse
- ✓ Health endpoint responding on port 6333
- ✓ Mac Mini can connect via qdrant-client
- ✓ Test collection created and queried successfully
- ✓ Data persists in qdrant_data volume
- ✓ Container auto-restarts if Workhorse reboots
- ✓ Logs show no errors (docker logs sitegpt_qdrant)
- ✓ Memory usage reasonable (<2GB for empty instance)
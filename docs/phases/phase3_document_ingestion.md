# Task Definition
Implement a document ingestion pipeline that reads files from site-specific directories, extracts text, generates embeddings using a local model, and stores them in Qdrant with proper metadata for multi-site filtering.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: Document processing and vector storage pipeline
- **Tech Stack**: Python, sentence-transformers, PyPDF2, Qdrant
- **Key Dependencies**: sentence-transformers (all-MiniLM-L6-v2), qdrant-client, PyPDF2

## Relevant File Locations
### Primary Files to Modify
- `scripts/ingest_documents.py`: Main ingestion script
- `data/siteA_docs/`: Site A document directory
- `data/global_docs/`: Global document directory

### Reference Files (Read-Only)
- `data/siteA_docs/safety_manual.txt`: Sample Site A document
- `data/global_docs/company_policies.txt`: Sample global document
- `.env`: Contains Qdrant connection settings

## Current Implementation Details
### Existing Code Structure
```python
# From scripts/ingest_documents.py
class DocumentIngester:
    def __init__(self):
        self.qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)
        self.vector_size = self.embedding_model.get_sentence_embedding_dimension()
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), CHUNK_SIZE - CHUNK_OVERLAP):
            chunk_words = words[i : i + CHUNK_SIZE]
            chunk = " ".join(chunk_words)
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
```

### Configuration
```python
# Constants from ingest_documents.py
COLLECTION_NAME = "sitegpt_vectors"
CHUNK_SIZE = 400  # words
CHUNK_OVERLAP = 50  # words
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # 384 dimensions
```

## Data Flow
1. Read all files from data/siteA_docs and data/global_docs
2. Extract text based on file type (.txt, .pdf, .md)
3. Split text into overlapping chunks of ~400 words
4. Generate 384-dimensional embeddings for each chunk
5. Store in Qdrant with metadata: site, source, chunk_index
6. Verify ingestion with test query

## Specific Requirements

### Functional Requirements
- Support file types: .txt, .md, .pdf
- Chunk size: 400 words with 50-word overlap
- Metadata per chunk: site ("SiteA" or "Global"), source filename, chunk index
- Create collection "sitegpt_vectors" if not exists
- Use cosine similarity metric
- Progress output showing files processed
- Verification query after ingestion

### Technical Constraints
- Performance: Process 100 documents in <5 minutes
- Memory: Batch embeddings to avoid OOM
- Compatibility: Use all-MiniLM-L6-v2 (384 dims)
- Network: Use 192.168.1.199 for Qdrant

## Integration Points

### Qdrant Configuration
- Host: 192.168.1.199 (Workhorse)
- Port: 6333
- Collection: sitegpt_vectors
- Vector Size: 384
- Distance Metric: Cosine

### Embedding Model
- Model: sentence-transformers/all-MiniLM-L6-v2
- Dimensions: 384
- Local execution on Mac Mini

## Implementation Guidelines

### Code Patterns to Follow
1. UUID Generation: Use uuid.uuid4() for point IDs
2. Metadata Structure: {"site": str, "source": str, "chunk_index": int}
3. Error Handling: Skip files that can't be read, log errors

### Avoid These Patterns
1. Loading All Embeddings: Process in batches
2. Hardcoded Paths: Use Path objects and args

## Testing Requirements
- Test Documents: Use provided sample files
- Verification: Query for "emergency shutdown procedure"
- Expected Result: Should find content from safety_manual.txt

## Step-by-Step Implementation Plan

1. **Prepare Sample Documents**
   - File: data/ directories
   - Action: Ensure sample documents exist
   - Validation: Files readable with correct content

2. **Run Collection Setup**
   - File: scripts/ingest_documents.py
   - Action: `python scripts/ingest_documents.py`
   - Validation: "Created collection: sitegpt_vectors" or "already exists"

3. **Process Site A Documents**
   - File: data/siteA_docs/
   - Action: Script processes all files in directory
   - Validation: "Processing: safety_manual.txt" shown

4. **Process Global Documents**
   - File: data/global_docs/
   - Action: Script processes all files in directory
   - Validation: "Processing: company_policies.txt" shown

5. **Verify Embeddings**
   - File: Qdrant collection
   - Action: Script performs test search
   - Validation: "Sample search successful!" with score >0.7

6. **Check Collection Stats**
   - File: Terminal output
   - Action: View final statistics
   - Validation: Shows total vectors added

### Expected Output
```
$ python scripts/ingest_documents.py

Created collection: sitegpt_vectors
Collection info: 0 vectors, dimension: 384

Ingesting documents from data/siteA_docs for site: SiteA
Processing: safety_manual.txt
  Created 3 chunks

Uploading 3 vectors to Qdrant...
Successfully uploaded 3 vectors from 1 files

Verifying ingestion for site: SiteA
Sample search successful!
  Score: 0.8234
  Source: safety_manual.txt
  Text preview: Emergency Power Shutdown: The emergency power switch is located on the north wall of the main facil...

Ingesting documents from data/global_docs for site: Global
Processing: company_policies.txt
  Created 4 chunks

Uploading 4 vectors to Qdrant...
Successfully uploaded 4 vectors from 1 files

Verifying ingestion for site: Global
Sample search successful!
  Score: 0.6521
  Source: company_policies.txt
  Text preview: Company-Wide Bitcoin Mining Policies 1. Operational Standards All mining sites must maintain: - Mini...

Ingestion complete! Total vectors added: 7
```

## Success Criteria
- ✓ Collection "sitegpt_vectors" created in Qdrant
- ✓ All .txt files processed from both directories
- ✓ Embeddings generated with dimension 384
- ✓ Metadata includes site, source, and chunk_index
- ✓ Verification query returns relevant results
- ✓ Site filtering works (SiteA vs Global)
- ✓ No errors during processing
- ✓ Progress clearly shown in output
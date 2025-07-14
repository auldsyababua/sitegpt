# Task Definition
Enhance the Chainlit application to perform document retrieval from Qdrant when users ask questions, using the same embedding model to find relevant document chunks based on the active site context.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: RAG integration for chat interface
- **Tech Stack**: Python, Chainlit, Qdrant, sentence-transformers
- **Key Dependencies**: qdrant-client, sentence-transformers (all-MiniLM-L6-v2)

## Relevant File Locations
### Primary Files to Modify
- `src/app.py`: Add retrieval logic to message handler
- Lines 77-94: retrieve_documents function
- Lines 192-205: Current retrieval integration

### Reference Files (Read-Only)
- `scripts/ingest_documents.py`: Shows how documents were stored
- `.env`: Contains Qdrant connection settings

## Current Implementation Details
### Existing Code Structure
```python
# From src/app.py - Current retrieval function
def retrieve_documents(query: str, site: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """Retrieve relevant documents from Qdrant"""
    try:
        # Encode query
        query_vector = embedding_model.encode(query).tolist()
        
        # Search with site filter
        results = qdrant_client.search(
            collection_name="sitegpt_vectors",
            query_vector=query_vector,
            query_filter={"must": [{"key": "site", "match": {"value": site}}]},
            limit=top_k,
        )
        
        return results
    except Exception as e:
        print(f"Error retrieving documents: {e}")
        return []
```

### Current Message Handler
```python
# From src/app.py - Retrieval in message handler
# Retrieve relevant documents
docs = retrieve_documents(user_question, current_site)

# Build context from documents
context_parts = []
if docs:
    context_parts.append("Relevant information from documents:")
    for i, doc in enumerate(docs, 1):
        payload = doc.payload if hasattr(doc, "payload") else doc
        source = payload.get("source", "Unknown")
        # In real implementation, we'd store the text chunk in payload
        # For now, we'll use a placeholder
        context_parts.append(
            f"{i}. From {source}: [Document content would be here]"
        )
```

## Data Flow
1. User sends question in chat
2. Question encoded to 384-dim vector
3. Qdrant searched with site filter
4. Top 3 relevant chunks retrieved
5. Chunks formatted for display
6. Context shown to user (before LLM integration)

## Specific Requirements

### Functional Requirements
- Encode user questions using all-MiniLM-L6-v2
- Search only within current site's documents
- Retrieve top 3 most relevant chunks
- Display source filename and chunk content
- Show relevance scores for transparency
- Handle empty results gracefully
- Maintain <2 second response time

### Technical Constraints
- Performance: Embedding generation <500ms
- Memory: Reuse loaded embedding model
- Network: Use existing Qdrant connection
- Accuracy: Cosine similarity threshold >0.3

## Integration Points

### Qdrant Configuration
- Collection: sitegpt_vectors
- Host: 192.168.1.199
- Port: 6333
- Vector Size: 384
- Metadata Fields: site, source, chunk_index, text, full_text

### Embedding Model
- Model: all-MiniLM-L6-v2 (already loaded)
- Shared instance between ingestion and retrieval

## Implementation Guidelines

### Code Patterns to Follow
1. Error Handling: Catch and log Qdrant errors
2. Response Format: Consistent chunk display
3. Site Filtering: Always apply current_site filter

### Avoid These Patterns
1. Loading Model Per Request: Keep model in memory
2. Showing All Results: Limit to top_k

## Testing Requirements
- Known Query Test: "emergency shutdown"
- No Results Test: Random string query
- Site Isolation Test: Query after site switch
- Performance Test: Measure retrieval time

## Step-by-Step Implementation Plan

1. **Verify Model Loading**
   - File: src/app.py
   - Action: Ensure embedding_model initialized
   - Validation: No import errors on startup

2. **Update Retrieval Display**
   - File: src/app.py (line ~200)
   - Action: Replace placeholder with actual text
   - Validation: Real document content shown

3. **Test Known Query**
   - File: Browser chat
   - Action: Ask "Where is the emergency power switch?"
   - Validation: Retrieves from safety_manual.txt

4. **Test Site Filtering**
   - File: Browser chat
   - Action: Switch to Global, ask same question
   - Validation: No results (not in global docs)

5. **Add Score Display**
   - File: src/app.py
   - Action: Show similarity scores
   - Validation: Scores between 0-1 displayed

6. **Test No Results**
   - File: Browser chat
   - Action: Ask "zzxqwerty"
   - Validation: "No relevant documents found"

### Enhanced Retrieval Code
```python
# Updated retrieval section for on_message
async def on_message(message: cl.Message):
    """Handle incoming messages"""
    global current_site
    user_question = message.content.strip()
    
    # Skip retrieval for commands
    if user_question.startswith('/'):
        # ... handle commands ...
        return
    
    # Retrieve relevant documents
    thinking_msg = cl.Message(content="🔍 Searching documents...")
    await thinking_msg.send()
    
    docs = retrieve_documents(user_question, current_site)
    
    # Build response with retrieved documents
    if docs:
        response_parts = [f"**Found {len(docs)} relevant documents from {current_site}:**\n"]
        
        for i, doc in enumerate(docs, 1):
            score = doc.score
            payload = doc.payload
            source = payload.get('source', 'Unknown')
            text = payload.get('text', '')[:200]  # First 200 chars
            
            response_parts.append(
                f"**{i}. {source}** (relevance: {score:.2f})\n"
                f"> {text}...\n"
            )
        
        response_parts.append("\n*(LLM generation coming in next phase)*")
        response = "\n".join(response_parts)
    else:
        response = (
            f"No relevant documents found in {current_site} for your query.\n\n"
            "Try rephrasing your question or switch to a different site."
        )
    
    # Update thinking message with results
    thinking_msg.content = response
    await thinking_msg.update()
```

### Test Queries and Expected Results
```
Query: "emergency shutdown"
Expected: 
- From safety_manual.txt
- Score > 0.7
- Shows "emergency power switch located on north wall"

Query: "company policies"
Site: Global
Expected:
- From company_policies.txt  
- Shows operational standards

Query: "bitcoin price"
Expected:
- No relevant documents found
- Suggestion to rephrase
```

## Success Criteria
- ✓ Questions trigger document search
- ✓ Only current site's documents searched
- ✓ Top 3 results displayed with scores
- ✓ Source filenames shown
- ✓ Text previews of chunks displayed
- ✓ Site switching changes search scope
- ✓ No results handled gracefully
- ✓ Response time <2 seconds
- ✓ Relevance scores make sense
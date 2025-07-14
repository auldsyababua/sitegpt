# Task Definition
Integrate the LLM model to generate contextual answers using retrieved documents, implementing proper prompt engineering and streaming responses to provide a complete RAG experience.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: LLM integration for RAG system
- **Tech Stack**: Python, Chainlit, Ollama API, streaming responses
- **Key Dependencies**: requests, asyncio for streaming

## Relevant File Locations
### Primary Files to Modify
- `src/app.py`: Add LLM generation after retrieval
- Lines 129-146: generate_response function
- Lines 212-234: Prompt construction and generation

### Reference Files (Read-Only)
- `.env`: OLLAMA_HOST, MODEL_NAME settings
- `scripts/test_ollama.py`: Shows API usage patterns

## Current Implementation Details
### Existing Code Structure
```python
# From src/app.py - Current LLM generation
async def generate_response(prompt: str) -> str:
    """Generate response from LLM"""
    try:
        url = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/generate"
        payload = {"model": MODEL_NAME, "prompt": prompt, "stream": False}
        
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        return result.get("response", "Sorry, I could not generate a response.")
        
    except Exception as e:
        print(f"Error generating response: {e}")
        return f"Error: Could not connect to the model."
```

### Current Prompt Construction
```python
# From src/app.py - Prompt building
system_prompt = (
    f"You are SiteGPT, an AI assistant for {current_site} bitcoin mining site. "
)
system_prompt += "Use the provided information to answer questions accurately. "
system_prompt += "If the information is not available, say so clearly."

context = (
    "\n\n".join(context_parts)
    if context_parts
    else "No specific context available."
)

full_prompt = f"{system_prompt}\n\nContext:\n{context}\n\nQuestion: {user_question}\n\nAnswer:"
```

## Data Flow
1. Retrieved documents formatted as context
2. System prompt defines assistant behavior
3. Context and question combined into prompt
4. Prompt sent to Ollama API
5. Response streamed back token by token
6. Tokens displayed in UI as they arrive

## Specific Requirements

### Functional Requirements
- Use retrieved documents to answer questions
- Stream responses for better UX
- Include source citations when possible
- Handle questions without context gracefully
- Maintain site-specific personality
- Limit responses to information provided
- Complete generation in <10 seconds

### Technical Constraints
- Performance: First token <2 seconds
- Streaming: Update UI progressively
- Context Length: Keep prompt <2048 tokens
- Model: Use llama2 on Workhorse

## Integration Points

### Ollama API
- Base URL: http://192.168.1.199:11434
- Generate Endpoint: /api/generate
- Stream Format: JSON lines with 'response' field
- Model: llama2 (7B parameters)

### Prompt Template
```
You are SiteGPT, an AI assistant for [SITE] bitcoin mining site.

Relevant information:
[DOCUMENT_CHUNKS]

[TELEMETRY_DATA]

Based on the above information, answer the following question.
If the answer is not in the provided information, say you don't know.

Question: [USER_QUESTION]

Answer:
```

## Implementation Guidelines

### Code Patterns to Follow
1. Streaming: Use iter_lines() for response streaming
2. Async Updates: Update message content progressively
3. Error Recovery: Fallback to non-streaming on error

### Avoid These Patterns
1. Blocking Waits: Don't wait for full response
2. Large Contexts: Limit to top 3 documents

## Testing Requirements
- Factual Test: "Where is emergency switch?"
- No Context Test: "What's the weather in Paris?"
- Streaming Test: Watch tokens appear
- Error Test: Stop Ollama mid-generation

## Step-by-Step Implementation Plan

1. **Add Streaming Support**
   - File: src/app.py
   - Action: Modify generate_response for streaming
   - Validation: Returns async generator

2. **Update Message Handler**
   - File: src/app.py
   - Action: Stream tokens to UI
   - Validation: Text appears progressively

3. **Enhance Prompt Template**
   - File: src/app.py
   - Action: Structure prompt with clear sections
   - Validation: Model follows instructions

4. **Test with Context**
   - File: Browser chat
   - Action: Ask "How do I shut down power?"
   - Validation: Uses safety_manual.txt content

5. **Test without Context**
   - File: Browser chat  
   - Action: Ask "What's 2+2?"
   - Validation: Says it doesn't have that info

6. **Add Source Attribution**
   - File: src/app.py
   - Action: Include sources in prompt
   - Validation: Model cites documents

### Enhanced Generation Code
```python
import aiohttp
import json

async def generate_response_stream(prompt: str):
    """Generate streaming response from LLM"""
    url = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/generate"
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(
                url,
                json={"model": MODEL_NAME, "prompt": prompt, "stream": True},
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                response.raise_for_status()
                
                async for line in response.content:
                    if line:
                        try:
                            data = json.loads(line)
                            if 'response' in data:
                                yield data['response']
                            if data.get('done', False):
                                break
                        except json.JSONDecodeError:
                            continue
                            
        except Exception as e:
            yield f"\n\nError: {str(e)}"

# In on_message handler:
async def on_message(message: cl.Message):
    # ... retrieval code ...
    
    if docs:
        # Build context from retrieved documents
        context_parts = ["Relevant information from documents:\n"]
        sources = []
        
        for i, doc in enumerate(docs, 1):
            payload = doc.payload
            source = payload.get('source', 'Unknown')
            full_text = payload.get('full_text', '')
            
            context_parts.append(f"Document {i} (from {source}):\n{full_text}\n")
            sources.append(source)
        
        # Build prompt
        context = "\n".join(context_parts)
        prompt = f"""You are SiteGPT, an AI assistant for {current_site} bitcoin mining site.

{context}

Based ONLY on the above documents, answer the following question.
If the answer is not in the documents, say "I don't have that information in the {current_site} documentation."
When answering, mention which document the information comes from.

Question: {user_question}

Answer:"""
        
        # Stream response
        response_msg = cl.Message(content="")
        await response_msg.send()
        
        full_response = ""
        async for token in generate_response_stream(prompt):
            full_response += token
            await response_msg.stream_token(token)
        
        # Add sources footer
        sources_text = f"\n\n*Sources: {', '.join(set(sources))}*"
        await response_msg.stream_token(sources_text)
        
    else:
        # No documents found
        no_docs_response = (
            f"I don't have any relevant information about that in the {current_site} "
            f"documentation. Please try rephrasing your question or check if this "
            f"information might be in a different site's documents."
        )
        await cl.Message(content=no_docs_response).send()
```

### Test Scenarios
```
Scenario 1: Question with clear answer
Q: "Where is the emergency power switch?"
Expected: "According to the Safety Manual, the emergency power switch is located on the north wall of the main facility."

Scenario 2: Question requiring inference
Q: "How do I safely restart after emergency shutdown?"
Expected: Uses multiple sections from safety_manual.txt

Scenario 3: No relevant information
Q: "What's the Bitcoin price?"
Expected: "I don't have that information in the SiteA documentation."

Scenario 4: Cross-site query
Q: (After switching to Global) "Where is the emergency switch?"
Expected: No information found (site-specific data)
```

## Success Criteria
- ✓ LLM generates answers using retrieved context
- ✓ Responses stream token by token
- ✓ Sources cited in answers
- ✓ Site-specific responses maintained
- ✓ No hallucination beyond provided docs
- ✓ First token appears <2 seconds
- ✓ Complete responses in <10 seconds
- ✓ Graceful handling of no context
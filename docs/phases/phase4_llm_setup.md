# Task Definition
Set up the local LLM model serving backend on the AI Workhorse using Ollama, download an appropriate model for SiteGPT, and verify the model can be accessed from the Mac Mini for text generation.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: LLM model server deployment
- **Tech Stack**: Ollama, Llama 2 (or similar open model), Python requests
- **Key Dependencies**: Ollama on Workhorse, requests library on Mac

## Relevant File Locations
### Primary Files to Modify
- `src/app.py`: Contains LLM API integration (lines 129-146)
- `scripts/test_ollama.py`: (to be created) Model testing script

### Reference Files (Read-Only)
- `.env`: Contains OLLAMA_HOST and OLLAMA_PORT settings
- `docs/ENVIRONMENT_SETUP.md`: Workhorse connection details

## Current Implementation Details
### Existing Code Structure
```python
# From src/app.py - LLM integration
async def generate_response(prompt: str) -> str:
    """Generate response from LLM"""
    try:
        # Prepare request
        url = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/generate"
        payload = {"model": MODEL_NAME, "prompt": prompt, "stream": False}
        
        # Make request
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        
        # Extract response
        result = response.json()
        return result.get("response", "Sorry, I could not generate a response.")
        
    except Exception as e:
        print(f"Error generating response: {e}")
        return f"Error: Could not connect to the model. Please check if Ollama is running on {OLLAMA_HOST}:{OLLAMA_PORT}"
```

### Environment Configuration
```bash
# From .env
OLLAMA_HOST=192.168.1.199  # Workhorse IP
OLLAMA_PORT=11434
MODEL_NAME=llama2
```

## Data Flow
1. Ollama service runs on Workhorse port 11434
2. Model loaded into GPU memory (RTX 5090)
3. Mac Mini sends HTTP POST to Ollama API
4. Ollama processes prompt and returns response
5. Response streamed or returned as JSON

## Specific Requirements

### Functional Requirements
- Install Ollama on Workhorse (Linux/Pop!_OS)
- Download Llama 2 7B model (or similar)
- Model accessible via HTTP API on port 11434
- Support both streaming and non-streaming responses
- Handle prompts up to 4096 tokens
- Response time <5 seconds for typical queries

### Technical Constraints
- Performance: Utilize RTX 5090 (32GB VRAM)
- Memory: Keep model loaded for fast inference
- Network: Use 192.168.1.199 or 10.0.0.2 (10GbE)
- Compatibility: Ollama API format for requests

## Integration Points

### Workhorse Hardware
- GPU: NVIDIA RTX 5090 (32GB VRAM)
- RAM: 128GB DDR5
- CPU: AMD Ryzen 9950X
- Suitable for 70B models with quantization

### Network Endpoints
- Ollama API: http://192.168.1.199:11434
- Model List: http://192.168.1.199:11434/api/tags
- Generate: http://192.168.1.199:11434/api/generate

## Implementation Guidelines

### Code Patterns to Follow
1. API Format: Use Ollama's JSON API structure
2. Error Handling: Catch connection and timeout errors
3. Model Selection: Start with smaller model, scale up

### Avoid These Patterns
1. Hardcoded URLs: Use environment variables
2. Blocking Calls: Consider async for production

## Testing Requirements
- Installation Test: Ollama version check
- Model Test: Simple prompt completion
- API Test: HTTP request from Mac
- Performance Test: Measure response time

## Step-by-Step Implementation Plan

1. **Install Ollama on Workhorse**
   - File: SSH session to Workhorse
   - Action: `curl -fsSL https://ollama.com/install.sh | sh`
   - Validation: `ollama --version` shows version

2. **Start Ollama Service**
   - File: Workhorse terminal
   - Action: `ollama serve` (or check if auto-started)
   - Validation: Service listening on port 11434

3. **Download Model**
   - File: Workhorse terminal
   - Action: `ollama pull llama2`
   - Validation: Model downloaded (~4GB for 7B)

4. **Test Model Locally**
   - File: Workhorse terminal
   - Action: `ollama run llama2 "Hello, how are you?"`
   - Validation: Model responds coherently

5. **Check API Endpoints**
   - File: Terminal
   - Action: `curl http://192.168.1.199:11434/api/tags`
   - Validation: JSON list includes llama2

6. **Create Test Script**
   - File: scripts/test_ollama.py
   - Action: Create Python test script
   - Validation: Script tests generation endpoint

7. **Test From Mac Mini**
   - File: scripts/test_ollama.py
   - Action: `python scripts/test_ollama.py`
   - Validation: Successful generation from Mac

### Test Script Content
```python
#!/usr/bin/env python3
"""Test Ollama connection and model generation"""

import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_HOST = os.getenv('OLLAMA_HOST', '192.168.1.199')
OLLAMA_PORT = int(os.getenv('OLLAMA_PORT', 11434))
MODEL_NAME = os.getenv('MODEL_NAME', 'llama2')

def test_ollama():
    base_url = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}"
    print(f"Testing Ollama at {base_url}...")
    
    # Test 1: Check if Ollama is running
    try:
        response = requests.get(f"{base_url}/api/tags")
        response.raise_for_status()
        models = response.json()
        print(f"✓ Ollama is running! Found {len(models.get('models', []))} models")
        
        # List available models
        for model in models.get('models', []):
            print(f"  - {model['name']} ({model['size'] / 1e9:.1f}GB)")
    except Exception as e:
        print(f"✗ Failed to connect to Ollama: {e}")
        return
    
    # Test 2: Check if our model exists
    model_names = [m['name'] for m in models.get('models', [])]
    if MODEL_NAME not in model_names and f"{MODEL_NAME}:latest" not in model_names:
        print(f"✗ Model '{MODEL_NAME}' not found. Please run: ollama pull {MODEL_NAME}")
        return
    else:
        print(f"✓ Model '{MODEL_NAME}' is available")
    
    # Test 3: Generate text
    print("\nTesting text generation...")
    prompt = "What is Bitcoin mining in one sentence?"
    
    start_time = time.time()
    try:
        response = requests.post(
            f"{base_url}/api/generate",
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        generation_time = time.time() - start_time
        
        print(f"✓ Generation successful in {generation_time:.2f}s")
        print(f"\nPrompt: {prompt}")
        print(f"Response: {result.get('response', 'No response')}")
        
        # Show token statistics if available
        if 'eval_count' in result:
            tokens_per_sec = result['eval_count'] / result.get('eval_duration', 1) * 1e9
            print(f"\nStats: {result['eval_count']} tokens at {tokens_per_sec:.1f} tokens/sec")
            
    except Exception as e:
        print(f"✗ Generation failed: {e}")
        return
    
    # Test 4: Streaming (optional)
    print("\n\nTesting streaming generation...")
    try:
        response = requests.post(
            f"{base_url}/api/generate",
            json={
                "model": MODEL_NAME,
                "prompt": "List three benefits of renewable energy:",
                "stream": True
            },
            stream=True,
            timeout=30
        )
        
        print("✓ Streaming response:")
        full_response = ""
        for line in response.iter_lines():
            if line:
                data = json.loads(line)
                if 'response' in data:
                    print(data['response'], end='', flush=True)
                    full_response += data['response']
        print("\n")
        
    except Exception as e:
        print(f"✗ Streaming failed: {e}")
    
    print("\n✅ All Ollama tests completed!")

if __name__ == "__main__":
    test_ollama()
```

## Success Criteria
- ✓ Ollama installed and running on Workhorse
- ✓ Llama 2 (or chosen model) downloaded
- ✓ API accessible at http://192.168.1.199:11434
- ✓ Model list endpoint returns JSON
- ✓ Generation completes in <5 seconds
- ✓ Both streaming and non-streaming work
- ✓ Mac can successfully call the API
- ✓ GPU utilization visible during inference
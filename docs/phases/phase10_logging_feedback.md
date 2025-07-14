# Task Definition
Implement comprehensive logging for all user interactions and system events, creating a structured log format that enables post-analysis of usage patterns, performance metrics, and potential improvements to the RAG system.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: Usage analytics and feedback system
- **Tech Stack**: Python, JSON logging, datetime, file I/O
- **Key Dependencies**: python-json-logger (optional)

## Relevant File Locations
### Primary Files to Modify
- `src/app.py`: Add comprehensive logging throughout
- Lines 56-74: Current log_interaction function
- Lines 163, 183-184, 234: Existing log calls

### Reference Files (Read-Only)
- `.env`: LOG_FILE and USAGE_LOG_FILE paths
- `logs/`: Directory for log files

## Current Implementation Details
### Existing Code Structure
```python
# From src/app.py - Current logging
def log_interaction(site: str, question: str, answer: str, event_type: str = "qa"):
    """Log user interactions to file"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "site": site,
        "event_type": event_type,
        "question": question if event_type == "qa" else None,
        "answer": answer if event_type == "qa" else None,
        "details": answer if event_type != "qa" else None,
    }
    
    log_file = os.getenv("USAGE_LOG_FILE", "logs/sitegpt_usage.log")
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    try:
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
    except Exception as e:
        print(f"Error logging interaction: {e}")
```

### Current Log Events
```python
# Session start
log_interaction(current_site, "", "Session started", "session_start")

# Site switch
log_interaction(current_site, "", f"Switched from {old_site}", "site_switch")

# Q&A interaction
log_interaction(current_site, user_question, response)
```

## Data Flow
1. User interaction occurs
2. Event details captured
3. Formatted as JSON entry
4. Appended to log file
5. Logs analyzed offline

## Specific Requirements

### Functional Requirements
- Log all user interactions (questions, commands)
- Track performance metrics (response time, tokens)
- Record retrieval results (docs found, scores)
- Monitor errors and failures
- Support structured queries of logs
- Rotate logs to prevent huge files
- Include session and request IDs
- Track model/embedding performance

### Technical Constraints
- Performance: Logging <10ms overhead
- Format: JSON lines for easy parsing
- Storage: Rotate at 100MB or daily
- Privacy: No PII in logs (if applicable)

## Integration Points

### Log Types
1. **Usage Logs** (sitegpt_usage.log)
   - User interactions
   - Questions and answers
   - Site switches
   
2. **Performance Logs** (sitegpt_performance.log)
   - Response times
   - Token counts
   - Model latency
   
3. **System Logs** (sitegpt_system.log)
   - Errors and warnings
   - Service health
   - Resource usage

### Log Schema
```json
{
  "timestamp": "2024-01-13T10:30:45.123Z",
  "session_id": "uuid-here",
  "request_id": "uuid-here",
  "event_type": "qa|command|error|performance",
  "site": "SiteA",
  "user_input": "user question",
  "response": "assistant answer",
  "metadata": {
    "retrieval": {
      "docs_found": 3,
      "top_score": 0.87,
      "sources": ["safety_manual.txt"]
    },
    "generation": {
      "model": "llama2",
      "prompt_tokens": 450,
      "completion_tokens": 127,
      "total_time_ms": 2341,
      "first_token_ms": 187
    },
    "telemetry_used": true
  },
  "error": null
}
```

## Implementation Guidelines

### Code Patterns to Follow
1. Structured Logging: Use consistent schema
2. Request IDs: Track through full flow
3. Async Logging: Don't block responses

### Avoid These Patterns
1. Logging Secrets: Never log API keys
2. Synchronous I/O: Use buffered writes

## Testing Requirements
- Format Test: Valid JSON on each line
- Rotation Test: New file after size limit
- Query Test: Can extract metrics
- Performance Test: Minimal overhead

## Step-by-Step Implementation Plan

1. **Create Log Manager Class**
   - File: src/logging_utils.py (new)
   - Action: Create LogManager class
   - Validation: Handles multiple log types

2. **Add Request ID Generation**
   - File: src/app.py
   - Action: Generate UUID per request
   - Validation: IDs track through flow

3. **Enhance Q&A Logging**
   - File: src/app.py
   - Action: Add retrieval/generation metadata
   - Validation: Rich context logged

4. **Add Performance Timing**
   - File: src/app.py
   - Action: Time each operation
   - Validation: Accurate measurements

5. **Implement Log Rotation**
   - File: src/logging_utils.py
   - Action: Rotate by size/date
   - Validation: Old logs archived

6. **Create Analysis Script**
   - File: scripts/analyze_logs.py
   - Action: Extract usage statistics
   - Validation: Meaningful insights

### Enhanced Logging Implementation
```python
# src/logging_utils.py
import json
import os
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import threading
from queue import Queue

class LogManager:
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Log file paths
        self.usage_log = self.log_dir / "sitegpt_usage.log"
        self.perf_log = self.log_dir / "sitegpt_performance.log"
        self.system_log = self.log_dir / "sitegpt_system.log"
        
        # Async logging queue
        self.log_queue = Queue()
        self.worker = threading.Thread(target=self._log_worker, daemon=True)
        self.worker.start()
        
    def _log_worker(self):
        """Background worker for async logging"""
        while True:
            try:
                log_type, entry = self.log_queue.get()
                log_file = {
                    "usage": self.usage_log,
                    "performance": self.perf_log,
                    "system": self.system_log
                }.get(log_type, self.usage_log)
                
                # Check rotation
                self._rotate_if_needed(log_file)
                
                # Write entry
                with open(log_file, "a") as f:
                    f.write(json.dumps(entry, default=str) + "\n")
                    
            except Exception as e:
                print(f"Logging error: {e}")
    
    def _rotate_if_needed(self, log_file: Path, max_size: int = 100_000_000):
        """Rotate log if too large (100MB default)"""
        if log_file.exists() and log_file.stat().st_size > max_size:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            archive_name = f"{log_file.stem}_{timestamp}{log_file.suffix}"
            log_file.rename(log_file.parent / archive_name)
    
    def log_qa(self, session_id: str, site: str, question: str, 
               response: str, metadata: Dict[str, Any]):
        """Log Q&A interaction with full context"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "request_id": str(uuid.uuid4()),
            "event_type": "qa",
            "site": site,
            "user_input": question,
            "response": response[:500],  # Truncate long responses
            "metadata": metadata
        }
        self.log_queue.put(("usage", entry))
        return entry["request_id"]
    
    def log_performance(self, request_id: str, operation: str, 
                       duration_ms: float, details: Dict[str, Any]):
        """Log performance metrics"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id,
            "operation": operation,
            "duration_ms": duration_ms,
            "details": details
        }
        self.log_queue.put(("performance", entry))
    
    def log_event(self, session_id: str, event_type: str, 
                  site: str, details: str):
        """Log general events (site switch, errors, etc)"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "event_type": event_type,
            "site": site,
            "details": details
        }
        self.log_queue.put(("usage", entry))

# Initialize global logger
logger = LogManager()

# src/app.py - Enhanced logging integration
class Timer:
    """Context manager for timing operations"""
    def __init__(self, name: str):
        self.name = name
        self.start = None
        
    def __enter__(self):
        self.start = time.time()
        return self
        
    def __exit__(self, *args):
        self.duration_ms = (time.time() - self.start) * 1000

# In on_message handler
async def on_message(message: cl.Message):
    session_id = cl.user_session.get("conversation_id")
    current_site = cl.user_session.get("current_site", DEFAULT_SITE)
    user_question = message.content.strip()
    
    # Track full request
    request_metadata = {
        "retrieval": {},
        "generation": {},
        "telemetry_used": False
    }
    
    # Time document retrieval
    with Timer("retrieval") as timer:
        docs = retrieve_documents(user_question, current_site)
    
    request_metadata["retrieval"] = {
        "docs_found": len(docs),
        "top_score": docs[0].score if docs else 0,
        "sources": list(set(d.payload.get('source') for d in docs)),
        "duration_ms": timer.duration_ms
    }
    
    # Check telemetry
    if should_use_telemetry(user_question):
        request_metadata["telemetry_used"] = True
    
    # Time generation
    with Timer("generation") as gen_timer:
        # ... generate response ...
        pass
    
    request_metadata["generation"] = {
        "model": MODEL_NAME,
        "duration_ms": gen_timer.duration_ms,
        # Add token counts if available
    }
    
    # Log complete interaction
    request_id = logger.log_qa(
        session_id=session_id,
        site=current_site,
        question=user_question,
        response=final_response,
        metadata=request_metadata
    )
    
    # Log performance details
    logger.log_performance(
        request_id=request_id,
        operation="total_request",
        duration_ms=timer.duration_ms + gen_timer.duration_ms,
        details={"site": current_site}
    )
```

### Log Analysis Script
```python
# scripts/analyze_logs.py
import json
from collections import defaultdict
from datetime import datetime
import statistics

def analyze_usage_logs(log_file: str):
    """Extract insights from usage logs"""
    stats = {
        "total_questions": 0,
        "questions_by_site": defaultdict(int),
        "avg_docs_retrieved": [],
        "avg_response_time": [],
        "telemetry_usage": 0,
        "no_docs_found": 0,
        "top_sources": defaultdict(int),
        "hourly_usage": defaultdict(int)
    }
    
    with open(log_file, 'r') as f:
        for line in f:
            try:
                entry = json.loads(line)
                
                if entry.get('event_type') == 'qa':
                    stats['total_questions'] += 1
                    stats['questions_by_site'][entry['site']] += 1
                    
                    metadata = entry.get('metadata', {})
                    retrieval = metadata.get('retrieval', {})
                    
                    if retrieval.get('docs_found', 0) == 0:
                        stats['no_docs_found'] += 1
                    
                    stats['avg_docs_retrieved'].append(
                        retrieval.get('docs_found', 0)
                    )
                    
                    for source in retrieval.get('sources', []):
                        stats['top_sources'][source] += 1
                    
                    if metadata.get('telemetry_used'):
                        stats['telemetry_usage'] += 1
                    
                    # Hour analysis
                    hour = datetime.fromisoformat(
                        entry['timestamp']
                    ).hour
                    stats['hourly_usage'][hour] += 1
                    
            except Exception as e:
                print(f"Error parsing line: {e}")
    
    # Calculate averages
    if stats['avg_docs_retrieved']:
        stats['avg_docs_retrieved'] = statistics.mean(
            stats['avg_docs_retrieved']
        )
    
    return stats

# Generate report
if __name__ == "__main__":
    stats = analyze_usage_logs("logs/sitegpt_usage.log")
    
    print("SiteGPT Usage Analytics")
    print("=" * 50)
    print(f"Total Questions: {stats['total_questions']}")
    print(f"\nQuestions by Site:")
    for site, count in stats['questions_by_site'].items():
        print(f"  {site}: {count}")
    print(f"\nAverage Docs Retrieved: {stats['avg_docs_retrieved']:.2f}")
    print(f"Questions with No Docs: {stats['no_docs_found']}")
    print(f"Telemetry Used: {stats['telemetry_usage']}")
    print(f"\nTop Document Sources:")
    for source, count in sorted(
        stats['top_sources'].items(), 
        key=lambda x: x[1], 
        reverse=True
    )[:5]:
        print(f"  {source}: {count}")
```

## Success Criteria
- ✓ All interactions logged with context
- ✓ Performance metrics captured
- ✓ Logs in valid JSON format
- ✓ Automatic log rotation at 100MB
- ✓ Request IDs track through flow
- ✓ Async logging (no blocking)
- ✓ Analysis script extracts insights
- ✓ Error handling for log failures
- ✓ Privacy-conscious (no secrets logged)
# Task Definition
Set up the development environment for SiteGPT by installing required software, configuring Python dependencies, and verifying network connectivity between Mac Mini and AI Workhorse.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: Web-based RAG chat application for bitcoin mining operations
- **Tech Stack**: Python 3.x, Chainlit 1.0.506, LangChain 0.2.14, Qdrant vector DB, Ollama LLM
- **Key Dependencies**: chainlit, langchain, qdrant-client, sentence-transformers, requests

## Relevant File Locations
### Primary Files to Modify
- `requirements.txt`: Contains all Python dependencies to install
- `.env`: Environment configuration file (create from .env.example)
- `scripts/test_setup.py`: Verification script to run after setup

### Reference Files (Read-Only)
- `.env.example`: Template for environment variables
- `docs/ENVIRONMENT_SETUP.md`: Network configuration details
- `Makefile`: Contains setup commands

## Current Implementation Details
### Existing Code Structure
```python
# From scripts/test_setup.py - Tests to verify setup
def test_imports():
    """Test that all required packages can be imported"""
    try:
        import chainlit
        print("✓ Chainlit imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import chainlit: {e}")
```

### Environment Variables Required
```bash
# From .env.example
WORKHORSE_IP=192.168.1.199  # AI Workhorse via router
# Alternative: WORKHORSE_IP=10.0.0.2  # Direct 10GbE link
QDRANT_HOST=${WORKHORSE_IP}
QDRANT_PORT=6333
OLLAMA_HOST=${WORKHORSE_IP}
OLLAMA_PORT=11434
```

## Data Flow
1. Python virtual environment created on Mac Mini
2. Dependencies installed from requirements.txt
3. Environment variables configured in .env
4. Network connectivity verified to Workhorse
5. Docker availability confirmed on both machines

## Specific Requirements

### Functional Requirements
- Python 3.8 or higher must be installed on Mac Mini
- Virtual environment named `sitegpt_env` in project root
- All packages from requirements.txt installed without conflicts
- Network connectivity between Mac (192.168.1.209) and Workhorse (192.168.1.199)
- Docker installed and running on Workhorse for Qdrant

### Technical Constraints
- Performance: Use 10GbE direct link (10.0.0.2) for optimal speed
- Security: Keep .env file out of git (already in .gitignore)
- Compatibility: Python 3.8+ required for Chainlit
- Code Style: Follow existing project structure

## Integration Points

### Network Configuration
- Mac Mini M4:
  - WiFi IP: 192.168.1.209
  - Direct Link: 10.0.0.1
- AI Workhorse:
  - Ethernet IP: 192.168.1.199 (static)
  - Direct Link: 10.0.0.2
  - Tailscale: 100.115.174.127

### Services to Connect
- Qdrant: http://192.168.1.199:6333
- Ollama: http://192.168.1.199:11434

## Implementation Guidelines

### Code Patterns to Follow
1. Virtual Environment: Use standard venv module
2. Dependency Management: Use pip with requirements.txt
3. Configuration: Use python-dotenv for .env loading

### Avoid These Patterns
1. Global Python Packages: Always use virtual environment
2. Hardcoded IPs: Use environment variables

## Testing Requirements
- Test Script: scripts/test_setup.py
- Validation: All imports successful, env vars loaded
- Network Test: Ping and curl to Workhorse services

## Step-by-Step Implementation Plan

1. **Verify Python Installation**
   - File: Terminal
   - Action: Run `python3 --version`
   - Validation: Version 3.8 or higher displayed

2. **Create Virtual Environment**
   - File: Project root
   - Action: `python3 -m venv sitegpt_env`
   - Validation: sitegpt_env directory created

3. **Activate Virtual Environment**
   - File: Terminal
   - Action: `source sitegpt_env/bin/activate`
   - Validation: (sitegpt_env) shown in prompt

4. **Install Dependencies**
   - File: requirements.txt
   - Action: `pip install -r requirements.txt`
   - Validation: All packages installed without errors

5. **Create Environment File**
   - File: .env
   - Action: `cp .env.example .env` and update WORKHORSE_IP
   - Validation: .env contains correct IP addresses

6. **Test Network Connectivity**
   - File: Terminal
   - Action: `ping -c 4 192.168.1.199`
   - Validation: Replies received from Workhorse

7. **Verify Docker on Workhorse**
   - File: SSH session
   - Action: `ssh 192.168.1.199 'docker --version'`
   - Validation: Docker version displayed

8. **Run Setup Verification**
   - File: scripts/test_setup.py
   - Action: `python scripts/test_setup.py`
   - Validation: All tests pass

## Success Criteria
- ✓ Python 3.8+ verified on Mac Mini
- ✓ Virtual environment created and activated
- ✓ All requirements.txt packages installed
- ✓ .env file configured with correct IPs
- ✓ Network connectivity to Workhorse confirmed
- ✓ Docker available on Workhorse
- ✓ test_setup.py shows all green checkmarks
- ✓ No import errors when running `python -c "import chainlit"`
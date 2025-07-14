# Task Definition
Create a basic Chainlit web application that provides a chat interface for SiteGPT, initially with simple message handling to verify the UI framework is working correctly before adding RAG capabilities.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: Web-based chat interface using Chainlit
- **Tech Stack**: Python, Chainlit 1.0.506, asyncio
- **Key Dependencies**: chainlit, python-dotenv

## Relevant File Locations
### Primary Files to Modify
- `src/app.py`: Main Chainlit application file
- `.chainlit/config.toml`: Chainlit configuration

### Reference Files (Read-Only)
- `.env`: Contains CHAINLIT_HOST and CHAINLIT_PORT
- `Makefile`: Contains run command (line for `make run`)

## Current Implementation Details
### Existing Code Structure
```python
# From src/app.py - Current Chainlit handlers
@cl.on_chat_start
async def on_chat_start():
    """Initialize chat session"""
    global current_site
    
    # Send welcome message with site selector
    await cl.Message(
        content=f"Welcome to SiteGPT! I'm currently configured for **{current_site}**.\n\n"
                f"Available sites: {', '.join(AVAILABLE_SITES)}\n\n"
                f"You can switch sites by typing: `/site <sitename>`\n\n"
                f"How can I help you today?"
    ).send()

@cl.on_message
async def on_message(message: cl.Message):
    """Handle incoming messages"""
    user_question = message.content.strip()
    
    # For now, echo the message (before RAG integration)
    await cl.Message(
        content=f"You said: {user_question}\n\n(RAG integration coming in next phase)"
    ).send()
```

### Chainlit Configuration
```toml
# From .chainlit/config.toml
[project]
enable_telemetry = false

[UI]
name = "SiteGPT"
description = "Site-specific AI assistant for bitcoin mining operations"
```

## Data Flow
1. User opens browser to http://localhost:8000
2. Chainlit serves the web interface
3. WebSocket connection established
4. on_chat_start sends welcome message
5. User types message
6. on_message handler receives and processes
7. Response sent back via WebSocket

## Specific Requirements

### Functional Requirements
- Web interface accessible at http://localhost:8000
- Welcome message showing current site (SiteA)
- Echo user messages for testing
- Site switching command (/site) recognition
- Clean, professional UI appearance
- Support for markdown in messages

### Technical Constraints
- Performance: Interface should load in <2 seconds
- Security: Bind to 0.0.0.0 for network access
- Compatibility: Works with Chainlit 1.0.506
- Code Style: Use async/await pattern

## Integration Points

### Network Configuration
- Host: 0.0.0.0 (accessible from network)
- Port: 8000 (configurable in .env)
- Access URL: http://192.168.1.209:8000 (Mac Mini IP)

### Session Management
- Current site stored in global variable
- Future: Use cl.user_session for state

## Implementation Guidelines

### Code Patterns to Follow
1. Async Handlers: All Chainlit handlers must be async
2. Message Objects: Use cl.Message() for all outputs
3. Markdown Support: Use ** for bold, \n for newlines

### Avoid These Patterns
1. Blocking Operations: No synchronous I/O in handlers
2. Print Statements: Use cl.Message instead

## Testing Requirements
- UI Load Test: Page loads without errors
- Message Test: Echo functionality works
- Command Test: /site command recognized
- Network Test: Accessible from another device

## Step-by-Step Implementation Plan

1. **Activate Virtual Environment**
   - File: Terminal
   - Action: `source sitegpt_env/bin/activate`
   - Validation: (sitegpt_env) shown in prompt

2. **Simplify Initial App**
   - File: src/app.py
   - Action: Temporarily simplify to echo-only
   - Validation: No import errors

3. **Start Chainlit Server**
   - File: Terminal
   - Action: `chainlit run src/app.py -w`
   - Validation: "Chainlit server is running" message

4. **Open Browser Interface**
   - File: Web browser
   - Action: Navigate to http://localhost:8000
   - Validation: SiteGPT interface loads

5. **Test Welcome Message**
   - File: Browser
   - Action: Check welcome message appears
   - Validation: Shows "Welcome to SiteGPT!" with site info

6. **Test Message Echo**
   - File: Browser chat
   - Action: Type "Hello, SiteGPT!"
   - Validation: Receives echo response

7. **Test Site Command**
   - File: Browser chat
   - Action: Type "/site Global"
   - Validation: Command recognized (even if not fully implemented)

8. **Test Network Access**
   - File: Another device
   - Action: Browse to http://192.168.1.209:8000
   - Validation: Interface accessible

### Simplified Test Version
```python
#!/usr/bin/env python3
"""SiteGPT - Simplified Chainlit Test"""

import chainlit as cl

# Global state
current_site = "SiteA"
AVAILABLE_SITES = ["SiteA", "Global"]

@cl.on_chat_start
async def on_chat_start():
    """Initialize chat session"""
    await cl.Message(
        content=f"Welcome to SiteGPT! I'm currently configured for **{current_site}**.\n\n"
                f"Available sites: {', '.join(AVAILABLE_SITES)}\n\n"
                f"You can switch sites by typing: `/site <sitename>`\n\n"
                f"How can I help you today?"
    ).send()

@cl.on_message
async def on_message(message: cl.Message):
    """Handle incoming messages"""
    global current_site
    user_input = message.content.strip()
    
    # Handle site switching
    if user_input.startswith('/site '):
        new_site = user_input.replace('/site ', '').strip()
        if new_site in AVAILABLE_SITES:
            old_site = current_site
            current_site = new_site
            await cl.Message(
                content=f"Switched from {old_site} to **{current_site}**!"
            ).send()
        else:
            await cl.Message(
                content=f"Unknown site: {new_site}. Available: {', '.join(AVAILABLE_SITES)}"
            ).send()
        return
    
    # Echo for testing
    await cl.Message(
        content=f"Echo from {current_site}: {user_input}\n\n*(RAG features coming next)*"
    ).send()
```

## Success Criteria
- ✓ Chainlit server starts without errors
- ✓ Web interface loads at http://localhost:8000
- ✓ Welcome message displays with site info
- ✓ User can type and send messages
- ✓ Messages are echoed back
- ✓ /site command changes current site
- ✓ UI is responsive and professional
- ✓ Accessible from other devices on network
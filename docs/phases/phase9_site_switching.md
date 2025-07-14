# Task Definition
Implement a robust site context switching mechanism in the Chainlit interface that allows users to change between different site assistants, ensuring proper isolation of documents and telemetry data between sites.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: Multi-site context management for chat interface
- **Tech Stack**: Python, Chainlit, global state management
- **Key Dependencies**: chainlit user session management

## Relevant File Locations
### Primary Files to Modify
- `src/app.py`: Site switching logic and state management
- Lines 53: current_site global variable
- Lines 174-189: Current /site command handler
- Lines 30: AVAILABLE_SITES configuration

### Reference Files (Read-Only)
- `.env`: DEFAULT_SITE and AVAILABLE_SITES settings
- `scripts/ingest_documents.py`: How sites are differentiated

## Current Implementation Details
### Existing Code Structure
```python
# From src/app.py - Current site management
# Global state
current_site = DEFAULT_SITE
AVAILABLE_SITES = os.getenv("AVAILABLE_SITES", "SiteA,Global").split(",")

# In on_message handler
if user_question.startswith("/site "):
    new_site = user_question.replace("/site ", "").strip()
    if new_site in AVAILABLE_SITES:
        old_site = current_site
        current_site = new_site
        await cl.Message(
            content=f"Switched from {old_site} to **{current_site}** context."
        ).send()
        log_interaction(
            current_site, "", f"Switched from {old_site}", "site_switch"
        )
    else:
        await cl.Message(
            content=f"Unknown site: {new_site}. Available sites: {', '.join(AVAILABLE_SITES)}"
        ).send()
    return
```

### Current Issues
```python
# Problem: Using global variable for state
current_site = DEFAULT_SITE  # Shared across all users!

# Should use Chainlit session instead:
# cl.user_session.set("current_site", site_name)
# current_site = cl.user_session.get("current_site")
```

## Data Flow
1. User types /site command
2. Command parsed for site name
3. Site validated against available list
4. Context switched (documents + telemetry)
5. Confirmation message sent
6. Future queries use new site

## Specific Requirements

### Functional Requirements
- Support /site command for switching
- List available sites in welcome message
- Validate site names (case-insensitive)
- Clear conversation context on switch
- Show current site in responses
- Persist site choice during session
- Support site-specific personalities

### Technical Constraints
- Performance: Switch completes <1 second
- Isolation: No data leakage between sites
- State: Use Chainlit session, not globals
- UI: Clear indication of active site

## Integration Points

### Site Configuration
- Available Sites: SiteA, Global
- Future Sites: SiteB, SiteC (easy to add)
- Default Site: SiteA

### Data Isolation
- Documents: Filtered by site metadata
- Telemetry: Site-specific data only
- Conversation: Reset on switch

## Implementation Guidelines

### Code Patterns to Follow
1. Session State: Use cl.user_session
2. Validation: Case-insensitive matching
3. Logging: Track all site switches

### Avoid These Patterns
1. Global Variables: Not safe for multi-user
2. State Persistence: Don't save between sessions

## Testing Requirements
- Command Test: /site with valid/invalid names
- Context Test: Queries return site-specific data
- Isolation Test: No cross-site data leakage
- UI Test: Current site clearly shown

## Step-by-Step Implementation Plan

1. **Convert to Session State**
   - File: src/app.py
   - Action: Replace global with cl.user_session
   - Validation: Multi-user safe

2. **Enhance Welcome Message**
   - File: src/app.py (on_chat_start)
   - Action: Show site selector options
   - Validation: Clear instructions displayed

3. **Add Site Indicator**
   - File: src/app.py
   - Action: Prefix responses with site name
   - Validation: Always shows active site

4. **Implement Context Reset**
   - File: src/app.py
   - Action: Clear conversation on switch
   - Validation: Old context not used

5. **Add Site Aliases**
   - File: src/app.py
   - Action: Support shortcuts (A, G)
   - Validation: Shortcuts work

6. **Test Site Isolation**
   - File: Browser chat
   - Action: Query, switch, query again
   - Validation: Correct site data returned

### Enhanced Site Switching Code
```python
# At module level
DEFAULT_SITE = os.getenv("DEFAULT_SITE", "SiteA")
AVAILABLE_SITES = os.getenv("AVAILABLE_SITES", "SiteA,Global").split(",")

# Site aliases for convenience
SITE_ALIASES = {
    "a": "SiteA",
    "sitea": "SiteA",
    "site-a": "SiteA",
    "g": "Global", 
    "global": "Global",
    "all": "Global"
}

@cl.on_chat_start
async def on_chat_start():
    """Initialize chat session with site selection"""
    # Set default site in session
    cl.user_session.set("current_site", DEFAULT_SITE)
    cl.user_session.set("conversation_id", str(uuid.uuid4()))
    
    # Create site selector buttons
    actions = [
        cl.Action(
            name=f"select_site_{site}",
            value=site,
            label=f"🏭 {site}" if site != "Global" else "🌍 Global",
            description=f"Switch to {site} context"
        )
        for site in AVAILABLE_SITES
    ]
    
    # Send welcome with current site
    current_site = cl.user_session.get("current_site")
    await cl.Message(
        content=(
            f"## Welcome to SiteGPT!\n\n"
            f"I'm currently configured for **{current_site}** 🏭\n\n"
            f"### Available Commands:\n"
            f"- `/site <name>` - Switch to a different site\n"
            f"- `/status` - Show current configuration\n"
            f"- `/help` - Show available commands\n\n"
            f"### Quick Site Selection:"
        ),
        actions=actions
    ).send()
    
    # Log session start
    log_interaction(current_site, "", "Session started", "session_start")

@cl.action_callback("select_site_SiteA")
@cl.action_callback("select_site_Global")
async def on_site_select(action):
    """Handle site selection via buttons"""
    await switch_site(action.value)

async def switch_site(new_site: str):
    """Switch to a new site context"""
    old_site = cl.user_session.get("current_site")
    
    # Normalize site name
    new_site_normalized = SITE_ALIASES.get(new_site.lower(), new_site)
    
    # Validate site
    if new_site_normalized not in AVAILABLE_SITES:
        await cl.Message(
            content=(
                f"⚠️ Unknown site: **{new_site}**\n\n"
                f"Available sites: {', '.join(AVAILABLE_SITES)}\n"
                f"Aliases: a=SiteA, g=Global"
            )
        ).send()
        return
    
    # Update session
    cl.user_session.set("current_site", new_site_normalized)
    cl.user_session.set("conversation_context", [])  # Clear context
    
    # Send confirmation with visual indicator
    site_emoji = "🏭" if new_site_normalized != "Global" else "🌍"
    await cl.Message(
        content=(
            f"### Switched Context {site_emoji}\n\n"
            f"From: **{old_site}** ➡️ To: **{new_site_normalized}**\n\n"
            f"I'll now answer questions using {new_site_normalized} documentation "
            f"and telemetry data. Previous conversation context has been cleared."
        ),
        author="system"
    ).send()
    
    # Log switch
    log_interaction(
        new_site_normalized, 
        "", 
        f"Switched from {old_site}", 
        "site_switch"
    )

@cl.on_message
async def on_message(message: cl.Message):
    """Handle incoming messages with session-based site"""
    # Get current site from session
    current_site = cl.user_session.get("current_site", DEFAULT_SITE)
    user_question = message.content.strip()
    
    # Handle commands
    if user_question.startswith('/'):
        command_parts = user_question.split()
        command = command_parts[0].lower()
        
        if command == "/site" and len(command_parts) > 1:
            await switch_site(command_parts[1])
            return
            
        elif command == "/status":
            await cl.Message(
                content=(
                    f"### Current Status 📊\n\n"
                    f"**Active Site:** {current_site}\n"
                    f"**Available Sites:** {', '.join(AVAILABLE_SITES)}\n"
                    f"**Session ID:** {cl.user_session.get('conversation_id')}\n"
                    f"**Model:** {MODEL_NAME}\n"
                    f"**Embeddings:** {EMBEDDING_MODEL}"
                )
            ).send()
            return
            
        elif command == "/help":
            await cl.Message(
                content=(
                    f"### Available Commands 📚\n\n"
                    f"**/site <name>** - Switch to a different site\n"
                    f"  - Options: {', '.join(AVAILABLE_SITES)}\n"
                    f"  - Aliases: a=SiteA, g=Global\n\n"
                    f"**/status** - Show current configuration\n\n"
                    f"**/help** - Show this help message\n\n"
                    f"**Tips:**\n"
                    f"- Ask about equipment, procedures, or policies\n"
                    f"- Include 'current' or 'now' for live telemetry\n"
                    f"- Each site has its own documentation"
                )
            ).send()
            return
    
    # Regular message handling with site context
    # Add site indicator to thinking message
    thinking_msg = cl.Message(
        content=f"🔍 Searching **{current_site}** documents..."
    )
    await thinking_msg.send()
    
    # ... rest of message handling with current_site ...
```

### Visual Site Indicators
```python
# In response formatting
response_header = f"**[{current_site}]** "  # Prefix all responses

# Color coding (if supported by UI)
site_colors = {
    "SiteA": "#1E88E5",  # Blue
    "Global": "#43A047"  # Green  
}
```

## Success Criteria
- ✓ Site switching via /site command
- ✓ Button-based site selection
- ✓ Session-based state (multi-user safe)
- ✓ Clear visual indication of active site
- ✓ Site aliases work (a, g)
- ✓ Context cleared on switch
- ✓ Documents filtered by site
- ✓ Telemetry scoped to site
- ✓ Status command shows configuration
- ✓ Help command lists options
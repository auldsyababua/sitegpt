# Task Definition
Add the ability to incorporate live telemetry data into assistant responses by implementing a simulated data source and keyword detection to determine when current operational metrics should be included in the context.

# Context and Environment
## Project Overview
- **Repository Path**: /Users/colinaulds/Desktop/projects/sitegpt/
- **Project Type**: Real-time data integration for RAG system
- **Tech Stack**: Python, Chainlit, simulated telemetry API
- **Key Dependencies**: datetime, random (for simulation)

## Relevant File Locations
### Primary Files to Modify
- `src/app.py`: Add telemetry detection and integration
- Lines 37-50: Current telemetry_data structure
- Lines 97-113: should_use_telemetry function
- Lines 116-126: get_telemetry_data function

### Reference Files (Read-Only)
- `.env`: TELEMETRY_API_URL placeholder
- `docs/PHASES.md`: Mentions weather API integration

## Current Implementation Details
### Existing Code Structure
```python
# From src/app.py - Simulated telemetry data
telemetry_data = {
    "SiteA": {
        "ambient_temp": "30°C",
        "hashrate": "100 TH/s",
        "miners_offline": 2,
        "power_draw": "1.2 MW",
        "weather": "Sunny, 25°C",
    },
    "Global": {
        "total_sites": 5,
        "total_hashrate": "500 TH/s",
        "global_efficiency": "95%",
    },
}

def should_use_telemetry(question: str) -> bool:
    """Determine if the question requires telemetry data"""
    telemetry_keywords = [
        "current", "now", "temperature", "hashrate",
        "weather", "offline", "online", "status",
        "power", "live", "real-time",
    ]
    question_lower = question.lower()
    return any(keyword in question_lower for keyword in telemetry_keywords)
```

### Current Integration
```python
# From src/app.py - In message handler
# Add telemetry if needed
if should_use_telemetry(user_question):
    telemetry = get_telemetry_data(current_site)
    context_parts.append("\n" + telemetry)
```

## Data Flow
1. User question analyzed for telemetry keywords
2. If keywords found, fetch current data for site
3. Format telemetry as readable text
4. Include in LLM prompt context
5. Model uses live data in response

## Specific Requirements

### Functional Requirements
- Detect telemetry-related questions
- Provide site-specific operational data
- Include timestamp for data freshness
- Support these metrics:
  - Ambient temperature
  - Current hashrate
  - Miners online/offline count
  - Power consumption
  - Weather conditions
- Simulate realistic value changes
- Format data clearly for LLM

### Technical Constraints
- Performance: Data fetch <100ms
- Simulation: Vary values ±10% randomly
- Format: Human-readable with units
- Scope: Site-specific data only

## Integration Points

### Telemetry Sources (Simulated)
- SCADA Data: Temperature, power, equipment status
- Miner Stats: Hashrate, online count
- Weather: External conditions
- Future: Real API at TELEMETRY_API_URL

### Data Structure
```python
{
    "timestamp": "2024-01-13T10:30:00Z",
    "site": "SiteA",
    "ambient_temp_c": 32.5,
    "hashrate_ths": 98.7,
    "miners_online": 198,
    "miners_total": 200,
    "power_mw": 1.23,
    "weather": {
        "temp_c": 28,
        "condition": "Partly cloudy"
    }
}
```

## Implementation Guidelines

### Code Patterns to Follow
1. Keyword Detection: Case-insensitive matching
2. Data Formatting: Include units and timestamp
3. Variation: Add realistic randomness

### Avoid These Patterns
1. Static Values: Data should change
2. Missing Units: Always include °C, TH/s, etc.

## Testing Requirements
- Keyword Test: "What's the current temperature?"
- Multiple Metrics: "Show me current status"
- Site-Specific: Data changes with site switch
- No Keywords: Regular questions ignore telemetry

## Step-by-Step Implementation Plan

1. **Enhance Telemetry Simulation**
   - File: src/app.py
   - Action: Add dynamic value generation
   - Validation: Values change on each call

2. **Improve Keyword Detection**
   - File: src/app.py (should_use_telemetry)
   - Action: Add more operational keywords
   - Validation: Catches various phrasings

3. **Format with Timestamp**
   - File: src/app.py (get_telemetry_data)
   - Action: Add current time to output
   - Validation: Shows when data was fetched

4. **Test Current Queries**
   - File: Browser chat
   - Action: Ask "What's the current hashrate?"
   - Validation: Shows ~100 TH/s with variance

5. **Test Status Overview**
   - File: Browser chat
   - Action: Ask "Show current site status"
   - Validation: All metrics displayed

6. **Test Site Switching**
   - File: Browser chat
   - Action: Switch sites, ask for status
   - Validation: Different data per site

### Enhanced Telemetry Code
```python
import random
from datetime import datetime

def get_dynamic_telemetry(site: str) -> dict:
    """Generate realistic telemetry with variations"""
    base_data = {
        "SiteA": {
            "ambient_temp_c": 30.0,
            "hashrate_ths": 100.0,
            "miners_online": 198,
            "miners_total": 200,
            "power_mw": 1.2,
            "weather_temp_c": 25.0,
            "weather_condition": "Sunny"
        },
        "Global": {
            "total_sites": 5,
            "total_hashrate_ths": 500.0,
            "avg_efficiency_pct": 95.0
        }
    }
    
    if site not in base_data:
        return {}
    
    # Add realistic variations (±10%)
    data = base_data[site].copy()
    
    if site == "SiteA":
        data["ambient_temp_c"] += random.uniform(-3, 3)
        data["hashrate_ths"] *= random.uniform(0.95, 1.05)
        data["miners_online"] = random.randint(195, 200)
        data["power_mw"] *= random.uniform(0.95, 1.05)
        data["weather_temp_c"] += random.uniform(-2, 2)
        
        # Occasionally change weather
        if random.random() < 0.3:
            data["weather_condition"] = random.choice(
                ["Sunny", "Partly cloudy", "Cloudy", "Light rain"]
            )
    else:
        data["total_hashrate_ths"] *= random.uniform(0.98, 1.02)
        data["avg_efficiency_pct"] *= random.uniform(0.99, 1.01)
    
    return data

def get_telemetry_data(site: str) -> str:
    """Get formatted telemetry data for a site"""
    data = get_dynamic_telemetry(site)
    
    if not data:
        return "No telemetry data available for this site."
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"**Live telemetry data** (as of {timestamp}):\n\n"
    
    if site == "SiteA":
        formatted += f"🌡️ Ambient Temperature: {data['ambient_temp_c']:.1f}°C\n"
        formatted += f"⚡ Current Hashrate: {data['hashrate_ths']:.1f} TH/s\n"
        formatted += f"🖥️ Miners Online: {data['miners_online']}/{data['miners_total']}\n"
        formatted += f"🔌 Power Draw: {data['power_mw']:.2f} MW\n"
        formatted += f"☁️ Weather: {data['weather_condition']}, {data['weather_temp_c']:.1f}°C\n"
        
        # Add operational status
        efficiency = (data['miners_online'] / data['miners_total']) * 100
        formatted += f"\n📦 Operational Efficiency: {efficiency:.1f}%"
        
    elif site == "Global":
        formatted += f"🌍 Total Sites: {data['total_sites']}\n"
        formatted += f"⚡ Total Network Hashrate: {data['total_hashrate_ths']:.1f} TH/s\n"
        formatted += f"📈 Average Efficiency: {data['avg_efficiency_pct']:.1f}%\n"
    
    return formatted.strip()

# Enhanced keyword detection
def should_use_telemetry(question: str) -> bool:
    """Determine if the question requires telemetry data"""
    telemetry_keywords = [
        "current", "now", "temperature", "temp", "hashrate", "hash rate",
        "weather", "offline", "online", "status", "power", "live", 
        "real-time", "realtime", "at the moment", "right now", "currently",
        "operational", "running", "active", "efficiency", "draw",
        "ambient", "miners", "equipment"
    ]
    
    # Also check for direct metric questions
    metric_patterns = [
        "how many miners",
        "how much power",
        "what is the",
        "what's the",
        "show me",
        "tell me the"
    ]
    
    question_lower = question.lower()
    
    # Check keywords
    if any(keyword in question_lower for keyword in telemetry_keywords):
        return True
    
    # Check patterns
    if any(pattern in question_lower for pattern in metric_patterns):
        return True
    
    return False
```

### Integration in Message Handler
```python
# In on_message, after document retrieval
if should_use_telemetry(user_question):
    telemetry = get_telemetry_data(current_site)
    
    # Add to context for LLM
    if docs:
        context_parts.append(f"\n{telemetry}")
    else:
        # Even without docs, we can answer telemetry questions
        context_parts = [telemetry]
    
    # Add instruction to prompt
    if "temperature" in user_question.lower():
        context_parts.append("\nFocus on the temperature information.")
```

## Success Criteria
- ✓ Telemetry keywords trigger data inclusion
- ✓ Values vary realistically (±10%)
- ✓ Timestamp shows data freshness
- ✓ Site-specific data returned
- ✓ Clean formatting with emojis and units
- ✓ LLM uses telemetry in responses
- ✓ Works even without document matches
- ✓ Multiple metrics shown for "status" queries
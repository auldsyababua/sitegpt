# Environment Setup Notes

## Network Configuration

Based on your network infrastructure:

- **AI Workhorse IP**: `192.168.1.199` (via router)
- **Alternative (faster)**: `10.0.0.2` (direct 10GbE link from Mac Mini)
- **Mac Mini M4**: `192.168.1.209` (WiFi) or `10.0.0.1` (direct link)
- **Unraid NAS**: `192.168.1.21`

## .env File Setup

I've created a `.env` file with:

1. **Correct Workhorse IP** (192.168.1.199)
2. **API Keys from gpt-parser** (for testing):
   - OpenAI API key (commented out)
   - Anthropic API key (commented out)
   - Groq API key (commented out)
   - Search API keys (Tavily, Brave, Perplexity)
   - Telegram bot token (for future integration)

## Using the 10GbE Direct Link

For maximum performance between Mac Mini and Workhorse:

```bash
# In .env, change:
WORKHORSE_IP=10.0.0.2
```

This bypasses the router and uses the direct 10GbE connection.

## API Key Options

### Local Models (Default)
- Uses Ollama on Workhorse
- No API keys needed
- Fully offline operation

### Cloud Models (Optional)
Uncomment the relevant API keys in .env:
- **OpenAI**: For GPT-4 or embeddings
- **Anthropic**: For Claude models
- **Groq**: For fast inference

### Search APIs (Optional)
For enhanced telemetry or web data:
- **Tavily**: General web search
- **Brave**: Privacy-focused search
- **Perplexity**: AI-enhanced search

## Verification

```bash
# Test Workhorse connectivity
ping 192.168.1.199

# Test Qdrant (after starting)
curl http://192.168.1.199:6333/health

# Test Ollama (after installing)
curl http://192.168.1.199:11434/api/tags
```
#!/usr/bin/env python3
"""
SiteGPT - Chainlit Application
Main entry point for the chat interface
"""

import os
import json
from datetime import datetime
from typing import List, Dict, Any

import chainlit as cl
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
import requests

# Load environment variables
load_dotenv()

# Configuration
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost")
OLLAMA_PORT = int(os.getenv("OLLAMA_PORT", 11434))
MODEL_NAME = os.getenv("MODEL_NAME", "llama2")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
DEFAULT_SITE = os.getenv("DEFAULT_SITE", "SiteA")
AVAILABLE_SITES = os.getenv("AVAILABLE_SITES", "SiteA,Global").split(",")

# Initialize clients
qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
embedding_model = SentenceTransformer(EMBEDDING_MODEL)

# Simulated telemetry data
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

# Session state
current_site = DEFAULT_SITE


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


def should_use_telemetry(question: str) -> bool:
    """Determine if the question requires telemetry data"""
    telemetry_keywords = [
        "current",
        "now",
        "temperature",
        "hashrate",
        "weather",
        "offline",
        "online",
        "status",
        "power",
        "live",
        "real-time",
    ]
    question_lower = question.lower()
    return any(keyword in question_lower for keyword in telemetry_keywords)


def get_telemetry_data(site: str) -> str:
    """Get formatted telemetry data for a site"""
    if site not in telemetry_data:
        return "No telemetry data available for this site."

    data = telemetry_data[site]
    formatted = "Live telemetry data:\n"
    for key, value in data.items():
        formatted += f"- {key.replace('_', ' ').title()}: {value}\n"

    return formatted.strip()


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

    # Log session start
    log_interaction(current_site, "", "Session started", "session_start")


@cl.on_message
async def on_message(message: cl.Message):
    """Handle incoming messages"""
    global current_site

    user_question = message.content.strip()

    # Handle site switching command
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

    # Add telemetry if needed
    if should_use_telemetry(user_question):
        telemetry = get_telemetry_data(current_site)
        context_parts.append("\n" + telemetry)

    # Build prompt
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

    # Generate response
    response = await generate_response(full_prompt)

    # Send response
    await cl.Message(content=response).send()

    # Log interaction
    log_interaction(current_site, user_question, response)


if __name__ == "__main__":
    # This is handled by chainlit command line
    pass

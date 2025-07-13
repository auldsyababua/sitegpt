#!/usr/bin/env python3
"""
Test script to verify SiteGPT setup
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def test_imports():
    """Test that all required packages can be imported"""
    print("Testing imports...")

    try:
        import chainlit

        print("✓ Chainlit imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import chainlit: {e}")

    try:
        import langchain

        print("✓ LangChain imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import langchain: {e}")

    try:
        from qdrant_client import QdrantClient

        print("✓ Qdrant client imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import qdrant_client: {e}")

    try:
        from sentence_transformers import SentenceTransformer

        print("✓ Sentence transformers imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import sentence_transformers: {e}")

    try:
        import PyPDF2

        print("✓ PyPDF2 imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import PyPDF2: {e}")


def test_environment():
    """Test environment variables"""
    print("\nTesting environment variables...")

    required_vars = [
        "WORKHORSE_IP",
        "QDRANT_HOST",
        "QDRANT_PORT",
        "OLLAMA_HOST",
        "OLLAMA_PORT",
        "MODEL_NAME",
        "EMBEDDING_MODEL",
    ]

    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✓ {var} = {value}")
        else:
            print(f"✗ {var} is not set")


def test_directories():
    """Test that required directories exist"""
    print("\nTesting directory structure...")

    dirs = ["data/siteA_docs", "data/global_docs", "logs", "scripts", "src", "docker"]

    for dir_path in dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✓ {dir_path} exists")
        else:
            print(f"✗ {dir_path} missing")


def test_files():
    """Test that key files exist"""
    print("\nTesting key files...")

    files = [
        "src/app.py",
        "scripts/ingest_documents.py",
        "docker/qdrant-docker-compose.yml",
        "requirements.txt",
        "README.md",
        ".gitignore",
    ]

    for file_path in files:
        path = Path(file_path)
        if path.exists():
            print(f"✓ {file_path} exists")
        else:
            print(f"✗ {file_path} missing")


def main():
    print("SiteGPT Setup Verification\n" + "=" * 30)

    test_imports()
    test_environment()
    test_directories()
    test_files()

    print("\n" + "=" * 30)
    print("Setup verification complete!")
    print("\nNext steps:")
    print("1. Copy .env.example to .env and update values")
    print(
        "2. Start Qdrant on Workhorse: cd docker && docker-compose -f qdrant-docker-compose.yml up -d"
    )
    print("3. Ingest documents: python scripts/ingest_documents.py")
    print("4. Start the app: chainlit run src/app.py")


if __name__ == "__main__":
    main()

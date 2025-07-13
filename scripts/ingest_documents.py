#!/usr/bin/env python3
"""
Document Ingestion Script for SiteGPT
Processes documents and stores embeddings in Qdrant
"""

import os
import sys
import uuid
import argparse
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
import PyPDF2

# Load environment variables
load_dotenv()

# Configuration
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
COLLECTION_NAME = "sitegpt_vectors"
CHUNK_SIZE = 400  # words
CHUNK_OVERLAP = 50  # words


class DocumentIngester:
    def __init__(self):
        self.qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)
        self.vector_size = self.embedding_model.get_sentence_embedding_dimension()

    def create_collection_if_not_exists(self):
        """Create Qdrant collection if it doesn't exist"""
        try:
            collections = self.qdrant_client.get_collections().collections
            if not any(col.name == COLLECTION_NAME for col in collections):
                self.qdrant_client.create_collection(
                    collection_name=COLLECTION_NAME,
                    vectors_config=VectorParams(
                        size=self.vector_size, distance=Distance.COSINE
                    ),
                )
                print(f"Created collection: {COLLECTION_NAME}")
            else:
                print(f"Collection {COLLECTION_NAME} already exists")
        except Exception as e:
            print(f"Error creating collection: {e}")
            sys.exit(1)

    def extract_text_from_file(self, file_path: Path) -> str:
        """Extract text from various file types"""
        if file_path.suffix.lower() == ".pdf":
            return self.extract_pdf_text(file_path)
        elif file_path.suffix.lower() in [".txt", ".md"]:
            return file_path.read_text(encoding="utf-8")
        else:
            print(f"Unsupported file type: {file_path}")
            return ""

    def extract_pdf_text(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, "rb") as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
        return text

    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks"""
        words = text.split()
        chunks = []

        for i in range(0, len(words), CHUNK_SIZE - CHUNK_OVERLAP):
            chunk_words = words[i : i + CHUNK_SIZE]
            chunk = " ".join(chunk_words)
            if chunk.strip():
                chunks.append(chunk)

        return chunks

    def ingest_directory(self, directory: Path, site: str):
        """Ingest all documents from a directory"""
        print(f"\nIngesting documents from {directory} for site: {site}")

        if not directory.exists():
            print(f"Directory {directory} does not exist")
            return 0

        points = []
        file_count = 0

        for file_path in directory.iterdir():
            if file_path.is_file() and not file_path.name.startswith("."):
                print(f"Processing: {file_path.name}")

                # Extract text
                text = self.extract_text_from_file(file_path)
                if not text:
                    continue

                # Chunk text
                chunks = self.chunk_text(text)
                print(f"  Created {len(chunks)} chunks")

                # Create embeddings and points
                for i, chunk in enumerate(chunks):
                    # Generate embedding
                    embedding = self.embedding_model.encode(chunk).tolist()

                    # Create point
                    point = PointStruct(
                        id=str(uuid.uuid4()),
                        vector=embedding,
                        payload={
                            "site": site,
                            "source": file_path.name,
                            "chunk_index": i,
                            "text": chunk[:500],  # Store first 500 chars for reference
                            "full_text": chunk,
                        },
                    )
                    points.append(point)

                file_count += 1

        # Upload points to Qdrant
        if points:
            print(f"\nUploading {len(points)} vectors to Qdrant...")
            try:
                self.qdrant_client.upsert(
                    collection_name=COLLECTION_NAME, points=points
                )
                print(
                    f"Successfully uploaded {len(points)} vectors from {file_count} files"
                )
            except Exception as e:
                print(f"Error uploading to Qdrant: {e}")
                return 0
        else:
            print("No documents found to ingest")

        return len(points)

    def verify_ingestion(self, site: str):
        """Verify documents were ingested by doing a sample search"""
        print(f"\nVerifying ingestion for site: {site}")

        # Sample query
        test_query = "emergency shutdown procedure"
        query_vector = self.embedding_model.encode(test_query).tolist()

        try:
            results = self.qdrant_client.search(
                collection_name=COLLECTION_NAME,
                query_vector=query_vector,
                query_filter={"must": [{"key": "site", "match": {"value": site}}]},
                limit=1,
            )

            if results:
                result = results[0]
                print("Sample search successful!")
                print(f"  Score: {result.score:.4f}")
                print(f"  Source: {result.payload.get('source', 'Unknown')}")
                print(f"  Text preview: {result.payload.get('text', '')[:100]}...")
            else:
                print("No results found for sample query")

        except Exception as e:
            print(f"Error during verification: {e}")


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into SiteGPT")
    parser.add_argument(
        "--site", type=str, help="Specific site to ingest (e.g., SiteA)"
    )
    parser.add_argument(
        "--data-dir", type=str, default="data", help="Base data directory"
    )
    args = parser.parse_args()

    ingester = DocumentIngester()

    # Create collection
    ingester.create_collection_if_not_exists()

    # Get collection info
    try:
        info = ingester.qdrant_client.get_collection(COLLECTION_NAME)
        print(
            f"Collection info: {info.vectors_count} vectors, dimension: {info.config.params.vectors.size}"
        )
    except Exception as e:
        print(f"Error getting collection info: {e}")

    data_dir = Path(args.data_dir)
    total_vectors = 0

    if args.site:
        # Ingest specific site
        site_dir = data_dir / f"{args.site.lower()}_docs"
        vectors = ingester.ingest_directory(site_dir, args.site)
        total_vectors += vectors
        if vectors > 0:
            ingester.verify_ingestion(args.site)
    else:
        # Ingest all sites
        for site_dir in data_dir.iterdir():
            if site_dir.is_dir() and site_dir.name.endswith("_docs"):
                site_name = site_dir.name.replace("_docs", "").title()
                if site_name.lower() == "sitea":
                    site_name = "SiteA"
                elif site_name.lower() == "global":
                    site_name = "Global"

                vectors = ingester.ingest_directory(site_dir, site_name)
                total_vectors += vectors
                if vectors > 0:
                    ingester.verify_ingestion(site_name)

    print(f"\nIngestion complete! Total vectors added: {total_vectors}")


if __name__ == "__main__":
    main()

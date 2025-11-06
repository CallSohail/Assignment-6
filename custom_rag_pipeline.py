"""
title: Custom RAG Pipeline
author: Your Name
date: 2025-11-06
version: 1.0
license: MIT
description: Retrieval-Augmented Generation pipeline with custom document search
requirements: sentence-transformers, faiss-cpu, numpy
"""

from typing import List, Optional
from pydantic import BaseModel
import json
import os


class Pipeline:
    class Valves(BaseModel):
        """Configuration parameters"""
        pipelines: List[str] = []
        priority: int = 0

        # RAG settings
        enable_rag: bool = True
        top_k: int = 3  # Number of documents to retrieve
        similarity_threshold: float = 0.7  # Minimum similarity score
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

        # Document settings
        documents_path: str = "/app/pipelines/documents"
        max_context_length: int = 2000  # Max chars to include in context

        # System prompt
        rag_system_prompt: str = (
            "You are a helpful assistant. Use the following context to answer "
            "the user's question. If the context doesn't contain relevant information, "
            "say so and provide a general answer.\n\nContext:\n{context}\n"
        )

    def __init__(self):
        self.type = "filter"
        self.name = "Custom RAG Pipeline"
        self.valves = self.Valves()

        # These will be initialized on startup
        self.embedder = None
        self.document_store = []
        self.embeddings = None

    async def on_startup(self):
        """Initialize RAG components"""
        print(f"on_startup:{__name__}")

        try:
            # Import dependencies
            from sentence_transformers import SentenceTransformer
            import numpy as np

            # Load embedding model
            print(f"Loading embedding model: {self.valves.embedding_model}")
            self.embedder = SentenceTransformer(self.valves.embedding_model)

            # Load documents
            self._load_documents()

            # Create embeddings for documents
            if self.document_store:
                print(f"Creating embeddings for {len(self.document_store)} documents...")
                texts = [doc["content"] for doc in self.document_store]
                self.embeddings = self.embedder.encode(texts)
                print("RAG Pipeline ready!")
            else:
                print("No documents loaded. RAG will be disabled.")

        except ImportError as e:
            print(f"Error importing dependencies: {e}")
            print("Install with: pip install sentence-transformers faiss-cpu numpy")
            self.valves.enable_rag = False
        except Exception as e:
            print(f"Error initializing RAG: {e}")
            self.valves.enable_rag = False

    async def on_shutdown(self):
        print(f"on_shutdown:{__name__}")

    async def inlet(self, body: dict, user: dict) -> dict:
        """Retrieve relevant documents and add to context"""
        print(f"inlet:{__name__}")

        if not self.valves.enable_rag or not self.document_store:
            return body

        messages = body.get("messages", [])
        if not messages:
            return body

        # Get the last user message (the query)
        query = None
        for msg in reversed(messages):
            if msg.get("role") == "user":
                query = msg.get("content", "")
                break

        if not query:
            return body

        # Retrieve relevant documents
        relevant_docs = self._retrieve_documents(query)

        if relevant_docs:
            # Build context from retrieved documents
            context = self._build_context(relevant_docs)

            # Add RAG context as a system message
            rag_message = {
                "role": "system",
                "content": self.valves.rag_system_prompt.format(context=context)
            }

            # Insert after any existing system messages
            insert_index = 0
            for i, msg in enumerate(messages):
                if msg.get("role") == "system":
                    insert_index = i + 1
                else:
                    break

            messages.insert(insert_index, rag_message)
            body["messages"] = messages

            print(f"Added {len(relevant_docs)} documents to context")

        return body

    async def outlet(self, body: dict, user: dict) -> dict:
        """Process outgoing response"""
        print(f"outlet:{__name__}")
        # No modifications needed for outlet in basic RAG
        return body

    def _load_documents(self):
        """Load documents from the documents directory"""
        self.document_store = []

        # Check if documents directory exists
        if not os.path.exists(self.valves.documents_path):
            print(f"Documents path not found: {self.valves.documents_path}")
            # Create sample documents for demonstration
            self.document_store = self._create_sample_documents()
            return

        # Load documents from files
        try:
            for filename in os.listdir(self.valves.documents_path):
                filepath = os.path.join(self.valves.documents_path, filename)

                if filename.endswith('.txt'):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        self.document_store.append({
                            "id": filename,
                            "content": content,
                            "metadata": {"source": filename}
                        })

                elif filename.endswith('.json'):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            self.document_store.extend(data)
                        else:
                            self.document_store.append(data)

            print(f"Loaded {len(self.document_store)} documents")

        except Exception as e:
            print(f"Error loading documents: {e}")

    def _create_sample_documents(self) -> List[dict]:
        """Create sample documents for demonstration"""
        return [
            {
                "id": "sample_1",
                "content": "OpenWebUI is an extensible, feature-rich web UI designed for AI interactions.",
                "metadata": {"source": "sample"}
            },
            {
                "id": "sample_2",
                "content": "Pipelines in OpenWebUI allow you to create custom workflows and integrate external services.",
                "metadata": {"source": "sample"}
            },
            {
                "id": "sample_3",
                "content": "RAG (Retrieval-Augmented Generation) combines document retrieval with language model generation for more accurate responses.",
                "metadata": {"source": "sample"}
            }
        ]

    def _retrieve_documents(self, query: str) -> List[dict]:
        """Retrieve relevant documents for a query"""
        if not self.embedder or self.embeddings is None:
            return []

        try:
            import numpy as np

            # Encode the query
            query_embedding = self.embedder.encode([query])[0]

            # Calculate cosine similarity
            similarities = np.dot(self.embeddings, query_embedding) / (
                np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_embedding)
            )

            # Get top-k most similar documents
            top_indices = np.argsort(similarities)[::-1][:self.valves.top_k]

            # Filter by similarity threshold
            relevant_docs = []
            for idx in top_indices:
                if similarities[idx] >= self.valves.similarity_threshold:
                    doc = self.document_store[idx].copy()
                    doc["similarity"] = float(similarities[idx])
                    relevant_docs.append(doc)

            return relevant_docs

        except Exception as e:
            print(f"Error retrieving documents: {e}")
            return []

    def _build_context(self, documents: List[dict]) -> str:
        """Build context string from retrieved documents"""
        context_parts = []
        total_length = 0

        for i, doc in enumerate(documents, 1):
            content = doc.get("content", "")
            similarity = doc.get("similarity", 0)
            source = doc.get("metadata", {}).get("source", "unknown")

            # Truncate if needed
            if total_length + len(content) > self.valves.max_context_length:
                remaining = self.valves.max_context_length - total_length
                content = content[:remaining] + "..."

            context_part = f"[Document {i}] (Relevance: {similarity:.2f}, Source: {source})\n{content}\n"
            context_parts.append(context_part)

            total_length += len(content)
            if total_length >= self.valves.max_context_length:
                break

        return "\n".join(context_parts)

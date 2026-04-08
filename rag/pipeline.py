"""
RAG Pipeline orchestrator: retriever → generator → response with sources.
"""

import yaml
from typing import Dict
from rag.retriever import retrieve
from rag.generator import generate_answer


def load_config(config_path: str = "config/config.yaml") -> dict:
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def ask(query: str, config_path: str = "config/config.yaml") -> Dict:
    """
    Main RAG pipeline.
    Returns: {query, answer, sources_used, chunks_retrieved}
    """
    config = load_config(config_path)

    top_k = config["retrieval"]["top_k"]
    embedding_model = config["embedding"]["model"]

    # Step 1: Retrieve relevant chunks
    chunks = retrieve(query, top_k, embedding_model)

    # Step 2: Generate answer with Claude
    result = generate_answer(query, chunks, config)

    return {
        "query": query,
        "answer": result["answer"],
        "sources_used": result["sources_used"],
        "chunks_retrieved": len(chunks)
    }
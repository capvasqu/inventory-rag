"""
Retriever: embeds query via Voyage AI REST API, searches ChromaDB for relevant chunks.
"""

import os
import requests
import chromadb
from typing import List, Dict


def voyage_embed(texts: list, model: str, input_type: str) -> list:
    """Calls Voyage AI REST API to generate embeddings."""
    response = requests.post(
        "https://api.voyageai.com/v1/embeddings",
        headers={
            "Authorization": f"Bearer {os.environ['VOYAGE_API_KEY']}",
            "Content-Type": "application/json"
        },
        json={"input": texts, "model": model, "input_type": input_type}
    )
    response.raise_for_status()
    data = response.json()
    return [item["embedding"] for item in data["data"]]


def get_collection():
    client = chromadb.PersistentClient(path="chroma_db")
    return client.get_collection("inventory_docs")


def retrieve(query: str, top_k: int, embedding_model: str) -> List[Dict]:
    embeddings = voyage_embed([query], embedding_model, "query")
    query_embedding = embeddings[0]

    collection = get_collection()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    chunks = []
    for i in range(len(results["documents"][0])):
        chunks.append({
            "content": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "file_type": results["metadatas"][0][i]["file_type"],
            "score": 1 - results["distances"][0][i]
        })

    return chunks
"""
Indexer: loads docs, generates embeddings via Voyage AI REST API, stores in ChromaDB.
"""

import os
import yaml
import requests
import time
import chromadb
from rich.console import Console
from rich.progress import track
from sources.loader import load_and_chunk_all

console = Console()


def load_config(config_path: str = "config/config.yaml") -> dict:
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def get_chroma_client(persist_dir: str = "chroma_db"):
    return chromadb.PersistentClient(path=persist_dir)


def voyage_embed(texts: list, model: str, input_type: str) -> list:
    """Calls Voyage AI REST API to generate embeddings, with retry on 429."""
    for attempt in range(5):
        response = requests.post(
            "https://api.voyageai.com/v1/embeddings",
            headers={
                "Authorization": f"Bearer {os.environ['VOYAGE_API_KEY']}",
                "Content-Type": "application/json"
            },
            json={"input": texts, "model": model, "input_type": input_type}
        )
        if response.status_code == 429:
            wait = (attempt + 1) * 5
            console.print(f"[yellow]Rate limit hit — waiting {wait}s (attempt {attempt + 1}/5)...[/]")
            time.sleep(wait)
            continue
        response.raise_for_status()
        data = response.json()
        return [item["embedding"] for item in data["data"]]
    raise Exception("Voyage API rate limit exceeded after 5 attempts")

def index_documents(docs_path: str = "data/docs", config_path: str = "config/config.yaml"):
    config = load_config(config_path)
    chunk_size = config["embedding"]["chunk_size"]
    chunk_overlap = config["embedding"]["chunk_overlap"]
    embedding_model = config["embedding"]["model"]

    console.print(f"[bold blue]Loading documents from:[/] {docs_path}")
    chunks = load_and_chunk_all(docs_path, chunk_size, chunk_overlap)
    console.print(f"[green]✓[/] {len(chunks)} chunks generated")

    chroma_client = get_chroma_client()

    try:
        chroma_client.delete_collection("inventory_docs")
        console.print("[yellow]⚠ Existing index deleted — re-indexing...[/]")
    except Exception:
        pass

    collection = chroma_client.create_collection(
        name="inventory_docs",
        metadata={"hnsw:space": "cosine"}
    )

    batch_size = 20
    texts = [c["content"] for c in chunks]
    all_embeddings = []

    for i in track(range(0, len(texts), batch_size), description="Generating embeddings..."):
        batch = texts[i:i + batch_size]
        embeddings = voyage_embed(batch, embedding_model, "document")
        all_embeddings.extend(embeddings)
        time.sleep(3)

    collection.add(
        ids=[f"chunk_{i}" for i in range(len(chunks))],
        embeddings=all_embeddings,
        documents=[c["content"] for c in chunks],
        metadatas=[{
            "source": c["source"],
            "file_type": c["file_type"],
            "chunk_index": c["chunk_index"]
        } for c in chunks]
    )

    console.print(f"[bold green]✓ Index complete:[/] {len(chunks)} chunks stored in ChromaDB")
    return len(chunks)
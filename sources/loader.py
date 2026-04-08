"""
Loads documentation files from disk.
Supports: .md, .java, .py, .txt
"""

import os
from pathlib import Path
from typing import List, Dict


def load_documents(docs_path: str) -> List[Dict]:
    """
    Recursively loads all supported files from docs_path.
    Returns list of dicts: {content, source, file_type}
    """
    supported_extensions = {".md", ".java", ".py", ".txt", ".yaml", ".yml"}
    documents = []
    path = Path(docs_path)

    if not path.exists():
        raise FileNotFoundError(f"Docs path not found: {docs_path}")

    for file_path in path.rglob("*"):
        if file_path.is_file() and file_path.suffix in supported_extensions:
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
                if content.strip():  # skip empty files
                    documents.append({
                        "content": content,
                        "source": str(file_path.relative_to(path)),
                        "file_type": file_path.suffix.lstrip(".")
                    })
            except Exception as e:
                print(f"Warning: could not read {file_path}: {e}")

    return documents


def chunk_document(document: Dict, chunk_size: int, chunk_overlap: int) -> List[Dict]:
    """
    Splits a document into overlapping chunks.
    Returns list of chunk dicts: {content, source, file_type, chunk_index}
    """
    content = document["content"]
    chunks = []
    start = 0
    chunk_index = 0

    while start < len(content):
        end = start + chunk_size
        chunk_content = content[start:end]

        chunks.append({
            "content": chunk_content,
            "source": document["source"],
            "file_type": document["file_type"],
            "chunk_index": chunk_index
        })

        chunk_index += 1
        start += chunk_size - chunk_overlap

        if start >= len(content):
            break

    return chunks


def load_and_chunk_all(docs_path: str, chunk_size: int, chunk_overlap: int) -> List[Dict]:
    """
    Loads all documents and splits them into chunks.
    """
    documents = load_documents(docs_path)
    all_chunks = []

    for doc in documents:
        chunks = chunk_document(doc, chunk_size, chunk_overlap)
        all_chunks.extend(chunks)

    return all_chunks
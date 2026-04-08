"""
CLI entry point for indexing documents.
Usage: python cli/index.py
       python cli/index.py --docs-path data/docs
"""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from rag.indexer import index_documents
from rich.console import Console

console = Console()


def main():
    parser = argparse.ArgumentParser(description="Index documents into ChromaDB")
    parser.add_argument("--docs-path", default="data/docs", help="Path to documentation folder")
    parser.add_argument("--config", default="config/config.yaml", help="Config file path")
    args = parser.parse_args()

    console.print(f"[bold blue]Starting indexing...[/]")
    total = index_documents(args.docs_path, args.config)
    console.print(f"[bold green]Done![/] {total} chunks indexed and ready.")


if __name__ == "__main__":
    main()
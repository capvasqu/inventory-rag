"""
CLI entry point for the RAG assistant.
Usage: python cli/ask.py "¿Cómo funciona el módulo de stock movements?"
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rag.pipeline import ask

console = Console()


def main():
    if len(sys.argv) < 2:
        console.print("[red]Usage:[/] python cli/ask.py \"your question here\"")
        sys.exit(1)

    query = " ".join(sys.argv[1:])

    console.print(Panel(f"[bold cyan]Question:[/] {query}", title="inventory-rag"))

    with console.status("[bold green]Searching documentation..."):
        result = ask(query)

    console.print(f"\n[dim]Retrieved {result['chunks_retrieved']} chunks from ChromaDB[/]")
    console.print(Panel(Markdown(result["answer"]), title="[bold green]Answer"))

    console.print("\n[bold blue]Sources used:[/]")
    for source in result["sources_used"]:
        console.print(f"  • {source}")


if __name__ == "__main__":
    main()
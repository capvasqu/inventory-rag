# inventory-rag

RAG (Retrieval-Augmented Generation) assistant for the inventory-management system.
Answers technical questions about architecture, APIs, and business logic using real documentation as knowledge source.

## Stack
- **Embeddings:** Voyage AI (voyage-3)
- **Vector DB:** ChromaDB (local, persistent)
- **Generation:** Claude claude-sonnet-4-6 (Anthropic SDK)
- **No LangChain** — direct RAG pipeline implementation

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your ANTHROPIC_API_KEY and VOYAGE_API_KEY to .env
```

## Usage

### 1. Add documentation
Copy .md files and source code into `data/docs/`

### 2. Index documents
```bash
python cli/index.py
```

### 3. Ask questions
```bash
python cli/ask.py "How does the stock movements module work?"
python cli/ask.py "What endpoints does the Products API expose?"
python cli/ask.py "How is purchase order validation handled?"
```

### 4. Run tests
```bash
python -m pytest tests/ -v
```

## Architecture

```
Query → Voyage AI (embed) → ChromaDB (search) → Claude (generate) → Answer + Sources
```
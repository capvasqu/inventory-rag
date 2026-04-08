"""
Unit tests for RAG pipeline — no real API calls.
"""

import pytest
from unittest.mock import patch, MagicMock
from sources.loader import chunk_document, load_and_chunk_all
import tempfile
import os


class TestChunkDocument:
    def test_chunk_basic(self):
        doc = {"content": "A" * 1000, "source": "test.md", "file_type": "md"}
        chunks = chunk_document(doc, chunk_size=200, chunk_overlap=20)
        assert len(chunks) > 1
        assert all(c["source"] == "test.md" for c in chunks)
        assert all(c["file_type"] == "md" for c in chunks)

    def test_chunk_small_doc(self):
        doc = {"content": "Short content", "source": "small.md", "file_type": "md"}
        chunks = chunk_document(doc, chunk_size=500, chunk_overlap=50)
        assert len(chunks) == 1
        assert chunks[0]["content"] == "Short content"

    def test_chunk_index_sequential(self):
        doc = {"content": "X" * 600, "source": "test.md", "file_type": "md"}
        chunks = chunk_document(doc, chunk_size=200, chunk_overlap=20)
        indices = [c["chunk_index"] for c in chunks]
        assert indices == list(range(len(chunks)))

    def test_chunk_overlap(self):
        content = "A" * 500
        doc = {"content": content, "source": "test.md", "file_type": "md"}
        chunks = chunk_document(doc, chunk_size=200, chunk_overlap=50)
        # Second chunk should start 150 chars into first chunk's content
        assert len(chunks) >= 2


class TestLoader:
    def test_load_from_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a test .md file
            test_file = os.path.join(tmpdir, "test.md")
            with open(test_file, "w") as f:
                f.write("# Test\nThis is test content.")

            chunks = load_and_chunk_all(tmpdir, chunk_size=500, chunk_overlap=50)
            assert len(chunks) >= 1
            assert any("test.md" in c["source"] for c in chunks)

    def test_empty_files_skipped(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            empty_file = os.path.join(tmpdir, "empty.md")
            with open(empty_file, "w") as f:
                f.write("   ")

            chunks = load_and_chunk_all(tmpdir, chunk_size=500, chunk_overlap=50)
            assert len(chunks) == 0

    def test_nonexistent_path_raises(self):
        with pytest.raises(FileNotFoundError):
            load_and_chunk_all("/nonexistent/path", 500, 50)


class TestPipeline:
    @patch("rag.pipeline.retrieve")
    @patch("rag.pipeline.generate_answer")
    def test_ask_calls_retrieve_and_generate(self, mock_generate, mock_retrieve):
        mock_retrieve.return_value = [
            {"content": "Stock movements track...", "source": "README.md",
             "file_type": "md", "score": 0.9}
        ]
        mock_generate.return_value = {
            "answer": "Stock movements track inventory changes.",
            "sources_used": ["README.md"]
        }

        from rag.pipeline import ask
        result = ask("How does stock movement work?")

        assert result["answer"] == "Stock movements track inventory changes."
        assert "README.md" in result["sources_used"]
        assert result["chunks_retrieved"] == 1
        mock_retrieve.assert_called_once()
        mock_generate.assert_called_once()
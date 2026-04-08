"""
Generator: calls Claude API with retrieved chunks as context.
"""

import os
import anthropic
from typing import List, Dict


def build_context(chunks: List[Dict]) -> str:
    """Formats retrieved chunks into a context string for Claude."""
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[Source {i}: {chunk['source']}]\n{chunk['content']}"
        )
    return "\n\n---\n\n".join(context_parts)


def generate_answer(query: str, chunks: List[Dict], config: dict) -> Dict:
    """
    Calls Claude with retrieved context.
    Returns: {answer, sources_used}
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    context = build_context(chunks)
    system_prompt = config["generation"]["system_prompt"]

    user_message = f"""Documentation context:

{context}

---

Question: {query}"""

    response = client.messages.create(
        model=config["generation"]["model"],
        max_tokens=config["generation"]["max_tokens"],
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}]
    )

    answer = response.content[0].text
    sources_used = list({chunk["source"] for chunk in chunks})

    return {
        "answer": answer,
        "sources_used": sources_used
    }
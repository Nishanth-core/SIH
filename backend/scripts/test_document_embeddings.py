import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.chunking_service import chunk_text
from app.services.document_embedding_service import generate_chunk_embeddings


async def main():
    text = """
    Sampling is the process of selecting a subset of units from a population.

    Simple random sampling gives every unit an equal chance of selection.

    Stratified sampling divides a population into groups called strata before sampling.
    """

    chunks = chunk_text(text)
    embeddings = await generate_chunk_embeddings(chunks)

    print(f"Chunks: {len(chunks)}")
    print(f"Embeddings: {len(embeddings)}")
    if embeddings:
        print(f"Embedding dimensions: {len(embeddings[0])}")


if __name__ == "__main__":
    asyncio.run(main())

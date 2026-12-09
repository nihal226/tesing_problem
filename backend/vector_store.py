
import uuid
from functools import lru_cache

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)

from backend.config import (
    QDRANT_PATH,
    COLLECTION_NAME,
    EMBEDDING_DIMENSION
)


@lru_cache(maxsize=1)
def get_qdrant_client():

    QDRANT_PATH.mkdir(parents=True, exist_ok=True)

    return QdrantClient(
        path=str(QDRANT_PATH)
    )


def create_collection():

    client = get_qdrant_client()

    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=Distance.COSINE
            )
        )

        print(f"Collection created: {COLLECTION_NAME}")

    else:
        print(f"Collection already exists: {COLLECTION_NAME}")


def store_embeddings(embedded_chunks: list[dict]) -> int:

    client = get_qdrant_client()

    create_collection()

    points = []

    for chunk in embedded_chunks:

        if len(chunk["embedding"]) != EMBEDDING_DIMENSION:
            raise ValueError("Invalid embedding dimension")

        point_id = str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                chunk["chunk_id"]
            )
        )

        points.append(
            PointStruct(
                id=point_id,
                vector=chunk["embedding"],
                payload={
                    "chunk_id": chunk["chunk_id"],
                    "document": chunk["document"],
                    "page": chunk["page"],
                    "text": chunk["text"]
                }
            )
        )

    batch_size = 100

    for start in range(0, len(points), batch_size):

        batch = points[start:start + batch_size]

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=batch,
            wait=True
        )

        print(
            f"Stored {min(start + batch_size, len(points))}"
            f"/{len(points)} vectors"
        )

    return len(points)


def get_vector_count():

    client = get_qdrant_client()

    return client.count(
        collection_name=COLLECTION_NAME,
        exact=True
    ).count


# Independent testing
if __name__ == "__main__":

    from pathlib import Path
    from backend.pdf_extractor import extract_pdf
    from backend.preprocessing import preprocess_pages
    from backend.chunking import chunk_pages
    from backend.embeddings import generate_embeddings

    client = get_qdrant_client()

    try:

        all_chunks = []

        for pdf_path in Path("data/raw").glob("*.pdf"):

            pages = extract_pdf(
                pdf_path.read_bytes(),
                pdf_path.name
            )

            cleaned_pages = preprocess_pages(pages)
            chunks = chunk_pages(cleaned_pages)

            all_chunks.extend(chunks)

        print(f"Total chunks: {len(all_chunks)}")

        embedded_chunks = generate_embeddings(all_chunks)

        stored = store_embeddings(embedded_chunks)

        print(f"\nVectors uploaded: {stored}")
        print(f"Database vector count: {get_vector_count()}")

        print("\nVector storage completed!")

    finally:
        client.close()
        get_qdrant_client.cache_clear()

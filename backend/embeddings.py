
from functools import lru_cache
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
BATCH_SIZE = 32


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(MODEL_NAME)


def generate_embeddings(chunks: list[dict]) -> list[dict]:

    if not chunks:
        return []

    model = get_embedding_model()

    texts = [chunk["text"] for chunk in chunks]

    vectors = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    embedded_chunks = []

    for chunk, vector in zip(chunks, vectors):

        embedded_chunks.append({
            **chunk,
            "embedding": vector.tolist()
        })

    return embedded_chunks


# Independent testing
if __name__ == "__main__":

    from pathlib import Path
    from backend.pdf_extractor import extract_pdf
    from backend.preprocessing import preprocess_pages
    from backend.chunking import chunk_pages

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

    print(f"Total embeddings: {len(embedded_chunks)}")

    if embedded_chunks:

        first = embedded_chunks[0]

        print(f"Document: {first['document']}")
        print(f"Page: {first['page']}")
        print(f"Vector dimensions: {len(first['embedding'])}")
        print(f"Sample vector: {first['embedding'][:10]}")

    print("\nEmbedding generation completed!")

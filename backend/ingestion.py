
from backend.pdf_extractor import extract_pdf
from backend.preprocessing import preprocess_pages
from backend.chunking import chunk_pages
from backend.embeddings import generate_embeddings

from backend.vector_store import (
    store_embeddings,
    get_qdrant_client,
    get_vector_count
)

from backend.config import BASE_DIR


def ingest_pdf(file_bytes: bytes, filename: str) -> dict:

    try:

        # 1. Extract text
        pages = extract_pdf(file_bytes, filename)

        if not pages:
            raise ValueError("No extractable text found in PDF")

        # 2. Clean extracted text
        cleaned_pages = preprocess_pages(pages)

        # 3. Split into chunks
        chunks = chunk_pages(cleaned_pages)

        if not chunks:
            raise ValueError("No chunks created")

        # 4. Generate embeddings
        embedded_chunks = generate_embeddings(chunks)

        # 5. Store in Qdrant
        stored_count = store_embeddings(embedded_chunks)

        return {
            "status": "success",
            "document": filename,
            "pages_processed": len(cleaned_pages),
            "chunks_created": stored_count
        }

    except Exception as error:

        return {
            "status": "error",
            "document": filename,
            "message": str(error)
        }


def ingest_all_pdfs() -> list[dict]:

    raw_directory = BASE_DIR / "data" / "raw"

    results = []

    for pdf_path in sorted(raw_directory.glob("*.pdf")):

        print(f"\nProcessing: {pdf_path.name}")

        result = ingest_pdf(
            pdf_path.read_bytes(),
            pdf_path.name
        )

        results.append(result)

        print(result)

    return results


# Independent testing
if __name__ == "__main__":

    try:

        results = ingest_all_pdfs()

        successful = [
            result for result in results
            if result["status"] == "success"
        ]

        print("\nINGESTION SUMMARY")
        print("-" * 50)

        print(f"Total documents: {len(results)}")
        print(f"Successful: {len(successful)}")
        print(f"Failed: {len(results) - len(successful)}")

        total_chunks = sum(
            result["chunks_created"]
            for result in successful
        )

        print(f"Total chunks processed: {total_chunks}")

        if successful:
            print(f"Database vector count: {get_vector_count()}")

    finally:

        if get_qdrant_client.cache_info().currsize:
            get_qdrant_client().close()
            get_qdrant_client.cache_clear()

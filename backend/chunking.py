
import hashlib
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_pages(
    pages: list[dict],
    chunk_size: int = 800,
    chunk_overlap: int = 150
) -> list[dict]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for page in pages:

        texts = splitter.split_text(page["text"])

        for index, text in enumerate(texts):

            unique_key = (
                f"{page['document']}:"
                f"{page['page']}:"
                f"{index}:{text}"
            )

            chunk_id = hashlib.sha256(
                unique_key.encode("utf-8")
            ).hexdigest()

            chunks.append({
                "chunk_id": chunk_id,
                "document": page["document"],
                "page": page["page"],
                "text": text
            })

    return chunks


# Independent testing
if __name__ == "__main__":

    from pathlib import Path
    from backend.pdf_extractor import extract_pdf
    from backend.preprocessing import preprocess_pages

    total_chunks = 0

    for pdf_path in Path("data/raw").glob("*.pdf"):

        pages = extract_pdf(
            pdf_path.read_bytes(),
            pdf_path.name
        )

        cleaned_pages = preprocess_pages(pages)

        chunks = chunk_pages(cleaned_pages)

        total_chunks += len(chunks)

        print(f"\nDocument: {pdf_path.name}")
        print(f"Pages: {len(cleaned_pages)}")
        print(f"Chunks created: {len(chunks)}")

        if chunks:
            print("\nSample chunk:")
            print(f"Page: {chunks[0]['page']}")
            print(f"Chunk ID: {chunks[0]['chunk_id']}")
            print(f"Length: {len(chunks[0]['text'])}")
            print(chunks[0]["text"])

        print("-" * 60)

    print(f"\nTotal chunks: {total_chunks}")
